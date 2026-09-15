"""Deadline extraction pipeline stage."""
from __future__ import annotations

import datetime as dt

from agent_framework import WorkflowContext, handler

from app.agents.deadline_agent import run_deadline_extraction
from app.database import repositories as repo
from app.workflows.base_executor import DbExecutor
from app.workflows.pipeline_state import PipelineState


class DeadlineExtractionExecutor(DbExecutor):
    @handler
    async def run(self, state: PipelineState, ctx: WorkflowContext[PipelineState]) -> None:
        self._log_stage_start(state)
        result = await run_deadline_extraction(state.text)
        self._log_agent_run(
            state,
            agent_name="deadline_agent",
            input_data={"text_length": len(state.text)},
            output_data=result,
        )

        rows_data = []
        expiry_date: dt.date | None = None
        for d in result.get("deadlines", []):
            date_str = d.get("date")
            if not date_str:
                continue
            deadline_date = dt.date.fromisoformat(date_str)
            if d["deadline_type"] == "expiry_date":
                expiry_date = deadline_date
            rows_data.append(
                {
                    "deadline_type": d["deadline_type"],
                    "deadline_date": deadline_date,
                    "notice_period_days": d.get("notice_period_days"),
                }
            )
        if rows_data:
            repo.add_deadlines(self.db, state.contract_id, rows_data)

        if expiry_date is not None:
            contract = repo.get_contract(self.db, state.contract_id)
            contract.expiry_date = expiry_date
            self.db.commit()

        await ctx.send_message(state)
