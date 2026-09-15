"""Clause queries."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Clause
from app.database.repositories._shared import persist_all


def add_clauses(db: Session, contract_id: int, clauses: list[dict]) -> list[Clause]:
    return persist_all(db, [Clause(contract_id=contract_id, **c) for c in clauses])


def list_clauses(db: Session, contract_id: int) -> list[Clause]:
    stmt = select(Clause).where(Clause.contract_id == contract_id)
    return list(db.scalars(stmt))
