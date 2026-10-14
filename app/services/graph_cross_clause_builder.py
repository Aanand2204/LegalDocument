"""Builds cross-clause legal interaction and dependency edges."""
from __future__ import annotations

from app.schemas.interaction_graph import GraphEdge
from app.services.graph_constants import CROSS_CLAUSE_INTERACTIONS


def build_cross_clause_edges(clause_node_by_type: dict[str, str]) -> tuple[list[GraphEdge], int]:
    edges: list[GraphEdge] = []
    count = 0
    for type_a, type_b, description in CROSS_CLAUSE_INTERACTIONS:
        node_a = clause_node_by_type.get(type_a.lower())
        node_b = clause_node_by_type.get(type_b.lower())
        if node_a and node_b and node_a != node_b:
            edges.append(
                GraphEdge(
                    id=f"e_{node_a}_{node_b}_cross",
                    source=node_a,
                    target=node_b,
                    type="cross_clause",
                    label=description,
                    direction="bidirectional",
                    details={"relationship": description, "from_type": type_a, "to_type": type_b},
                )
            )
            count += 1
    return edges, count
