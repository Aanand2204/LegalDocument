"""Date parsing and regex extraction helpers for mock LLM responses."""
from __future__ import annotations

import re
from datetime import date

from dateutil import parser as date_parser

_MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
_DATE_RE = re.compile(
    rf"\b(\d{{1,2}}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?(?:{_MONTHS}),?\s+\d{{4}}"
    rf"|(?:{_MONTHS})\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}}"
    rf"|\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}"
    rf"|\d{{4}}-\d{{2}}-\d{{2}})\b",
    re.IGNORECASE,
)
_NOTICE_DAYS_RE = re.compile(r"(\d+)\s*\)?\s*-?\s*days?", re.IGNORECASE)
_DURATION_RE = re.compile(r"(?:period|term)\s+of\s+(?:\w+\s+)?\(?(\d+)\)?\s*(year|month)s?", re.IGNORECASE)


def find_dates(text: str) -> list[date]:
    found: list[date] = []
    for match in _DATE_RE.finditer(text):
        candidate = re.sub(r"\s+day\s+of\s+", " ", match.group(1), flags=re.IGNORECASE)
        try:
            parsed = date_parser.parse(candidate, fuzzy=False).date()
        except (ValueError, OverflowError):
            continue
        if parsed not in found:
            found.append(parsed)
    return found


def normalize_whitespace(text: str) -> str:
    """Collapse runs of whitespace to a single space across line breaks."""
    return re.sub(r"\s+", " ", text)


def sentence_containing(text: str, keyword: str) -> str | None:
    normalized = normalize_whitespace(text)
    for sentence in normalized.split("."):
        if keyword.lower() in sentence.lower():
            return sentence
    return None


def date_near_keyword(text: str, keyword: str) -> date | None:
    sentence = sentence_containing(text, keyword)
    if sentence is None:
        return None
    dates = find_dates(sentence)
    return dates[0] if dates else None


def notice_period_days(text: str) -> int | None:
    sentence = sentence_containing(text, "notice")
    if sentence is None:
        return None
    match = _NOTICE_DAYS_RE.search(sentence)
    return int(match.group(1)) if match else None


def first_date_near_any_keyword(text: str, keywords: tuple[str, ...]) -> date | None:
    for keyword in keywords:
        found = date_near_keyword(text, keyword)
        if found:
            return found
    return None


def duration_from_effective(text: str, effective: date) -> date | None:
    """Calculate expiry date from effective date and stated term length."""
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
