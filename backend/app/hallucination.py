"""
Hallucination detector.

Strategy (grounding check — cheap, explainable, no extra LLM call needed):
  1. Extract "checkable facts" from the model's response:
       - flight codes         (e.g. AI202, 6E441, UK955)
       - gate numbers         (e.g. "Gate B12")
       - times                (e.g. "14:30", "2:30 PM")
       - money amounts        (e.g. "INR 500", "$45")
       - percentages / weights (e.g. "15kg", "40%")
       - airport codes        (e.g. DEL, BOM — 3 uppercase letters in parens)
       - aircraft registration codes (e.g. "VT-EXU")
  2. For each extracted fact, check whether it literally appears in the
     retrieved context that was actually fed to the model.
  3. Any fact that does NOT appear in the context is "unsupported" —
     it's either hallucinated or drawn from the model's pretraining
     instead of the provided source-of-truth.
  4. risk_score = unsupported_facts / total_facts_checked

This is a heuristic, not proof of hallucination — an unsupported claim
MIGHT still be correct general knowledge. That's why we report a risk
score and a list of flagged claims, not a hard true/false verdict.
"""
import re
from typing import List, Dict


PATTERNS = {
    "flight_code": re.compile(r"\b[A-Z0-9]{1,2}\d{2,4}\b"),
    "gate": re.compile(r"\bGate\s+[A-Z]?\d+[A-Z]?\b", re.IGNORECASE),
    "time": re.compile(r"\b\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)?\b"),
    "money": re.compile(r"\b(?:INR|Rs\.?|\$|USD)\s?\d+(?:,\d{3})*(?:\.\d+)?\b", re.IGNORECASE),
    "weight_or_pct": re.compile(r"\b\d+(?:\.\d+)?\s?(?:kg|%|percent)\b", re.IGNORECASE),
    "airport_code": re.compile(r"\b[A-Z]{3}\b"),
    "registration_code": re.compile(r"\b[A-Z]{1,2}-[A-Z0-9]{3,6}\b"),
}

AIRPORT_IN_PARENS = re.compile(r"\(([A-Z]{3})\)")


def extract_claims(text: str) -> List[Dict[str, str]]:
    """Pull out checkable factual spans from a piece of text."""
    claims = []
    seen = set()

    for label, pattern in PATTERNS.items():
        if label == "airport_code":
            continue  # handled separately via AIRPORT_IN_PARENS for precision
        for match in pattern.finditer(text):
            value = match.group().strip()
            key = (label, value.lower())
            if key not in seen:
                seen.add(key)
                claims.append({"type": label, "value": value})

    for match in AIRPORT_IN_PARENS.finditer(text):
        value = match.group(1)
        key = ("airport_code", value.lower())
        if key not in seen:
            seen.add(key)
            claims.append({"type": "airport_code", "value": value})

    return claims


def check_grounding(response_text: str, context_chunks: List[str]) -> Dict:
    """
    Compare claims made in response_text against the retrieved context.
    Returns a risk score (0-1) and the list of unsupported claims.
    """
    combined_context = "\n".join(context_chunks).lower()

    claims = extract_claims(response_text)
    if not claims:
        return {
            "risk_score": 0.0,
            "flag": False,
            "unsupported_claims": [],
            "total_claims_checked": 0,
        }

    unsupported = []
    for claim in claims:
        value_norm = re.sub(r"\s+", " ", claim["value"].lower().strip())
        if value_norm not in combined_context:
            unsupported.append(claim)

    risk_score = len(unsupported) / len(claims)
    return {
        "risk_score": round(risk_score, 3),
        "flag": risk_score >= 0.34,  # flag if 1/3+ of claims are unsupported
        "unsupported_claims": unsupported,
        "total_claims_checked": len(claims),
    }