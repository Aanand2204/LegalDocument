"""Annotates extracted clauses with impact notes and relevance tiers for represented party."""
from __future__ import annotations

from app.database.models import Clause
from app.services.clause_impact_evaluator import classify_clause, detect_benefited_party
from app.services.party_attribution import names_match

_RELEVANCE_ORDER = {"high": 0, "neutral": 1, "low": 2}


def personalize_clauses(
    clauses: list[Clause], represented_party: str | None, all_parties: list[str]
) -> list[tuple[Clause, str, str | None, str | None]]:
    """Returns (clause, relevance, impact_note, benefited_party) quadruples sorted by relevance."""
    if not represented_party:
        return [
            (c, "neutral", None, detect_benefited_party(c, all_parties))
            for c in clauses
        ]

    other_parties = [p for p in all_parties if not names_match(p, represented_party)]
    annotated = [
        (c, *classify_clause(c, represented_party, other_parties, all_parties))
        for c in clauses
    ]
    annotated.sort(key=lambda item: _RELEVANCE_ORDER[item[1]])
    return annotated
