"""Bulk-deletes a user's contracts and everything that hangs off them --
used by the "Clear all contracts" reset action. Cleans up governance
events and on-disk documents explicitly, since neither is reachable
through Contract's own ORM relationships/cascade."""
from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session

from app.database import repositories as repo


def clear_all_contracts(db: Session, *, uploaded_by: str) -> int:
    contracts = repo.list_contracts_for_user(db, uploaded_by=uploaded_by)
    if not contracts:
        return 0

    contract_ids = [c.id for c in contracts]
    repo.delete_governance_events_for_contracts(db, contract_ids)
    repo.delete_risks_for_contracts(db, contract_ids)
    db.flush()  # both must be gone before contracts (and their clauses) are deleted (FK, not deferrable)

    for contract in contracts:
        Path(contract.document_path).unlink(missing_ok=True)
        db.delete(contract)

    db.commit()
    return len(contracts)
