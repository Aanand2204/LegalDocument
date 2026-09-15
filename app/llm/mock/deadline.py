"""Mock Deadline Agent."""
from __future__ import annotations

import re
from datetime import date, timedelta

from app.llm.mock.intake import EFFECTIVE_KEYWORDS
from app.llm.mock.text_utils import (
    first_date_near_any_keyword,
    normalize_whitespace,
    notice_period_days,
)

_EXPIRY_KEYWORDS = (
    "expiration date",
    "expir",
    "termination date",
    "valid until",
    "valid through",
    "term of this agreement",
    "end date",
)
_RENEWAL_KEYWORDS = ("renewal date", "renewal", "renews")

_DURATION_RE = re.compile(r"(?:period|term)\s+of\s+(?:\w+\s+)?\(?(\d+)\)?\s*(year|month)s?", re.IGNORECASE)


def _duration_from_effective(text: str, effective: date) -> date | None:
    match = _DURATION_RE.search(normalize_whitespace(text))
    if not match:
        return None
    amount, unit = int(match.group(1)), match.group(2).lower()
    if unit == "year":
        return effective.replace(year=effective.year + amount)
    month_index = effective.month - 1 + amount
    year = effective.year + month_index // 12
    month = month_index % 12 + 1
    day = min(effective.day, 28)
    return effective.replace(year=year, month=month, day=day)


def mock_deadline(text: str) -> dict:
    deadlines = []
    effective = first_date_near_any_keyword(text, EFFECTIVE_KEYWORDS)
    if effective:
        deadlines.append(
            {"deadline_type": "effective_date", "date": effective.isoformat(), "notice_period_days": None}
        )

    expiry = first_date_near_any_keyword(text, _EXPIRY_KEYWORDS)
    if not expiry and effective:
        expiry = _duration_from_effective(text, effective)
    if expiry:
        deadlines.append(
            {"deadline_type": "expiry_date", "date": expiry.isoformat(), "notice_period_days": None}
        )

    notice_days = notice_period_days(text)
    if expiry and notice_days:
        notice_date = expiry - timedelta(days=notice_days)
        deadlines.append(
            {
                "deadline_type": "termination_notice",
                "date": notice_date.isoformat(),
                "notice_period_days": notice_days,
            }
        )

    renewal = first_date_near_any_keyword(text, _RENEWAL_KEYWORDS)
    if renewal:
        deadlines.append(
            {"deadline_type": "renewal_date", "date": renewal.isoformat(), "notice_period_days": None}
        )

    return {"deadlines": deadlines}
