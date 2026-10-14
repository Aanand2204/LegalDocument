"""Contract AI-analysis and compliance endpoints."""
from __future__ import annotations

from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.contracts import router
from app.api.deps import CurrentUser, get_current_user, get_db, require_owned_contract
from app.database import repositories as repo
from app.governance import audit
from app.schemas.contract import (
    AnalyzeRequest,
    ComplianceResponse,
    ContractAnalyzeResponse,
    PartyDetectionResponse,
)
from app.schemas.interaction_graph import InteractionGraphResponse
from app.services import document_service
from app.services.compliance_service import compute_compliance
from app.services.intake_service import detect_parties
from app.services.interaction_graph_service import build_contract_interaction_graph
from app.workflows.contract_review import run_contract_review


@router.post("/{contract_id}/detect-parties", response_model=PartyDetectionResponse)
async def detect_contract_parties(
    contract_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    contract = require_owned_contract(db, contract_id, user)
    extracted = document_service.extract_stored_document(contract.document_path, contract.filename)

    await detect_parties(db, contract, extracted.text)

    return PartyDetectionResponse(
        contract_type=contract.contract_type,
        parties=contract.parties or [],
        effective_date=contract.effective_date,
    )


@router.post("/{contract_id}/analyze", response_model=ContractAnalyzeResponse)
async def analyze_contract(
    contract_id: int,
    payload: AnalyzeRequest | None = None,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    contract = require_owned_contract(db, contract_id, user)
    if payload and payload.represented_party:
        contract.represented_party = payload.represented_party
        db.commit()

    extracted = document_service.extract_stored_document(contract.document_path, contract.filename)

    repo.update_contract_status(db, contract, "analyzing")
    result = await run_contract_review(
        db,
        contract_id,
        extracted.text,
        current_document_hash=extracted.sha256,
        represented_party=contract.represented_party,
    )

    audit.log_user_action(
        db, user=user.email, action="analyze_contract", resource=f"contract:{contract_id}"
    )

    return ContractAnalyzeResponse(**result)


@router.get("/{contract_id}/compliance", response_model=ComplianceResponse)
async def get_contract_compliance(
    contract_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    contract = require_owned_contract(db, contract_id, user)

    clauses = repo.list_clauses(db, contract_id)
    found_clause_types = [c.clause_type for c in clauses]

    policy, result = await compute_compliance(contract, found_clause_types)

    return ComplianceResponse(
        policy_id=policy.policy_id,
        policy_name=policy.name,
        results=result.get("results", []),
        violations=result.get("violations", []),
        score=float(result.get("score", 100.0)),
    )


@router.get("/{contract_id}/interaction-graph", response_model=InteractionGraphResponse)
async def get_contract_interaction_graph(
    contract_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    contract = require_owned_contract(db, contract_id, user)
    if contract.status == "uploaded":
        raise HTTPException(
            status_code=400,
            detail="Contract AI analysis must be completed before the interaction graph is available.",
        )
    return build_contract_interaction_graph(db, contract)

