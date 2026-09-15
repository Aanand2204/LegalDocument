"""Risk queries and human-decision recording."""
from __future__ import annotations

import datetime as dt

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database.models import Risk
from app.database.repositories._shared import persist_all


def add_risks(db: Session, contract_id: int, risks: list[dict]) -> list[Risk]:
    return persist_all(db, [Risk(contract_id=contract_id, **r) for r in risks])


def delete_risks_for_contracts(db: Session, contract_ids: list[int]) -> None:
    """Risk.clause_id has no relationship() modeling its FK to Clause, so
    Contract's cascade delete doesn't know to order Risk before Clause --
    delete Risks explicitly first to avoid violating that FK."""
    if not contract_ids:
        return
    db.execute(delete(Risk).where(Risk.contract_id.in_(contract_ids)))


def list_risks(db: Session, contract_id: int) -> list[Risk]:
    stmt = select(Risk).where(Risk.contract_id == contract_id)
    return list(db.scalars(stmt))


def get_risk(db: Session, risk_id: int) -> Risk | None:
    return db.get(Risk, risk_id)


def record_risk_decision(
    db: Session, risk: Risk, *, decision: str, reason: str | None, reviewed_by: str
) -> Risk:
    risk.human_decision = decision
    risk.human_reason = reason
    risk.reviewed_by = reviewed_by
    risk.reviewed_at = dt.datetime.now(dt.UTC)
    db.commit()
    db.refresh(risk)
    return risk
