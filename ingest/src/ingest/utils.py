from __future__ import annotations
from datetime import date, datetime, timezone

def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def parse_date(s: str) -> date:
    return date.fromisoformat(s)
