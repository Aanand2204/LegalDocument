"""Contract upload, listing, and retrieval endpoints."""
from __future__ import annotations

from fastapi import Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.contracts import router
from app.api.deps import CurrentUser, get_current_user, get_db, require_owned_contract
from app.database import repositories as repo
from app.governance import audit
from app.schemas.contract import (
    ClearContractsResponse,
    ContractDetail,
    ContractSummary,
    ContractUploadResponse,
)
from app.services import document_service
from app.services.contract_reset_service import clear_all_contracts
from config import get_settings


@router.post("/upload", response_model=ContractUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_contract(
    file: UploadFile,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    if not file.filename:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Uploaded file has no filename")

    data = await file.read()
    try:
        extracted = document_service.extract_document(file.filename, data)
    except document_service.UnsupportedDocumentType as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc

    settings = get_settings()
    dest_path = settings.documents_path / f"{extracted.sha256}_{file.filename}"
    dest_path.write_bytes(data)

    contract = repo.create_contract(
        db,
        filename=file.filename,
        document_path=str(dest_path),
        document_hash=extracted.sha256,
        uploaded_by=user.email,
        status="uploaded",
    )
    audit.log_user_action(db, user=user.email, action="upload_contract", resource=f"contract:{contract.id}")

    return ContractUploadResponse(
        id=contract.id,
        contract_number=contract.contract_number,
        filename=contract.filename,
        status=contract.status,
        document_hash=contract.document_hash,
    )


@router.get("", response_model=list[ContractSummary])
def list_contracts(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    return repo.list_contracts(db, uploaded_by=user.email)


@router.delete("", response_model=ClearContractsResponse)
def clear_contracts(
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    deleted = clear_all_contracts(db, uploaded_by=user.email)
    audit.log_user_action(db, user=user.email, action="clear_all_contracts", resource="contracts:all")
    return ClearContractsResponse(deleted=deleted)


@router.get("/{contract_id}", response_model=ContractDetail)
def get_contract(
    contract_id: int,
    db: Session = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
):
    return require_owned_contract(db, contract_id, user)
