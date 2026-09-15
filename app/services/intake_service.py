"""Party/contract-type detection, shared by the intake pipeline stage and
the pre-analysis party-detection endpoint."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.orm import Session

from app.agents.intake_agent import run_intake
from app.database.models import Contract


async def detect_parties(db: Session, contract: Contract, text: str) -> dict:
    result = await run_intake(text)
    contract.contract_type = result.get("contract_type")
    contract.parties = result.get("parties") or []
    effective_date = result.get("effective_date")
    if effective_date:
        contract.effective_date = dt.date.fromisoformat(effective_date)
    db.commit()
    return result
