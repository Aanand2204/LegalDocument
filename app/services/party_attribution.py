"""Rule-based signals matching party entities to rights and obligations in clauses."""
from __future__ import annotations

import re
from dataclasses import dataclass

BURDEN = "obligation"
ADVANTAGE = "benefit"


@dataclass(frozen=True)
class AttributionSignal:
    clause_keyword: str
    pattern: re.Pattern[str]
    polarity: str


_P = r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})"

INDEMNIFICATION = AttributionSignal(
    "indemnif",
    re.compile(rf"{_P}\s+(?:shall\s+defend,\s+indemnify|shall\s+indemnify|agrees\s+to\s+indemnify)", re.I),
    BURDEN,
)
LIABILITY = AttributionSignal(
    "liability",
    re.compile(rf"{_P}(?:'s\s+liability|\s+shall\s+be\s+liable|\s+assumes\s+all\s+liability)", re.I),
    BURDEN,
)
SOLE_DISCRETION = AttributionSignal(
    "sole discretion",
    re.compile(rf"{_P}(?:'s|,\s+in\s+its|\s+in\s+its)\s+sole\s+discretion", re.I),
    ADVANTAGE,
)
PAYMENT = AttributionSignal(
    "pay",
    re.compile(rf"{_P}\s+(?:shall\s+pay|agrees\s+to\s+pay|is\s+obligated\s+to\s+pay|will\s+pay)", re.I),
    BURDEN,
)
TERMINATION = AttributionSignal(
    "terminate",
    re.compile(
        rf"{_P}\s+(?:may\s+terminate|has\s+the\s+right\s+to\s+terminate|reserves\s+the\s+right\s+to\s+terminate)",
        re.I,
    ),
    ADVANTAGE,
)
CONFIDENTIALITY = AttributionSignal(
    "confidential",
    re.compile(rf"{_P}\s+(?:shall\s+keep|agrees\s+to\s+keep|shall\s+maintain\s+the\s+confidentiality)", re.I),
    BURDEN,
)
NON_COMPETE = AttributionSignal(
    "compete",
    re.compile(rf"{_P}\s+(?:shall\s+not\s+compete|agrees\s+not\s+to\s+compete|shall\s+not\s+engage)", re.I),
    BURDEN,
)
AUDIT = AttributionSignal(
    "audit",
    re.compile(
        rf"{_P}\s+(?:shall\s+have\s+the\s+right\s+to\s+audit|may\s+audit|reserves\s+the\s+right\s+to\s+audit)",
        re.I,
    ),
    ADVANTAGE,
)
INSURANCE = AttributionSignal(
    "insurance",
    re.compile(
        rf"{_P}\s+(?:shall|must)\s+(?:maintain|obtain|carry)\s+(?:commercial\s+|general\s+)?insurance",
        re.I,
    ),
    BURDEN,
)

SIGNALS: tuple[AttributionSignal, ...] = (
    INDEMNIFICATION, LIABILITY, SOLE_DISCRETION, PAYMENT,
    TERMINATION, CONFIDENTIALITY, NON_COMPETE, AUDIT, INSURANCE,
)


def attributed_party(text: str, signal: AttributionSignal) -> str | None:
    m = signal.pattern.search(text)
    return m.group(1).strip() if m else None


def names_match(candidate: str, canonical: str) -> bool:
    c1 = re.sub(r"[^\w\s]", "", candidate).strip().lower()
    c2 = re.sub(r"[^\w\s]", "", canonical).strip().lower()
    return c1 in c2 or c2 in c1
