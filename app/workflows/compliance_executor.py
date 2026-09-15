"""Compliance pipeline stage."""
from __future__ import annotations

from agent_framework import WorkflowContext, handler

from app.database import repositories as repo
from app.services.compliance_service import compute_compliance
from app.workflows.base_executor import DbExecutor
from app.workflows.pipeline_state import PipelineState


class ComplianceExecutor(DbExecutor):
    @handler
    async def run(self, state: PipelineState, ctx: WorkflowContext[PipelineState]) -> None:
        self._log_stage_start(state)
        contract = repo.get_contract(self.db, state.contract_id)
        found_clause_types = [ref["clause_type"] for ref in state.clause_refs]

        policy, result = await compute_compliance(contract, found_clause_types)
        self._log_agent_run(
            state,
            agent_name="compliance_agent",
            input_data={"found": found_clause_types, "required": list(policy.required_clause_types)},
            output_data=result,
        )

        state.compliance_score = float(result.get("score", 0.0))
        state.compliance_violations = list(result.get("violations", []))

        await ctx.send_message(state)
