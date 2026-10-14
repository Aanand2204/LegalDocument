"""Evaluates clause impact, party attribution, and relevance tiers."""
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

SIGNAL_BY_CLAUSE_TYPE: dict[str, AttributionSignal] = {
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


def detect_benefited_party(clause: Clause, all_parties: list[str]) -> str | None:
    text = clause.clause_text
    signal = SIGNAL_BY_CLAUSE_TYPE.get(clause.clause_type)
    if signal:
        attributed_to = attributed_party(text, signal)
        if attributed_to:
            matched_actor = next((p for p in all_parties if names_match(attributed_to, p)), attributed_to)
            if signal.polarity == ADVANTAGE:
                return matched_actor
            elif signal.polarity == BURDEN:
                counter = [p for p in all_parties if not names_match(p, matched_actor)]
                return counter[0] if counter else f"Counterparty (to {matched_actor})"

    if "sole discretion" in text.lower():
        attributed_to = attributed_party(text, SOLE_DISCRETION)
        if attributed_to:
            return next((p for p in all_parties if names_match(attributed_to, p)), attributed_to)

    if clause.clause_type in {"Governing Law", "Dispute Resolution", "Force Majeure"}:
        return "Mutual (Both Parties)" if len(all_parties) >= 2 else "Mutual"

    lower = text.lower()
    if "mutual" in lower or "each party" in lower or "both parties" in lower:
        return "Mutual (Both Parties)" if len(all_parties) >= 2 else "Mutual"

    return None


def classify_clause(
    clause: Clause,
    represented_party: str,
    other_parties: list[str],
    all_parties: list[str],
) -> tuple[str, str | None, str | None]:
    text = clause.clause_text
    signal = SIGNAL_BY_CLAUSE_TYPE.get(clause.clause_type)
    if signal:
        outcome = _attributed_outcome(text, signal, represented_party, other_parties)
        if outcome:
            return outcome

    if "sole discretion" in text.lower():
        outcome = _attributed_outcome(text, SOLE_DISCRETION, represented_party, other_parties)
        if outcome:
            return outcome

    return _mention_based(clause, text, represented_party, other_parties, all_parties)


def _attributed_outcome(
    text: str,
    signal: AttributionSignal,
    represented_party: str,
    other_parties: list[str],
) -> tuple[str, str, str | None] | None:
    attributed_to = attributed_party(text, signal)
    if not attributed_to:
        return None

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
    benefited = detect_benefited_party(clause, all_parties)

    mutual_types = {"Governing Law", "Dispute Resolution", "Force Majeure"}
    is_mutual = (
        "mutual" in lower
        or "each party" in lower
        or "both parties" in lower
        or clause.clause_type in mutual_types
    )
    if is_mutual:
        return "neutral", "Mutual provision applying across parties.", "Mutual (Both Parties)"

    if has_rep and matched_other:
        note = f"Directly governs interactions between {represented_party} and {matched_other}."
        return "high", note, benefited or "Mutual"
    if has_rep:
        return "high", f"Directly involves and impacts {represented_party}.", benefited
    if matched_other:
        return "low", f"Primarily involves {matched_other}.", benefited
    return "neutral", "Standard terms applying across parties.", benefited
