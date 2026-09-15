"""Contract model — the root entity every clause, risk, deadline, and review
hangs off of."""
from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

from sqlalchemy import JSON, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.database.models._shared import utcnow

if TYPE_CHECKING:
    from app.database.models.clause import Clause
    from app.database.models.deadline import Deadline
    from app.database.models.review import Review
    from app.database.models.risk import Risk


class Contract(Base):
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    contract_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    filename: Mapped[str] = mapped_column(String(255))
    contract_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    parties: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    represented_party: Mapped[str | None] = mapped_column(String(255), nullable=True)
    effective_date: Mapped[dt.date | None] = mapped_column(nullable=True)
    expiry_date: Mapped[dt.date | None] = mapped_column(nullable=True)

    # uploaded -> analyzing -> analyzed -> under_review -> approved | rejected
    status: Mapped[str] = mapped_column(String(20), default="uploaded")

    document_path: Mapped[str] = mapped_column(String(500))
    document_hash: Mapped[str] = mapped_column(String(64))
    uploaded_by: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    clauses: Mapped[list[Clause]] = relationship(
        back_populates="contract", cascade="all, delete-orphan"
    )
    risks: Mapped[list[Risk]] = relationship(back_populates="contract", cascade="all, delete-orphan")
    deadlines: Mapped[list[Deadline]] = relationship(
        back_populates="contract", cascade="all, delete-orphan"
    )
    reviews: Mapped[list[Review]] = relationship(
        back_populates="contract", cascade="all, delete-orphan"
    )

    @property
    def latest_review(self) -> Review | None:
        return max(self.reviews, key=lambda r: r.reviewed_at, default=None)
