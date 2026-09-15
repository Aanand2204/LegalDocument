"""Thin per-entity query helpers, kept out of the API route handlers.

Split into one module per entity; re-exported here so existing callers'
`from app.database import repositories as repo; repo.get_contract(...)`
keeps working unchanged.
"""
from __future__ import annotations

from app.database.repositories.auth import (
    create_session,
    create_user,
    delete_user,
    get_user,
    get_user_by_email,
    get_valid_session,
    revoke_session,
    touch_session,
    update_user_profile,
)
from app.database.repositories.clauses import add_clauses, list_clauses
from app.database.repositories.contracts import (
    create_contract,
    dashboard_counts,
    get_contract,
    list_contracts,
    list_contracts_for_user,
    update_contract_status,
)
from app.database.repositories.deadlines import add_deadlines, list_deadlines, update_deadline_status
from app.database.repositories.governance import (
    delete_governance_events_for_contracts,
    list_audit_logs,
    list_governance_events,
    log_audit,
    log_governance_event,
)
from app.database.repositories.reviews import create_review
from app.database.repositories.risks import (
    add_risks,
    delete_risks_for_contracts,
    get_risk,
    list_risks,
    record_risk_decision,
)

__all__ = [
    "add_clauses",
    "add_deadlines",
    "add_risks",
    "create_contract",
    "create_review",
    "create_session",
    "create_user",
    "dashboard_counts",
    "delete_governance_events_for_contracts",
    "delete_risks_for_contracts",
    "delete_user",
    "get_contract",
    "get_risk",
    "get_user",
    "get_user_by_email",
    "get_valid_session",
    "list_audit_logs",
    "list_clauses",
    "list_contracts",
    "list_contracts_for_user",
    "list_deadlines",
    "list_governance_events",
    "list_risks",
    "log_audit",
    "log_governance_event",
    "record_risk_decision",
    "revoke_session",
    "touch_session",
    "update_contract_status",
    "update_deadline_status",
    "update_user_profile",
]
