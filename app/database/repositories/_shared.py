"""Helpers shared by more than one repository module."""
from __future__ import annotations

from typing import TypeVar

from sqlalchemy.orm import Session

_Row = TypeVar("_Row")


def persist(db: Session, row: _Row) -> _Row:
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def persist_all(db: Session, rows: list[_Row]) -> list[_Row]:
    db.add_all(rows)
    db.commit()
    for row in rows:
        db.refresh(row)
    return rows
