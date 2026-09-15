"""Shared date/sentence-matching helpers used by several mock agents."""
from __future__ import annotations

import re
from datetime import date

from dateutil import parser as date_parser

_MONTHS = (
    "January|February|March|April|May|June|July|August|September|October|November|December"
)
_DATE_RE = re.compile(
    rf"\b(\d{{1,2}}(?:st|nd|rd|th)?\s+(?:day\s+of\s+)?(?:{_MONTHS}),?\s+\d{{4}}"
    rf"|(?:{_MONTHS})\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}}"
    rf"|\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}"
    rf"|\d{{4}}-\d{{2}}-\d{{2}})\b",
    re.IGNORECASE,
)
_NOTICE_DAYS_RE = re.compile(r"(\d+)\s*\)?\s*-?\s*days?", re.IGNORECASE)

# A real sentence-ending period, not a decimal point inside sub-clause
# numbering like "4.1" (see app/llm/mock/clause.py's _paragraph_containing
# for the same fix applied to clause extraction).
_SENTENCE_END_RE = re.compile(r"\.(?!\d)(?=\s|$)")
_MAX_SENTENCE_LOOKBACK = 3000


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
    return re.sub(r"\s+", " ", text)


def sentence_bounds(text: str, index: int, window_start: int, window_end: int) -> tuple[int, int]:
    """Start/end offsets of the sentence containing `index`, bounded to
    [window_start, window_end] and never crossing a decimal point inside
    sub-clause numbering like "4.1" (also used by app/llm/mock/clause.py's
    _paragraph_containing, for the same reason)."""
    start = window_start
    for match in _SENTENCE_END_RE.finditer(text, window_start, index):
        start = match.end()

    end_match = _SENTENCE_END_RE.search(text, index, window_end)
    end = end_match.end() if end_match else window_end

    return start, end


def sentence_containing(text: str, phrase: str) -> str | None:
    idx = text.lower().find(phrase.lower())
    if idx == -1:
        return None

    window_start = max(0, idx - _MAX_SENTENCE_LOOKBACK)
    window_end = min(len(text), idx + _MAX_SENTENCE_LOOKBACK)
    start, end = sentence_bounds(text, idx, window_start, window_end)
    return text[start:end].strip()


def date_near_keyword(text: str, keyword: str) -> date | None:
    sentence = sentence_containing(text, keyword)
    if sentence is None:
        return None
    dates = find_dates(sentence)
    return dates[0] if dates else None


def first_date_near_any_keyword(text: str, keywords: tuple[str, ...]) -> date | None:
    for keyword in keywords:
        found = date_near_keyword(text, keyword)
        if found:
            return found
    return None


def notice_period_days(text: str) -> int | None:
    sentence = sentence_containing(text, "notice")
    if sentence is None:
        return None
    match = _NOTICE_DAYS_RE.search(sentence)
    return int(match.group(1)) if match else None
