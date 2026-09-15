"""Intake pipeline stage."""
from __future__ import annotations

from agent_framework import WorkflowContext, handler

from app.database import repositories as repo
from app.services.intake_service import detect_parties
from app.workflows.base_executor import DbExecutor
from app.workflows.pipeline_state import PipelineState


class IntakeExecutor(DbExecutor):
    @handler
    async def run(self, state: PipelineState, ctx: WorkflowContext[PipelineState]) -> None:
        self._log_stage_start(state)
        contract = repo.get_contract(self.db, state.contract_id)
        result = await detect_parties(self.db, contract, state.text)
        self._log_agent_run(
            state,
            agent_name="intake_agent",
            input_data={"text_length": len(state.text)},
            output_data=result,
        )

        await ctx.send_message(state)
