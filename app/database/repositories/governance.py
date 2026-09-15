"""Governance-event and audit-log queries."""
from __future__ import annotations

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.database.models import AuditLog, GovernanceEvent
from app.database.repositories._shared import persist


def log_governance_event(db: Session, contract_id: int, **fields) -> GovernanceEvent:
    return persist(db, GovernanceEvent(contract_id=contract_id, **fields))


def list_governance_events(db: Session, contract_id: int) -> list[GovernanceEvent]:
    stmt = select(GovernanceEvent).where(GovernanceEvent.contract_id == contract_id)
    return list(db.scalars(stmt))


def delete_governance_events_for_contracts(db: Session, contract_ids: list[int]) -> None:
    """GovernanceEvent has no ORM relationship()/cascade back to Contract,
    so deleting a contract without this first would violate its FK."""
    if not contract_ids:
        return
    db.execute(delete(GovernanceEvent).where(GovernanceEvent.contract_id.in_(contract_ids)))


def log_audit(db: Session, *, user: str, action: str, resource: str, details: str | None = None) -> AuditLog:
    return persist(db, AuditLog(user=user, action=action, resource=resource, details=details))


def list_audit_logs(db: Session, resource: str | None = None) -> list[AuditLog]:
    stmt = select(AuditLog)
    if resource is not None:
        stmt = stmt.where(AuditLog.resource == resource)
    return list(db.scalars(stmt).unique())
