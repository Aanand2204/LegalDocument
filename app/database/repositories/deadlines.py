"""Deadline queries."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Deadline
from app.database.repositories._shared import persist_all


def add_deadlines(db: Session, contract_id: int, deadlines: list[dict]) -> list[Deadline]:
    return persist_all(db, [Deadline(contract_id=contract_id, **d) for d in deadlines])


def list_deadlines(
    db: Session, contract_id: int | None = None, *, contract_ids: set[int] | None = None
) -> list[Deadline]:
    if contract_ids is not None and not contract_ids:
        return []
    stmt = select(Deadline)
    if contract_id is not None:
        stmt = stmt.where(Deadline.contract_id == contract_id)
    if contract_ids is not None:
        stmt = stmt.where(Deadline.contract_id.in_(contract_ids))
    return list(db.scalars(stmt))


def update_deadline_status(db: Session, deadline: Deadline, status: str) -> Deadline:
    deadline.status = status
    db.commit()
    db.refresh(deadline)
    return deadline
