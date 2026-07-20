"""
Demo RAG app. Retrieval strategy:
  1. Always include the static policy docs (refund/baggage/check-in),
     matched by TF-IDF similarity so only relevant ones are pulled in.
  2. If the query mentions a flight code (e.g. "OI425"), fetch that
     flight's live status from AviationStack and add it as a context chunk.
Both paths feed into the same monitored_generate() call.
"""
import json
import os
import re
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.monitor import monitored_generate
from demo_rag.live_flights import fetch_live_flight

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "flights.json")

FLIGHT_CODE_PATTERN = re.compile(r"\b([A-Z0-9]{2}\d{2,4})\b")

SYSTEM_PROMPT = (
    "You are a flight-info assistant. Answer the user's question using ONLY "
    "the context provided below. If the context doesn't contain the answer, "
    "say you don't have that information. Be concise.\n\nContext:\n{context}"
)


class PolicyRetriever:
    def __init__(self, data_path: str = DATA_PATH, top_k: int = 2):
        with open(data_path) as f:
            self.docs = json.load(f)
        self.texts = [d["text"] for d in self.docs]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.texts)
        self.top_k = top_k

    def retrieve(self, query: str):
        q_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self.matrix)[0]
        top_idx = sims.argsort()[::-1][: self.top_k]
        return [self.texts[i] for i in top_idx if sims[i] > 0]


_retriever = None


def get_retriever() -> PolicyRetriever:
    global _retriever
    if _retriever is None:
        _retriever = PolicyRetriever()
    return _retriever


def ask(query: str, model: str = None) -> dict:
    """Full RAG pipeline: retrieve (static + live) -> prompt -> monitored generate."""
    start = time.perf_counter()

    retriever = get_retriever()
    context_chunks = retriever.retrieve(query)

    # Detect a flight code in the query and pull live status if found
    match = FLIGHT_CODE_PATTERN.search(query.upper())
    if match:
        live_chunk = fetch_live_flight(match.group(1))
        if live_chunk:
            context_chunks.insert(0, live_chunk)

    retrieval_latency_ms = (time.perf_counter() - start) * 1000

    system_prompt = SYSTEM_PROMPT.format(
        context="\n---\n".join(context_chunks) if context_chunks else "(no relevant context found)"
    )

    kwargs = {"model": model} if model else {}
    result = monitored_generate(
        query=query,
        system_prompt=system_prompt,
        context_chunks=context_chunks,
        app_name="demo_rag",
        retrieval_latency_ms=retrieval_latency_ms,
        **kwargs,
    )
    result["retrieved_context"] = context_chunks
    return result