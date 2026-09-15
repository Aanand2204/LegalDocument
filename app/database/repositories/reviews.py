"""Review queries."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.models import Review
from app.database.repositories._shared import persist


def create_review(db: Session, contract_id: int, **fields) -> Review:
    return persist(db, Review(contract_id=contract_id, **fields))
