"""Risk analysis pipeline stage."""
from __future__ import annotations

from agent_framework import WorkflowContext, handler

from app.agents.risk_agent import run_risk_analysis
from app.database import repositories as repo
from app.services.risk_severity import classify_risk_level
from app.workflows.base_executor import DbExecutor
from app.workflows.clause_executor import match_clause_id
from app.workflows.pipeline_state import PipelineState
from config import get_settings


class RiskAnalysisExecutor(DbExecutor):
    @handler
    async def run(self, state: PipelineState, ctx: WorkflowContext[PipelineState]) -> None:
        self._log_stage_start(state)
        contract = repo.get_contract(self.db, state.contract_id)
        other_parties = [p for p in (contract.parties or []) if p != state.represented_party]
        result = await run_risk_analysis(
            state.text, represented_party=state.represented_party, other_parties=other_parties
        )
        self._log_agent_run(
            state,
            agent_name="risk_agent",
            input_data={"text_length": len(state.text)},
            output_data=result,
        )

        settings = get_settings()
        rows_data = []
        for r in result.get("risks", []):
            score = int(r["score"])
            confidence = float(r.get("confidence", 0.5))
            rows_data.append(
                {
                    "clause_id": match_clause_id(state.clause_refs, r.get("clause_type")),
                    "risk_type": r["risk_type"],
                    "risk_score": score,
                    "risk_level": classify_risk_level(score),
                    "reason": r["reason"],
                    "recommendation": r.get("recommendation", ""),
                    "suggested_change": r.get("suggested_change"),
                    "confidence": confidence,
                    "requires_human_review": (
                        score >= settings.risk_review_threshold
                        or confidence < settings.confidence_review_threshold
                    ),
                }
            )
        if rows_data:
            repo.add_risks(self.db, state.contract_id, rows_data)

        state.risk_scores.extend(d["risk_score"] for d in rows_data)
        state.confidences.extend(d["confidence"] for d in rows_data)
        state.risks_raw.extend(result.get("risks", []))

        await ctx.send_message(state)
