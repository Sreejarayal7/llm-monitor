import os
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())
import json
import sys


from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

from .db import init_db, get_db, LLMCallLog

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

app = FastAPI(title="LLM Cost & Hallucination Monitor")

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@app.on_event("startup")
def on_startup():
    init_db()


class AskRequest(BaseModel):
    query: str


@app.post("/api/ask")
def ask(req: AskRequest):
    from demo_rag.rag_app import ask as rag_ask
    try:
        return rag_ask(req.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/logs")
def get_logs(limit: int = 50, db: Session = Depends(get_db)):
    logs = (
        db.query(LLMCallLog)
        .order_by(LLMCallLog.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": l.id,
            "timestamp": l.timestamp.isoformat(),
            "query": l.query,
            "model": l.model,
            "response_text": l.response_text,
            "input_tokens": l.input_tokens,
            "output_tokens": l.output_tokens,
            "cost_usd": l.cost_usd,
            "retrieval_latency_ms": l.retrieval_latency_ms,
            "generation_latency_ms": l.generation_latency_ms,
            "total_latency_ms": l.total_latency_ms,
            "hallucination_risk_score": l.hallucination_risk_score,
            "hallucination_flag": l.hallucination_flag,
            "unsupported_claims": json.loads(l.unsupported_claims or "[]"),
            "retrieved_context": json.loads(l.retrieved_context or "[]"),
        }
        for l in logs
    ]


@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    total_calls = db.query(func.count(LLMCallLog.id)).scalar() or 0
    total_cost = db.query(func.sum(LLMCallLog.cost_usd)).scalar() or 0.0
    avg_latency = db.query(func.avg(LLMCallLog.total_latency_ms)).scalar() or 0.0
    flagged = db.query(func.count(LLMCallLog.id)).filter(LLMCallLog.hallucination_flag == True).scalar() or 0

    recent = (
        db.query(LLMCallLog)
        .order_by(LLMCallLog.timestamp.desc())
        .limit(20)
        .all()
    )
    recent = list(reversed(recent))

    all_latencies = sorted([l.total_latency_ms for l in db.query(LLMCallLog).all()])
    def percentile(data, p):
        if not data:
            return 0.0
        k = min(int(len(data) * p), len(data) - 1)
        return data[k]

    return {
        "total_calls": total_calls,
        "total_cost_usd": round(total_cost, 6),
        "avg_latency_ms": round(avg_latency, 1),
        "p50_latency_ms": round(percentile(all_latencies, 0.5), 1),
        "p95_latency_ms": round(percentile(all_latencies, 0.95), 1),
        "hallucination_flagged_count": flagged,
        "hallucination_rate": round(flagged / total_calls, 3) if total_calls else 0.0,
        "timeseries": [
            {
                "timestamp": l.timestamp.isoformat(),
                "cost_usd": l.cost_usd,
                "total_latency_ms": l.total_latency_ms,
                "hallucination_risk_score": l.hallucination_risk_score,
            }
            for l in recent
        ],
    }


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok"}