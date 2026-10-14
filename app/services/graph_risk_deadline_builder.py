"""Builds risk nodes, deadline nodes, and relationship edges."""
from __future__ import annotations

from app.database.models import Deadline, Risk
from app.schemas.interaction_graph import GraphEdge, GraphNode
from app.services.graph_cross_clause_builder import build_cross_clause_edges

__all__ = ["build_risk_nodes", "build_deadline_nodes", "build_cross_clause_edges"]


def build_risk_nodes(
    risks: list[Risk],
    clause_node_by_id: dict[int, str],
    clause_node_by_type: dict[str, str],
    client_pid: str | None,
) -> tuple[list[GraphNode], list[GraphEdge], int]:
    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []
    high_or_critical_count = 0

    for risk in risks:
        r_node_id = f"risk_{risk.id}"
        if risk.risk_score >= 61 or risk.risk_level in ("HIGH", "CRITICAL"):
            high_or_critical_count += 1

        rev = risk.requires_human_review and not risk.human_decision
        status = "Needs review" if rev else (risk.human_decision or "Assessed")
        details = {
            "risk_id": risk.id, "risk_type": risk.risk_type, "risk_level": risk.risk_level,
            "risk_score": risk.risk_score, "reason": risk.reason, "recommendation": risk.recommendation,
            "suggested_change": risk.suggested_change, "requires_human_review": risk.requires_human_review,
            "human_decision": risk.human_decision,
            "human_reason": risk.human_reason,
            "clause_id": risk.clause_id,
        }
        nodes.append(
            GraphNode(
                id=r_node_id,
                type="risk",
                label=f"{risk.risk_type} ({risk.risk_score}/100)",
                sublabel=f"{risk.risk_level} Risk · Score {risk.risk_score}",
                risk_level=risk.risk_level,
                risk_score=risk.risk_score,
                confidence=risk.confidence,
                status=status,
                details=details,
            )
        )

        target_clause_node = clause_node_by_id.get(risk.clause_id) if risk.clause_id else None
        if not target_clause_node:
            for c_type, c_nid in clause_node_by_type.items():
                if c_type in risk.risk_type.lower() or risk.risk_type.lower() in c_type:
                    target_clause_node = c_nid
                    break

        if target_clause_node:
            edges.append(
                GraphEdge(
                    id=f"e_{target_clause_node}_{r_node_id}",
                    source=target_clause_node,
                    target=r_node_id,
                    type="risk",
                    label=f"{risk.risk_level} ({risk.risk_score})",
                    severity=risk.risk_level,
                    direction="directed",
                    details={"score": risk.risk_score, "level": risk.risk_level},
                )
            )
        elif client_pid:
            edges.append(
                GraphEdge(
                    id=f"e_{client_pid}_{r_node_id}_direct",
                    source=client_pid,
                    target=r_node_id,
                    type="risk",
                    label=f"Exposure ({risk.risk_score})",
                    severity=risk.risk_level,
                    direction="directed",
                )
            )

    return nodes, edges, high_or_critical_count


def build_deadline_nodes(
    deadlines: list[Deadline], clause_node_by_type: dict[str, str], client_pid: str | None
) -> tuple[list[GraphNode], list[GraphEdge]]:
    nodes: list[GraphNode] = []
    edges: list[GraphEdge] = []

    for deadline in deadlines:
        d_node_id = f"deadline_{deadline.id}"
        date_val = getattr(deadline, "deadline_date", None)
        date_str = date_val.strftime("%b %d, %Y") if date_val else "Milestone"
        notice = getattr(deadline, "notice_period_days", None)
        notice_str = f" ({notice}d notice)" if notice else ""
        d_type = getattr(deadline, "deadline_type", "Deadline")

        nodes.append(
            GraphNode(
                id=d_node_id,
                type="deadline",
                label=d_type,
                sublabel=f"Due {date_str}{notice_str}",
                category="Notice & Milestone",
                status=getattr(deadline, "status", "upcoming"),
                details={
                    "deadline_id": deadline.id,
                    "deadline_type": d_type,
                    "deadline_date": date_val.isoformat() if date_val else None,
                    "notice_period_days": notice,
                    "status": getattr(deadline, "status", "upcoming"),
                },
            )
        )

        target_clause_node = None
        d_type_lower = (d_type or "").lower()
        for c_type, c_nid in clause_node_by_type.items():
            if any(k in d_type_lower and k in c_type for k in ("terminat", "renew", "pay", "audit")):
                target_clause_node = c_nid
                break

        if target_clause_node:
            edges.append(
                GraphEdge(
                    id=f"e_{target_clause_node}_{d_node_id}",
                    source=target_clause_node,
                    target=d_node_id,
                    type="deadline",
                    label=d_type,
                    direction="directed",
                )
            )
        elif client_pid:
            edges.append(
                GraphEdge(
                    id=f"e_{client_pid}_{d_node_id}",
                    source=client_pid,
                    target=d_node_id,
                    type="deadline",
                    label="Compliance milestone",
                    direction="directed",
                )
            )

    return nodes, edges
