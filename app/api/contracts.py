"""Contract router. Route handlers live in contracts_upload.py and
contracts_analysis.py, each imported below for their side effect of
registering routes onto this shared router."""
from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/contracts", tags=["contracts"])

from app.api import contracts_analysis, contracts_upload  # noqa: E402,F401
