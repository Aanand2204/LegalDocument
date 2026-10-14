"""Contract router combining handlers from upload and analysis submodules."""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter(prefix="/contracts", tags=["contracts"])

from app.api import contracts_analysis, contracts_upload  # noqa: E402,F401
