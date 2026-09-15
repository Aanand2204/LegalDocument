"""Deadline model — a renewal/expiry/notice date extracted for a contract."""
from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.database.models._shared import utcnow

if TYPE_CHECKING:
    from app.database.models.contract import Contract


class Deadline(Base):
    __tablename__ = "deadlines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    contract_id: Mapped[int] = mapped_column(ForeignKey("contracts.id"), index=True)
    deadline_type: Mapped[str] = mapped_column(String(50))
    deadline_date: Mapped[dt.date] = mapped_column()
    notice_period_days: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # upcoming -> notified_90 -> notified_30 -> notified_7 -> passed
    status: Mapped[str] = mapped_column(String(20), default="upcoming")
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    contract: Mapped[Contract] = relationship(back_populates="deadlines")
