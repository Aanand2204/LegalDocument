"""Annotates extracted clauses with an impact note and relevance tier for
the lawyer's represented party. Presentation-layer only -- never alters
the underlying clause_text."""
from __future__ import annotations

from app.database.models import Clause
from app.services.party_attribution import (
    ADVANTAGE,
    AUDIT,
    BURDEN,
    CONFIDENTIALITY,
    INDEMNIFICATION,
    INSURANCE,
    LIABILITY,
    NON_COMPETE,
    PAYMENT,
    SOLE_DISCRETION,
    TERMINATION,
    AttributionSignal,
    attributed_party,
    names_match,
)

_RELEVANCE_ORDER = {"high": 0, "neutral": 1, "low": 2}
_SIGNAL_BY_CLAUSE_TYPE = {
    "Indemnification": INDEMNIFICATION,
    "Liability": LIABILITY,
    "Payment Terms": PAYMENT,
    "Termination": TERMINATION,
    "Confidentiality": CONFIDENTIALITY,
    "Non-compete": NON_COMPETE,
    "Non-solicitation": NON_COMPETE,
    "Audit Rights": AUDIT,
    "Insurance": INSURANCE,
}


def personalize_clauses(
    clauses: list[Clause], represented_party: str | None, all_parties: list[str]
) -> list[tuple[Clause, str, str | None, str | None]]:
    """Returns (clause, relevance, impact_note, benefited_party) quadruples,
    sorted so clauses most relevant to the represented party come first."""
    if not represented_party:
        return [
            (c, "neutral", None, _detect_benefited_party(c, all_parties))
            for c in clauses
        ]

    other_parties = [p for p in all_parties if not names_match(p, represented_party)]
    annotated = [(c, *_classify(c, represented_party, other_parties, all_parties)) for c in clauses]
    annotated.sort(key=lambda item: _RELEVANCE_ORDER[item[1]])
    return annotated


def _detect_benefited_party(clause: Clause, all_parties: list[str]) -> str | None:
    text = clause.clause_text
    signal = _SIGNAL_BY_CLAUSE_TYPE.get(clause.clause_type)
    if signal:
        attributed_to = attributed_party(text, signal)
        if attributed_to:
            matched_actor = next((p for p in all_parties if names_match(attributed_to, p)), attributed_to)
            if signal.polarity == ADVANTAGE:
                return matched_actor
            elif signal.polarity == BURDEN:
                counter = [p for p in all_parties if not names_match(p, matched_actor)]
                if counter:
                    return counter[0]
                return f"Counterparty (to {matched_actor})"

    if "sole discretion" in text.lower():
        attributed_to = attributed_party(text, SOLE_DISCRETION)
        if attributed_to:
            matched_actor = next((p for p in all_parties if names_match(attributed_to, p)), attributed_to)
            return matched_actor

    if clause.clause_type in {"Governing Law", "Dispute Resolution", "Force Majeure"}:
        return "Mutual (Both Parties)" if len(all_parties) >= 2 else "Mutual"

    lower = text.lower()
    if "mutual" in lower or "each party" in lower or "both parties" in lower:
        return "Mutual (Both Parties)" if len(all_parties) >= 2 else "Mutual"

    return None


def _classify(
    clause: Clause,
    represented_party: str,
    other_parties: list[str],
    all_parties: list[str],
) -> tuple[str, str | None, str | None]:
    text = clause.clause_text

    signal = _SIGNAL_BY_CLAUSE_TYPE.get(clause.clause_type)
    if signal:
        outcome = _attributed_outcome(text, signal, represented_party, other_parties, all_parties)
        if outcome:
            return outcome

    if "sole discretion" in text.lower():
        outcome = _attributed_outcome(text, SOLE_DISCRETION, represented_party, other_parties, all_parties)
        if outcome:
            return outcome

    return _mention_based(clause, text, represented_party, other_parties, all_parties)


def _attributed_outcome(
    text: str,
    signal: AttributionSignal,
    represented_party: str,
    other_parties: list[str],
    all_parties: list[str],
) -> tuple[str, str, str | None] | None:
    attributed_to = attributed_party(text, signal)
    if not attributed_to:
        return None

    # Compute which party benefits
    benefited_party = None
    if signal.polarity == ADVANTAGE:
        if names_match(attributed_to, represented_party):
            benefited_party = represented_party
        else:
            matched = next((o for o in other_parties if names_match(attributed_to, o)), None)
            benefited_party = matched or attributed_to
    elif signal.polarity == BURDEN:
        if names_match(attributed_to, represented_party):
            benefited_party = other_parties[0] if other_parties else "Counterparty"
        else:
            benefited_party = represented_party

    if names_match(attributed_to, represented_party):
        if signal.polarity == BURDEN:
            return "high", f"This obligation directly falls on {represented_party}.", benefited_party
        return "neutral", f"{represented_party} holds this power/right.", benefited_party

    matched_other = next((o for o in other_parties if names_match(attributed_to, o)), None)
    if not matched_other:
        return None
    if signal.polarity == BURDEN:
        return "low", f"This obligation falls on {matched_other}, not {represented_party}.", benefited_party
    return "high", f"{matched_other} holds this power over {represented_party}.", benefited_party


def _mention_based(
    clause: Clause,
    text: str,
    represented_party: str,
    other_parties: list[str],
    all_parties: list[str],
) -> tuple[str, str | None, str | None]:
    lower = text.lower()
    has_rep = represented_party.lower() in lower
    matched_other = next((o for o in other_parties if o.lower() in lower), None)
    benefited = _detect_benefited_party(clause, all_parties)

    if "mutual" in lower or "each party" in lower or "both parties" in lower or clause.clause_type in {"Governing Law", "Dispute Resolution", "Force Majeure"}:
        return "neutral", f"Mutual provision applying across parties.", "Mutual (Both Parties)"

    if has_rep and matched_other:
        return "high", f"Directly governs interactions between {represented_party} and {matched_other}.", benefited or "Mutual"
    if has_rep:
        return "high", f"Directly involves and impacts {represented_party}.", benefited
    if matched_other:
        return "low", f"Primarily involves {matched_other}.", benefited
    return "neutral", f"Standard terms applying across parties.", benefited
