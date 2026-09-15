"""Shared base for every pipeline stage."""
from __future__ import annotations

import logging

from agent_framework import Executor
from sqlalchemy.orm import Session

from app.agents.base import model_identity
from app.governance import audit
from app.workflows.pipeline_state import PipelineState

logger = logging.getLogger(__name__)


class DbExecutor(Executor):
    def __init__(self, db: Session, *, id: str) -> None:
        super().__init__(id=id)
        self.db = db

    def _log_stage_start(self, state: PipelineState) -> None:
        logger.info("stage starting: %s (contract %d)", self.id, state.contract_id)

    def _log_agent_run(
        self, state: PipelineState, *, agent_name: str, input_data: dict, output_data: dict
    ) -> None:
        model_name, model_version = model_identity()
        audit.log_agent_run(
            self.db,
            contract_id=state.contract_id,
            agent_name=agent_name,
            model_name=model_name,
            model_version=model_version,
            input_data=input_data,
            output_data=output_data,
        )
