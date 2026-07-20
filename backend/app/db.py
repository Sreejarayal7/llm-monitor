"""
Database layer for the LLM monitor.
Uses SQLite by default (zero setup, free). Swap DATABASE_URL env var
to point at Postgres (e.g. AWS RDS free tier) with no code changes.
"""
import os
import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
)
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./monitor.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class LLMCallLog(Base):
    """One row = one LLM generation call, fully instrumented."""
    __tablename__ = "llm_call_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    # What was asked
    query = Column(Text, nullable=False)
    app_name = Column(String, default="demo_rag")
    model = Column(String, nullable=False)

    # RAG context that was retrieved and fed to the model
    retrieved_context = Column(Text)  # JSON-encoded list of chunks
    response_text = Column(Text, nullable=False)

    # Cost
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    cost_usd = Column(Float, default=0.0)

    # Latency breakdown (all in ms)
    retrieval_latency_ms = Column(Float, default=0.0)
    generation_latency_ms = Column(Float, default=0.0)
    total_latency_ms = Column(Float, default=0.0)

    # Hallucination detection
    hallucination_risk_score = Column(Float, default=0.0)  # 0.0 - 1.0
    hallucination_flag = Column(Boolean, default=False)
    unsupported_claims = Column(Text)  # JSON-encoded list of flagged entities/claims
    detection_method = Column(String, default="grounding_check")


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()