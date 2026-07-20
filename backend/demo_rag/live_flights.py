"""
Fetches real-time flight status from AviationStack's free API and formats
it into a text chunk that can sit alongside our static policy docs as
retrieval context for the RAG pipeline.

Note: AviationStack's free tier only supports plain HTTP, not HTTPS.
"""
import os
import requests

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
BASE_URL = "http://api.aviationstack.com/v1/flights"


def fetch_live_flight(flight_iata: str) -> str | None:
    """
    Looks up a flight by its IATA code (e.g. 'AI202') and returns a
    single formatted text chunk, or None if not found / API error.
    """
    if not API_KEY:
        return None

    try:
        resp = requests.get(
            BASE_URL,
            params={"access_key": API_KEY, "flight_iata": flight_iata},
            timeout=8,
        )
        resp.raise_for_status()
        data = resp.json().get("data", [])
    except Exception as e:
        print(f"[live_flights] API error: {e}")
        return None

    if not data:
        return None

    f = data[0]
    airline = f.get("airline", {}).get("name", "Unknown airline")
    dep = f.get("departure", {})
    arr = f.get("arrival", {})
    status = f.get("flight_status", "unknown")

    chunk = (
        f"Flight {flight_iata} operated by {airline} is currently '{status}'. "
        f"Departs {dep.get('airport', 'N/A')} ({dep.get('iata', 'N/A')}) "
        f"at scheduled time {dep.get('scheduled', 'N/A')}, "
        f"from gate {dep.get('gate') or 'not assigned'}. "
        f"Arrives {arr.get('airport', 'N/A')} ({arr.get('iata', 'N/A')}) "
        f"at scheduled time {arr.get('scheduled', 'N/A')}, "
        f"at gate {arr.get('gate') or 'not assigned'}."
    )
    return chunk