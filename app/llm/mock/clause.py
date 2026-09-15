"""Mock Clause Extraction Agent."""
from __future__ import annotations

import re

from app.llm.mock.text_utils import normalize_whitespace, sentence_bounds

CLAUSE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Payment Terms": ("payment terms", "payment schedule"),
    "Termination": ("termination",),
    "Renewal": ("renewal", "renew "),
    "Liability": ("liability",),
    "Indemnification": ("indemnif",),
    "Confidentiality": ("confidential",),
    "Data Protection": ("data protection", "gdpr", "personal data"),
    "Intellectual Property": ("intellectual property",),
    "Non-compete": ("non-compete", "noncompete"),
    "Non-solicitation": ("non-solicitation", "nonsolicitation"),
    "Governing Law": ("governing law",),
    "Dispute Resolution": ("dispute resolution", "arbitration"),
    "Insurance": ("insurance",),
    "Audit Rights": ("audit rights", "right to audit"),
    "Force Majeure": ("force majeure",),
}

_HEADING_RE = re.compile(r"\b(\d{1,3})\.\s+(?=[A-Z])")
_MAX_CLAUSE_LENGTH = 3000


def _paragraph_containing(text: str, index: int) -> str:
    headings = [m.start() for m in _HEADING_RE.finditer(text)]
    earlier = [h for h in headings if h <= index]
    later = [h for h in headings if h > index]
    if earlier and (later[0] if later else len(text)) - earlier[-1] <= _MAX_CLAUSE_LENGTH:
        return text[earlier[-1] : (later[0] if later else len(text))].strip()

    window_start = max(0, index - _MAX_CLAUSE_LENGTH)
    window_end = min(len(text), index + _MAX_CLAUSE_LENGTH)
    start, end = sentence_bounds(text, index, window_start, window_end)
    return text[start:end].strip()


def mock_clause(text: str) -> dict:
    normalized = normalize_whitespace(text)
    lower = normalized.lower()
    clauses = []
    for clause_type, keywords in CLAUSE_KEYWORDS.items():
        for kw in keywords:
            idx = lower.find(kw)
            if idx == -1:
                continue
            clauses.append(
                {
                    "clause_type": clause_type,
                    "text": _paragraph_containing(normalized, idx),
                    "page_number": None,
                    "confidence": 0.8,
                }
            )
            break
    return {"clauses": clauses}
