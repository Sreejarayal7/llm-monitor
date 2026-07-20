"""
Core monitoring wrapper — now using Groq (free tier, no billing required)
instead of the Anthropic API directly. Everything else in the project
(hallucination detector, DB, dashboard) is provider-agnostic and doesn't
change at all.
"""
import time
import json
import os
from typing import List

from groq import Groq

from .db import SessionLocal, LLMCallLog
from .hallucination import check_grounding

# Groq pricing per million tokens (USD) — check console.groq.com/pricing
# for current rates, these change over time.
PRICING = {
    "llama-3.1-8b-instant": {"input": 0.05, "output": 0.08},
    "llama-3.3-70b-versatile": {"input": 0.59, "output": 0.79},
}

DEFAULT_MODEL = "llama-3.1-8b-instant"

_client = None


def get_client() -> Groq:
    global _client
    if _client is None:
        _client = Groq(api_key=os.environ["GROQ_API_KEY"])
    return _client


def compute_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    rates = PRICING.get(model, PRICING[DEFAULT_MODEL])
    return (input_tokens / 1_000_000) * rates["input"] + \
           (output_tokens / 1_000_000) * rates["output"]


def monitored_generate(
    query: str,
    system_prompt: str,
    context_chunks: List[str],
    model: str = DEFAULT_MODEL,
    app_name: str = "demo_rag",
    retrieval_latency_ms: float = 0.0,
    max_tokens: int = 500,
) -> dict:
    client = get_client()

    gen_start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ],
    )
    generation_latency_ms = (time.perf_counter() - gen_start) * 1000

    response_text = response.choices[0].message.content

    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens
    cost = compute_cost(model, input_tokens, output_tokens)

    grounding_result = check_grounding(response_text, context_chunks)

    log = LLMCallLog(
        query=query,
        app_name=app_name,
        model=model,
        retrieved_context=json.dumps(context_chunks),
        response_text=response_text,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost,
        retrieval_latency_ms=retrieval_latency_ms,
        generation_latency_ms=generation_latency_ms,
        total_latency_ms=retrieval_latency_ms + generation_latency_ms,
        hallucination_risk_score=grounding_result["risk_score"],
        hallucination_flag=grounding_result["flag"],
        unsupported_claims=json.dumps(grounding_result["unsupported_claims"]),
        detection_method="grounding_check",
    )

    db = SessionLocal()
    try:
        db.add(log)
        db.commit()
        db.refresh(log)
        log_id = log.id
    finally:
        db.close()

    return {
        "log_id": log_id,
        "response_text": response_text,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": round(cost, 6),
        "retrieval_latency_ms": round(retrieval_latency_ms, 1),
        "generation_latency_ms": round(generation_latency_ms, 1),
        "total_latency_ms": round(retrieval_latency_ms + generation_latency_ms, 1),
        "hallucination_risk_score": grounding_result["risk_score"],
        "hallucination_flag": grounding_result["flag"],
        "unsupported_claims": grounding_result["unsupported_claims"],
    }