"""Best-effort heuristics for attributing a clause or risk's burden or
advantage to a named party. Deliberately conservative: only ever attributes
when a party name is unambiguously adjacent to a recognized pattern;
otherwise callers fall back to a neutral/unfiltered default."""
from __future__ import annotations

import re
from dataclasses import dataclass

from app.services.text_utils import sentence_containing

BURDEN = "burden"  # the named actor bears the risk (e.g. the indemnifier)
ADVANTAGE = "advantage"  # the named actor benefits; risk falls on the other party


@dataclass(frozen=True)
class AttributionSignal:
    search_phrase: str  # used to locate the sentence to search within
    pattern: re.Pattern[str]  # captures the named party bearing/holding it
    polarity: str


INDEMNIFICATION = AttributionSignal(
    "indemnif",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:shall\s+defend,\s+indemnify|shall\s+indemnify|agrees\s+to\s+indemnify)", re.IGNORECASE),
    BURDEN,
)
LIABILITY = AttributionSignal(
    "liability",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})(?:'s\s+liability|\s+shall\s+be\s+liable|\s+assumes\s+all\s+liability)", re.IGNORECASE),
    BURDEN,
)
SOLE_DISCRETION = AttributionSignal(
    "sole discretion",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})(?:'s|,\s+in\s+its|\s+in\s+its)\s+sole\s+discretion", re.IGNORECASE),
    ADVANTAGE,
)
PAYMENT = AttributionSignal(
    "pay",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:shall\s+pay|agrees\s+to\s+pay|is\s+obligated\s+to\s+pay|will\s+pay)", re.IGNORECASE),
    BURDEN,
)
TERMINATION = AttributionSignal(
    "terminate",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:may\s+terminate|has\s+the\s+right\s+to\s+terminate|reserves\s+the\s+right\s+to\s+terminate)", re.IGNORECASE),
    ADVANTAGE,
)
CONFIDENTIALITY = AttributionSignal(
    "confidential",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:shall\s+keep|agrees\s+to\s+keep|shall\s+maintain\s+the\s+confidentiality)", re.IGNORECASE),
    BURDEN,
)
NON_COMPETE = AttributionSignal(
    "compete",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:shall\s+not\s+compete|agrees\s+not\s+to\s+compete|shall\s+not\s+engage)", re.IGNORECASE),
    BURDEN,
)
AUDIT = AttributionSignal(
    "audit",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:shall\s+have\s+the\s+right\s+to\s+audit|may\s+audit|reserves\s+the\s+right\s+to\s+audit)", re.IGNORECASE),
    ADVANTAGE,
)
INSURANCE = AttributionSignal(
    "insurance",
    re.compile(r"([A-Z][\w&.,'-]*(?:\s+[A-Z][\w&.,'-]*){0,4})\s+(?:shall\s+maintain|must\s+maintain|shall\s+obtain|shall\s+carry)\s+(?:commercial\s+|general\s+)?insurance", re.IGNORECASE),
    BURDEN,
)


def names_match(a: str, b: str) -> bool:
    norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
    na, nb = norm(a), norm(b)
    return bool(na) and bool(nb) and (na in nb or nb in na)


def attributed_party(text: str, signal: AttributionSignal) -> str | None:
    sentence = sentence_containing(text, signal.search_phrase) or text
    match = signal.pattern.search(sentence)
    return match.group(1).strip() if match else None


def is_risk_to_represented_party(
    attributed_to: str | None, polarity: str, represented_party: str, other_parties: list[str]
) -> bool:
    """Only ever excludes when a named party clearly holds the burden or
    advantage and that party is known not to be the represented one.
    Ambiguous or unattributed input always stays included."""
    if attributed_to is None:
        return True
    is_represented = names_match(attributed_to, represented_party)
    is_known_other = any(names_match(attributed_to, other) for other in other_parties)
    if polarity == BURDEN:
        return True if is_represented else not is_known_other
    return not is_represented
