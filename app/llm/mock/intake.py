"""Mock Intake Agent: contract type, parties, effective date."""
from __future__ import annotations

import re

from app.llm.mock.text_utils import find_dates, first_date_near_any_keyword, normalize_whitespace

CONTRACT_TYPE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Vendor Agreement": ("vendor agreement", "vendor"),
    "Employment Contract": ("employment agreement", "employment contract"),
    "NDA": ("non-disclosure agreement", "nda", "confidentiality agreement"),
    "Service Agreement": ("service agreement", "services agreement"),
    "Partnership Agreement": ("partnership agreement",),
    "Lease Agreement": ("lease agreement", "lease"),
    "Client Contract": ("client agreement", "client contract"),
}

# Also used by mock/deadline.py's own effective-date lookup.
EFFECTIVE_KEYWORDS = ("effective date", "effective", "commencement date", "commence")


def mock_intake(text: str) -> dict:
    lower = text.lower()
    contract_type = "General Agreement"
    for label, keywords in CONTRACT_TYPE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            contract_type = label
            break

    parties: list[str] = []
    between_match = re.search(
        r"between\s+(.+?)\s+and\s+(.+?)[.,]", normalize_whitespace(text), re.IGNORECASE
    )
    if between_match:
        parties = [between_match.group(1).strip(), between_match.group(2).strip()]

    effective = first_date_near_any_keyword(text, EFFECTIVE_KEYWORDS)
    if not effective:
        dates = find_dates(text)
        effective = dates[0] if dates else None

    return {
        "contract_type": contract_type,
        "parties": parties,
        "effective_date": effective.isoformat() if effective else None,
    }
