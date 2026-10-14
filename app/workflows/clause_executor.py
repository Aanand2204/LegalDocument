"""Clause extraction pipeline stage."""
from __future__ import annotations

from agent_framework import WorkflowContext, handler

from app.agents.clause_agent import run_clause_extraction
from app.database import repositories as repo
from app.workflows.base_executor import DbExecutor
from app.workflows.pipeline_state import PipelineState


def match_clause_id(clause_refs: list[dict], clause_type: str | None) -> int | None:
    if not clause_type:
        return None
    for ref in clause_refs:
        if ref["clause_type"].lower() == clause_type.lower():
            return ref["id"]
    return None


class ClauseExtractionExecutor(DbExecutor):
    @handler
    async def run(self, state: PipelineState, ctx: WorkflowContext[PipelineState]) -> None:
        self._log_stage_start(state)
        contract = repo.get_contract(self.db, state.contract_id)
        other_parties = (
            [p for p in (contract.parties or []) if p != state.represented_party]
            if contract
            else None
        )
        result = await run_clause_extraction(
            state.text,
            represented_party=state.represented_party,
            other_parties=other_parties,
        )
        self._log_agent_run(
            state,
            agent_name="clause_agent",
            input_data={
                "text_length": len(state.text),
                "represented_party": state.represented_party,
            },
            output_data=result,
        )

        rows = repo.add_clauses(
            self.db,
            state.contract_id,
            [
                {
                    "clause_type": c["clause_type"],
                    "clause_text": c.get("text", ""),
                    "page_number": c.get("page_number"),
                    "confidence": c.get("confidence"),
                }
                for c in result.get("clauses", [])
            ],
        )
        state.clause_refs = [{"id": row.id, "clause_type": row.clause_type} for row in rows]

        await ctx.send_message(state)
