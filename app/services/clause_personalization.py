"""Annotates extracted clauses with an impact note and relevance tier for
the lawyer's represented party. Presentation-layer only -- never alters
the underlying clause_text."""
from __future__ import annotations

from app.database.models import Clause
from app.services.party_attribution import (
    BURDEN,
    INDEMNIFICATION,
    LIABILITY,
    SOLE_DISCRETION,
    AttributionSignal,
    attributed_party,
    names_match,
)

_RELEVANCE_ORDER = {"high": 0, "neutral": 1, "low": 2}
_SIGNAL_BY_CLAUSE_TYPE = {"Indemnification": INDEMNIFICATION, "Liability": LIABILITY}


def personalize_clauses(
    clauses: list[Clause], represented_party: str | None, all_parties: list[str]
) -> list[tuple[Clause, str, str | None]]:
    """Returns (clause, relevance, impact_note) triples, sorted so clauses
    most relevant to the represented party come first."""
    if not represented_party:
        return [(c, "neutral", None) for c in clauses]

    other_parties = [p for p in all_parties if not names_match(p, represented_party)]
    annotated = [(c, *_classify(c, represented_party, other_parties)) for c in clauses]
    annotated.sort(key=lambda item: _RELEVANCE_ORDER[item[1]])
    return annotated


def _classify(clause: Clause, represented_party: str, other_parties: list[str]) -> tuple[str, str | None]:
    text = clause.clause_text

    signal = _SIGNAL_BY_CLAUSE_TYPE.get(clause.clause_type)
    if signal:
        outcome = _attributed_outcome(text, signal, represented_party, other_parties)
        if outcome:
            return outcome

    if "sole discretion" in text.lower():
        outcome = _attributed_outcome(text, SOLE_DISCRETION, represented_party, other_parties)
        if outcome:
            return outcome

    return _mention_based(text, represented_party, other_parties)


def _attributed_outcome(
    text: str, signal: AttributionSignal, represented_party: str, other_parties: list[str]
) -> tuple[str, str] | None:
    attributed_to = attributed_party(text, signal)
    if not attributed_to:
        return None

    if names_match(attributed_to, represented_party):
        if signal.polarity == BURDEN:
            return "high", f"This obligation falls on {represented_party}."
        return "neutral", f"{represented_party} holds this power."

    matched_other = next((o for o in other_parties if names_match(attributed_to, o)), None)
    if not matched_other:
        return None
    if signal.polarity == BURDEN:
        return "low", f"This obligation falls on {matched_other}, not {represented_party}."
    return "high", f"{matched_other} holds this power over {represented_party}."


def _mention_based(text: str, represented_party: str, other_parties: list[str]) -> tuple[str, str | None]:
    lower = text.lower()
    if represented_party.lower() in lower:
        return "high", f"Directly involves {represented_party}."
    matched_other = next((o for o in other_parties if o.lower() in lower), None)
    if matched_other:
        return "low", f"Primarily involves {matched_other}."
    return "neutral", None
