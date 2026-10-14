"""Canned agent handlers for the deterministic mock chat client."""
from __future__ import annotations

import re
from collections.abc import Callable
from datetime import timedelta

from app.llm.mock_clause_extractor import clean_clause_text, extract_clause_section
from app.llm.mock_compliance import mock_compliance
from app.llm.mock_data import (
    CLAUSE_KEYWORDS,
    CONTRACT_TYPE_KEYWORDS,
    EFFECTIVE_KEYWORDS,
    EXPIRY_KEYWORDS,
    RENEWAL_KEYWORDS,
    RISK_SIGNALS,
    SEVERITY_SCORE,
)
from app.llm.mock_parsers import (
    duration_from_effective,
    find_dates,
    first_date_near_any_keyword,
    normalize_whitespace,
    notice_period_days,
)


def mock_intake(text: str) -> dict:
    lower = text.lower()
    contract_type = "General Agreement"
    for label, keywords in CONTRACT_TYPE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            contract_type = label
            break

    parties: list[str] = []
    between_match = re.search(r"between\s+(.+?)\s+and\s+(.+?)[.,]", normalize_whitespace(text), re.IGNORECASE)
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


def mock_clause(text: str) -> dict:
    cleaned = clean_clause_text(text)
    clauses = []
    for clause_type, keywords in CLAUSE_KEYWORDS.items():
        extracted = extract_clause_section(cleaned, keywords)
        if extracted and len(extracted) > 20:
            clauses.append({
                "clause_type": clause_type,
                "text": extracted,
                "page_number": None,
                "confidence": 0.85,
            })
    return {"clauses": clauses}


def mock_risk(text: str) -> dict:
    lower = text.lower()
    risks = []
    for phrase, clause_type, severity, reason in RISK_SIGNALS:
        if phrase in lower:
            risks.append({
                "risk_type": clause_type,
                "clause_type": clause_type,
                "severity": severity,
                "score": SEVERITY_SCORE[severity],
                "reason": reason,
                "recommendation": f"Request lawyer review of the {clause_type.lower()} terms.",
                "confidence": 0.85,
            })
    if not risks:
        risks.append({
            "risk_type": "General",
            "clause_type": None,
            "severity": "LOW",
            "score": SEVERITY_SCORE["LOW"],
            "reason": "No high-risk phrasing detected by baseline screening.",
            "recommendation": "Standard review recommended.",
            "confidence": 0.6,
        })
    return {"risks": risks}


def mock_deadline(text: str) -> dict:
    deadlines = []
    effective = first_date_near_any_keyword(text, EFFECTIVE_KEYWORDS)
    if effective:
        deadlines.append({
            "deadline_type": "effective_date",
            "date": effective.isoformat(),
            "notice_period_days": None,
        })

    expiry = first_date_near_any_keyword(text, EXPIRY_KEYWORDS)
    if not expiry and effective:
        expiry = duration_from_effective(text, effective)
    if expiry:
        deadlines.append({
            "deadline_type": "expiry_date",
            "date": expiry.isoformat(),
            "notice_period_days": None,
        })

    notice_days = notice_period_days(text)
    if expiry and notice_days:
        notice_date = expiry - timedelta(days=notice_days)
        deadlines.append({
            "deadline_type": "termination_notice",
            "date": notice_date.isoformat(),
            "notice_period_days": notice_days,
        })

    renewal = first_date_near_any_keyword(text, RENEWAL_KEYWORDS)
    if renewal:
        deadlines.append({
            "deadline_type": "renewal_date",
            "date": renewal.isoformat(),
            "notice_period_days": None,
        })

    return {"deadlines": deadlines}


DISPATCH: tuple[tuple[str, Callable[[str], dict]], ...] = (
    ("Intake Agent", mock_intake),
    ("Clause Extraction Agent", mock_clause),
    ("Risk Analysis Agent", mock_risk),
    ("Deadline Agent", mock_deadline),
    ("Compliance Agent", mock_compliance),
)
