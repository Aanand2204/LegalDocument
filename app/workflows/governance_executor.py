"""Terminal governance pipeline stage — yields a recommendation only
(RULE-001): no code path here sets Contract.status to approved/rejected."""
from __future__ import annotations

from agent_framework import WorkflowContext, handler

from app.agents.base import model_identity
from app.database import repositories as repo
from app.governance import audit
from app.governance.evaluator import evaluate
from app.services import notification_service
from app.workflows.base_executor import DbExecutor
from app.workflows.pipeline_state import PipelineState
from config import get_settings


class GovernanceExecutor(DbExecutor):
    @handler
    async def run(self, state: PipelineState, ctx: WorkflowContext[None, dict]) -> None:
        self._log_stage_start(state)
        contract = repo.get_contract(self.db, state.contract_id)
        model_name, model_version = model_identity()
        log_text = " ".join(
            f"{r.get('reason', '')} {r.get('recommendation', '')}" for r in state.risks_raw
        )

        decision = evaluate(
            risk_scores=state.risk_scores,
            confidences=state.confidences,
            risks=state.risks_raw,
            audit_event_logged=True,
            original_document_hash=contract.document_hash,
            current_document_hash=state.current_document_hash,
            log_text=log_text,
            model_name=model_name,
            model_version=model_version,
        )
        audit.log_governance_decision(self.db, contract_id=state.contract_id, decision=decision)

        new_status = "under_review" if decision.requires_human_review else "analyzed"
        repo.update_contract_status(self.db, contract, new_status)

        high_or_critical = sum(1 for s in state.risk_scores if s >= get_settings().risk_review_threshold)
        if decision.requires_human_review:
            notification_service.notify_human_review_required(contract=contract, risk_count=high_or_critical)

        await ctx.yield_output(
            {
                "contract_id": state.contract_id,
                "status": new_status,
                "requires_human_review": decision.requires_human_review,
                "clause_count": len(state.clause_refs),
                "risk_count": len(state.risk_scores),
                "high_or_critical_risk_count": high_or_critical,
                "compliance_score": state.compliance_score,
                "compliance_violations": state.compliance_violations,
            }
        )
