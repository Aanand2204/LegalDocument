"""Constructs clause nodes and relationship edges for interaction graphs."""
from __future__ import annotations

from app.database.models import Clause
from app.schemas.interaction_graph import GraphEdge, GraphNode
from app.services.graph_constants import classify_clause_category
from app.services.graph_party_builder import build_party_nodes
from app.services.party_attribution import names_match

__all__ = ["build_party_nodes", "build_clause_nodes"]


def build_clause_nodes(
    annotated: list[tuple[Clause, str, str | None, str | None]],
    party_id_by_name: dict[str, str],
    client_pid: str | None,
    counter_pid: str | None,
) -> tuple[list[GraphNode], list[GraphEdge], dict[int, str], dict[str, str], int, int, int]:
    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []
    c_by_id: dict[int, str] = {}
    c_by_type: dict[str, str] = {}
    client_ob, client_prot, counter_ob = 0, 0, 0

    for clause, rel, note, ben in annotated:
        cid = f"clause_{clause.id}"
        c_by_id[clause.id] = cid
        c_by_type[clause.clause_type.lower()] = cid
        cat = classify_clause_category(clause.clause_type)

        nodes.append(
            GraphNode(
                id=cid,
                type="clause",
                label=clause.clause_type,
                sublabel=f"Page {clause.page_number}" if clause.page_number else "Contract Term",
                category=cat,
                relevance=rel,
                confidence=clause.confidence,
                page_number=clause.page_number,
                details={
                    "clause_id": clause.id,
                    "clause_type": clause.clause_type,
                    "text": clause.clause_text,
                    "relevance": rel,
                    "impact_note": note,
                    "benefited_party": ben,
                    "confidence": clause.confidence,
                    "category": cat,
                },
            )
        )

        mutual_set = {"Governing Law", "Dispute Resolution", "Force Majeure"}
        is_mut = bool(
            (ben and any(k in ben.lower() for k in ("mutual", "both")))
            or clause.clause_type in mutual_set
        )

        if is_mut:
            for pid in set(party_id_by_name.values()):
                edges.append(
                    GraphEdge(
                        id=f"e_{pid}_{cid}_mutual",
                        source=pid,
                        target=cid,
                        type="mutual",
                        label="Mutual covenant",
                        direction="bidirectional",
                    )
                )
        else:
            b_pid = next((pid for p, pid in party_id_by_name.items() if ben and names_match(ben, p)), None)
            if b_pid:
                edges.append(
                    GraphEdge(
                        id=f"e_{cid}_{b_pid}_benefit",
                        source=cid,
                        target=b_pid,
                        type="benefit",
                        label="Protects / Benefits",
                        direction="directed",
                    )
                )
                if b_pid == client_pid:
                    client_prot += 1
                o_pid = counter_pid if b_pid == client_pid else client_pid
                if o_pid:
                    edges.append(
                        GraphEdge(
                            id=f"e_{o_pid}_{cid}_obligation",
                            source=o_pid,
                            target=cid,
                            type="obligation",
                            label="Bears obligation / restriction",
                            direction="directed",
                        )
                    )
                    if o_pid == client_pid:
                        client_ob += 1
                    else:
                        counter_ob += 1
            elif client_pid and counter_pid:
                if rel == "high":
                    edges.append(
                        GraphEdge(
                            id=f"e_{client_pid}_{cid}_rel",
                            source=client_pid,
                            target=cid,
                            type="obligation",
                            label="Key obligation",
                            direction="directed",
                        )
                    )
                    client_ob += 1
                    edges.append(
                        GraphEdge(
                            id=f"e_{cid}_{counter_pid}_rel",
                            source=cid,
                            target=counter_pid,
                            type="benefit",
                            label="Counterparty right",
                            direction="directed",
                        )
                    )
                else:
                    edges.append(
                        GraphEdge(
                            id=f"e_{client_pid}_{cid}_neutral",
                            source=client_pid,
                            target=cid,
                            type="mutual",
                            label="Standard term",
                            direction="bidirectional",
                        )
                    )

    return nodes, edges, c_by_id, c_by_type, client_ob, client_prot, counter_ob
