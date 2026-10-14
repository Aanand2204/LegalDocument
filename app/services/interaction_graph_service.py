"""Synthesizes entity relationships, clause dependencies, risks, and workflows into a graph."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.database import repositories as repo
from app.database.models import Contract
from app.schemas.interaction_graph import (
    GraphStats,
    InteractionGraphResponse,
)
from app.services.clause_personalization import personalize_clauses
from app.services.graph_node_builder import build_clause_nodes, build_party_nodes
from app.services.graph_risk_deadline_builder import (
    build_cross_clause_edges,
    build_deadline_nodes,
    build_risk_nodes,
)
from app.services.graph_workflow_builder import build_agent_workflow


def build_contract_interaction_graph(db: Session, contract: Contract) -> InteractionGraphResponse:
    clauses = repo.list_clauses(db, contract.id)
    raw_parties = contract.parties or []
    represented_party = contract.represented_party

    party_names = list(raw_parties)
    if not party_names:
        party_names = [represented_party, "Counterparty"] if represented_party else ["Party A", "Party B"]

    annotated = personalize_clauses(clauses, represented_party, party_names)
    risks = repo.list_risks(db, contract.id)
    deadlines = repo.list_deadlines(db, contract.id)
    gov_events = repo.list_governance_events(db, contract.id)

    party_nodes, party_id_by_name, client_pid, counter_pid = build_party_nodes(
        party_names, represented_party
    )
    clause_nodes, clause_edges, c_by_id, c_by_type, c_ob, c_prot, count_ob = build_clause_nodes(
        annotated, party_id_by_name, client_pid, counter_pid
    )
    risk_nodes, risk_edges, high_crit_count = build_risk_nodes(risks, c_by_id, c_by_type, client_pid)
    deadline_nodes, deadline_edges = build_deadline_nodes(deadlines, c_by_type, client_pid)
    cross_edges, cross_count = build_cross_clause_edges(c_by_type)

    all_nodes = party_nodes + clause_nodes + risk_nodes + deadline_nodes
    all_edges = clause_edges + risk_edges + deadline_edges + cross_edges

    workflow = build_agent_workflow(contract.status, gov_events)

    stats = GraphStats(
        total_nodes=len(all_nodes),
        total_edges=len(all_edges),
        party_count=len(party_names),
        clause_count=len(clauses),
        risk_count=len(risks),
        deadline_count=len(deadlines),
        high_or_critical_risk_count=high_crit_count,
        cross_clause_interactions=cross_count,
        client_obligations=c_ob,
        client_protections=c_prot,
        counterparty_obligations=count_ob,
        represented_party=represented_party,
        contract_status=contract.status,
    )

    return InteractionGraphResponse(
        contract_id=contract.id,
        contract_number=contract.contract_number,
        filename=contract.filename,
        contract_type=contract.contract_type,
        represented_party=represented_party,
        parties=party_names,
        stats=stats,
        nodes=all_nodes,
        edges=all_edges,
        agent_workflow=workflow,
    )
