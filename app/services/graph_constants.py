"""Constants and categories for contract interaction graph synthesis."""
from __future__ import annotations

# Standard cross-clause dependencies in contract law
CROSS_CLAUSE_INTERACTIONS = [
    ("Termination", "Payment Terms", "Settlement of accrued payments upon termination"),
    ("Termination", "Confidentiality", "Survival of non-disclosure covenants post-termination"),
    ("Termination", "Non-compete", "Post-termination restrictive covenant activation"),
    ("Termination", "Non-solicitation", "Post-termination customer & staff non-solicitation"),
    ("Indemnification", "Liability", "Indemnity carveout vs aggregate liability ceiling"),
    ("Indemnification", "Insurance", "Underlying insurance requirements covering indemnity"),
    ("Dispute Resolution", "Governing Law", "Jurisdictional forum governed by chosen substantive law"),
    ("Intellectual Property", "Confidentiality", "Protection of proprietary work product and trade secrets"),
    ("Audit Rights", "Payment Terms", "Financial inspection rights verifying fee calculations"),
    ("Data Protection", "Confidentiality", "Data privacy safeguards complementing confidentiality"),
    ("Force Majeure", "Termination", "Termination rights triggered by persistent force majeure"),
    ("Renewal", "Termination", "Notice window required to prevent automatic renewal"),
]

CLAUSE_CATEGORIES = {
    "Payment Terms": "Financial",
    "Audit Rights": "Financial",
    "Liability": "Liability & Risk",
    "Indemnification": "Liability & Risk",
    "Insurance": "Liability & Risk",
    "Termination": "Operational",
    "Renewal": "Operational",
    "Force Majeure": "Operational",
    "Confidentiality": "IP & Privacy",
    "Data Protection": "IP & Privacy",
    "Intellectual Property": "IP & Privacy",
    "Non-compete": "Restrictive Covenants",
    "Non-solicitation": "Restrictive Covenants",
    "Governing Law": "Legal Framework",
    "Dispute Resolution": "Legal Framework",
}

AGENT_INFO_BY_NAME = {
    "intake_agent": {
        "title": "Intake & Classification Agent",
        "desc": "Parsed document structure, extracted clauses, detected contracting parties.",
    },
    "clause_agent": {
        "title": "Clause Extraction Agent",
        "desc": "Classified contractual clauses into standard legal taxonomy with confidence scores.",
    },
    "risk_agent": {
        "title": "Risk Analysis Agent",
        "desc": "Evaluated provisions against governance rules, scoring liabilities & unfavorable terms.",
    },
    "deadline_agent": {
        "title": "Deadline Extraction Agent",
        "desc": "Extracted renewal notice windows, payment schedules, and compliance dates.",
    },
    "compliance": {
        "title": "Compliance & Policy Engine",
        "desc": "Validated contract against regulatory baselines and standard legal policies.",
    },
    "governance": {
        "title": "Human-in-the-Loop Governance",
        "desc": "Enforced governance policies, verified human review mandates & logged audit trail.",
    },
}


def classify_clause_category(clause_type: str) -> str:
    return CLAUSE_CATEGORIES.get(clause_type, "General Provisions")
