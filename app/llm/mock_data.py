"""Keywords, categories, and severity constants for mock agent responses."""
from __future__ import annotations

CLAUSE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Payment Terms": ("payment terms", "payment schedule", "compensation and benefits", "compensation"),
    "Termination": ("termination", "term and termination"),
    "Renewal": ("renewal", "renew "),
    "Liability": ("limitation of liability", "liability"),
    "Indemnification": ("indemnification", "indemnif"),
    "Confidentiality": ("confidentiality", "confidential information"),
    "Data Protection": ("data protection", "gdpr", "personal data"),
    "Intellectual Property": ("intellectual property", "inventions", "proprietary rights"),
    "Non-compete": ("non-compete", "noncompete", "restrictive covenants", "competing business"),
    "Non-solicitation": ("non-solicitation", "nonsolicitation"),
    "Governing Law": ("governing law", "governed by and construed", "governed by the laws", "applicable law"),
    "Dispute Resolution": ("dispute resolution", "arbitration"),
    "Insurance": ("insurance",),
    "Audit Rights": ("audit rights", "right to audit", "audit"),
    "Force Majeure": ("force majeure", "acts of god", "circumstances beyond its reasonable control"),
}

CONTRACT_TYPE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Vendor Agreement": ("vendor agreement", "vendor"),
    "Employment Contract": ("employment agreement", "employment contract"),
    "NDA": ("non-disclosure agreement", "nda", "confidentiality agreement"),
    "Service Agreement": ("service agreement", "services agreement"),
    "Partnership Agreement": ("partnership agreement",),
    "Lease Agreement": ("lease agreement", "lease"),
    "Client Contract": ("client agreement", "client contract"),
}

# Phrases mapping clause patterns to risk severities (first match wins).
RISK_SIGNALS: tuple[tuple[str, str, str, str], ...] = (
    ("unlimited liability", "Liability", "CRITICAL", "The contract contains unlimited liability."),
    ("uncapped liability", "Liability", "CRITICAL", "The contract contains uncapped liability."),
    ("broad indemnification", "Indemnification", "HIGH", "Indemnification is broad and non-mutual."),
    ("sole discretion", "Governance", "HIGH", "A party retains unilateral discretion over a material term."),
    ("automatic renewal", "Renewal", "MEDIUM", "The contract auto-renews unless notice is given."),
    ("auto-renew", "Renewal", "MEDIUM", "The contract auto-renews unless notice is given."),
    ("non-compete", "Non-compete", "MEDIUM", "A non-compete restriction is present."),
)

SEVERITY_SCORE = {"CRITICAL": 90, "HIGH": 72, "MEDIUM": 45, "LOW": 20}

EFFECTIVE_KEYWORDS = ("effective date", "effective", "commencement date", "commence")
EXPIRY_KEYWORDS = (
    "expiration date",
    "expir",
    "termination date",
    "valid until",
    "valid through",
    "term of this agreement",
    "end date",
)
RENEWAL_KEYWORDS = ("renewal date", "renewal", "renews")
