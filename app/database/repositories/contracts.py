"""Contract queries, plus the cross-entity dashboard summary."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Contract, Deadline, Risk
from app.database.repositories._shared import persist


def next_contract_number() -> str:
    return f"CNT-{uuid.uuid4().hex[:6].upper()}"


def create_contract(db: Session, **fields) -> Contract:
    return persist(db, Contract(contract_number=next_contract_number(), **fields))


def get_contract(db: Session, contract_id: int) -> Contract | None:
    return db.get(Contract, contract_id)


def list_contracts(
    db: Session, limit: int = 100, offset: int = 0, *, uploaded_by: str | None = None
) -> list[Contract]:
    stmt = select(Contract).order_by(Contract.created_at.desc()).limit(limit).offset(offset)
    if uploaded_by is not None:
        stmt = stmt.where(Contract.uploaded_by == uploaded_by)
    return list(db.scalars(stmt))


def list_contracts_for_user(db: Session, uploaded_by: str) -> list[Contract]:
    """Every contract owned by a user, unpaginated -- for bulk operations
    like clearing all contracts, where list_contracts' default page size
    would silently leave some behind."""
    stmt = select(Contract).where(Contract.uploaded_by == uploaded_by)
    return list(db.scalars(stmt))


def update_contract_status(db: Session, contract: Contract, status: str) -> Contract:
    contract.status = status
    db.commit()
    db.refresh(contract)
    return contract


def dashboard_counts(db: Session, *, uploaded_by: str | None = None) -> dict[str, int]:
    contract_stmt = select(Contract)
    if uploaded_by is not None:
        contract_stmt = contract_stmt.where(Contract.uploaded_by == uploaded_by)
    contracts = list(db.scalars(contract_stmt))
    contract_ids = [c.id for c in contracts]

    if not contract_ids:
        return {
            "total_contracts": 0,
            "high_risk_count": 0,
            "pending_review_count": 0,
            "upcoming_deadline_count": 0,
        }

    risks = list(db.scalars(select(Risk).where(Risk.contract_id.in_(contract_ids))))
    deadlines = list(db.scalars(select(Deadline).where(Deadline.contract_id.in_(contract_ids))))

    return {
        "total_contracts": len(contracts),
        "high_risk_count": sum(1 for r in risks if r.risk_level in ("HIGH", "CRITICAL")),
        "pending_review_count": sum(
            1 for r in risks if r.requires_human_review and r.human_decision is None
        ),
        "upcoming_deadline_count": sum(1 for d in deadlines if d.status != "passed"),
    }
