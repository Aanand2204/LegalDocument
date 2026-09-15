"""The Intake -> Clause -> Risk -> Deadline -> Compliance -> Governance
workflow, built on agent_framework's Executor/WorkflowBuilder API."""
from __future__ import annotations

from agent_framework import Workflow, WorkflowBuilder
from sqlalchemy.orm import Session

from app.workflows.clause_executor import ClauseExtractionExecutor
from app.workflows.compliance_executor import ComplianceExecutor
from app.workflows.deadline_executor import DeadlineExtractionExecutor
from app.workflows.governance_executor import GovernanceExecutor
from app.workflows.intake_executor import IntakeExecutor
from app.workflows.pipeline_state import PipelineState
from app.workflows.risk_executor import RiskAnalysisExecutor


def build_workflow(db: Session) -> Workflow:
    intake = IntakeExecutor(db, id="intake")
    clause = ClauseExtractionExecutor(db, id="clause_extraction")
    risk = RiskAnalysisExecutor(db, id="risk_analysis")
    deadline = DeadlineExtractionExecutor(db, id="deadline_extraction")
    compliance = ComplianceExecutor(db, id="compliance")
    governance = GovernanceExecutor(db, id="governance")

    return (
        WorkflowBuilder(start_executor=intake)
        .add_edge(intake, clause)
        .add_edge(clause, risk)
        .add_edge(risk, deadline)
        .add_edge(deadline, compliance)
        .add_edge(compliance, governance)
        .build()
    )


async def run_contract_review(
    db: Session,
    contract_id: int,
    text: str,
    *,
    current_document_hash: str,
    represented_party: str | None = None,
) -> dict:
    workflow = build_workflow(db)
    state = PipelineState(
        contract_id=contract_id,
        text=text,
        current_document_hash=current_document_hash,
        represented_party=represented_party,
    )
    result = await workflow.run(state)
    outputs = result.get_outputs()
    if not outputs:
        raise RuntimeError("Contract review workflow produced no output")
    return outputs[0]
