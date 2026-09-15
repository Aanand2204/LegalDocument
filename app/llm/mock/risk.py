"""Mock Risk Analysis Agent."""
from __future__ import annotations

import re

from app.services.party_attribution import (
    INDEMNIFICATION,
    LIABILITY,
    SOLE_DISCRETION,
    attributed_party,
    is_risk_to_represented_party,
    names_match,
)
from app.services.risk_severity import representative_score

# Populated by app.agents.risk_agent.run_risk_analysis via run_contract_agent's
# extra_context, when the caller supplies a represented_party.
_PARTY_HEADER = re.compile(r"^Represented party:\s*(?P<party>.+?)\s*$", re.MULTILINE)
_OTHER_PARTIES_HEADER = re.compile(r"^Other parties:\s*(?P<others>.+?)\s*$", re.MULTILINE)

# Which attribution signal (see app.services.party_attribution) applies to
# each clause_type used in _RISK_SIGNALS below.
_ATTRIBUTION_SIGNAL = {
    "Indemnification": INDEMNIFICATION,
    "Governance": SOLE_DISCRETION,
    "Liability": LIABILITY,
}

_RISK_SIGNALS: tuple[tuple[str, str, str, str, str], ...] = (
    (
        "unlimited liability",
        "Liability",
        "CRITICAL",
        "The contract contains an unlimited liability obligation.",
        "Add a liability cap, e.g. \"In no event shall either party's aggregate liability "
        "exceed the fees paid in the twelve (12) months preceding the claim.\"",
    ),
    (
        "uncapped liability",
        "Liability",
        "CRITICAL",
        "The contract contains an uncapped liability obligation.",
        "Add a liability cap, e.g. \"In no event shall either party's aggregate liability "
        "exceed the fees paid in the twelve (12) months preceding the claim.\"",
    ),
    (
        "broad indemnification",
        "Indemnification",
        "HIGH",
        "Indemnification obligations are broad and not mutual.",
        "Make indemnification mutual and scope it to third-party claims arising from breach, "
        "negligence, or willful misconduct, rather than any and all claims.",
    ),
    (
        "sole discretion",
        "Governance",
        "HIGH",
        "A party retains unilateral discretion over a material term.",
        "Replace \"in its sole discretion\" with an objective standard, e.g. \"acting "
        "reasonably\" or a defined set of criteria.",
    ),
    (
        "automatic renewal",
        "Renewal",
        "MEDIUM",
        "The contract auto-renews unless notice is given.",
        "Add an advance reminder obligation, e.g. \"Company shall notify Customer at least "
        "thirty (30) days before the renewal deadline.\"",
    ),
    (
        "auto-renew",
        "Renewal",
        "MEDIUM",
        "The contract auto-renews unless notice is given.",
        "Add an advance reminder obligation, e.g. \"Company shall notify Customer at least "
        "thirty (30) days before the renewal deadline.\"",
    ),
    (
        "non-compete",
        "Non-compete",
        "MEDIUM",
        "A non-compete restriction is present.",
        "Narrow the restriction to a defined role, geography, and duration reasonably "
        "necessary to protect a legitimate business interest.",
    ),
)


def mock_risk(text: str) -> dict:
    represented_party = None
    other_parties: list[str] = []
    party_match = _PARTY_HEADER.search(text)
    if party_match:
        represented_party = party_match.group("party").strip()
        others_match = _OTHER_PARTIES_HEADER.search(text)
        if others_match:
            other_parties = [p.strip() for p in others_match.group("others").split(",") if p.strip()]
        text = _PARTY_HEADER.sub("", text)
        text = _OTHER_PARTIES_HEADER.sub("", text)

    lower = text.lower()
    risks = []
    for phrase, clause_type, severity, reason, suggested_change in _RISK_SIGNALS:
        if phrase not in lower:
            continue
        risk_reason = reason
        signal = _ATTRIBUTION_SIGNAL.get(clause_type)
        if represented_party and signal:
            attributed_to = attributed_party(text, signal)
            at_risk = is_risk_to_represented_party(
                attributed_to, signal.polarity, represented_party, other_parties
            )
            if not at_risk:
                continue
            if attributed_to and names_match(attributed_to, represented_party):
                risk_reason = f"{reason} This specifically affects {represented_party}."
        risks.append(
            {
                "risk_type": clause_type,
                "clause_type": clause_type,
                "severity": severity,
                "score": representative_score(severity),
                "reason": risk_reason,
                "recommendation": f"Request lawyer review of the {clause_type.lower()} terms.",
                "suggested_change": suggested_change,
                "confidence": 0.85,
            }
        )
    if not risks:
        risks.append(
            {
                "risk_type": "General",
                "clause_type": None,
                "severity": "LOW",
                "score": representative_score("LOW"),
                "reason": "No high-risk phrasing detected by baseline screening.",
                "recommendation": "Standard review recommended.",
                "suggested_change": None,
                "confidence": 0.6,
            }
        )
    return {"risks": risks}
