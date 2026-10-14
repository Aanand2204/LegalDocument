"""Constructs party nodes and resolves client and counterparty identifiers."""
from __future__ import annotations

from app.schemas.interaction_graph import GraphNode
from app.services.party_attribution import names_match


def build_party_nodes(
    party_names: list[str], represented_party: str | None
) -> tuple[list[GraphNode], dict[str, str], str | None, str | None]:
    nodes: list[GraphNode] = []
    party_id_by_name: dict[str, str] = {}
    for i, name in enumerate(party_names):
        p_id = f"party_{i+1}"
        party_id_by_name[name.lower()] = p_id
        is_client = bool(represented_party and names_match(name, represented_party))
        nodes.append(
            GraphNode(
                id=p_id,
                type="party",
                label=name,
                sublabel="Represented Client" if is_client else "Contract Counterparty",
                role="represented" if is_client else "counterparty",
                status="Active Party",
                details={
                    "is_represented": is_client,
                    "party_name": name,
                    "contract_role": "Client / Principal" if is_client else "Counterparty",
                },
            )
        )

    def find_id(name: str | None) -> str | None:
        if not name:
            return None
        return next((pid for p, pid in party_id_by_name.items() if names_match(name, p)), None)

    client_pid = find_id(represented_party) or (
        party_id_by_name.get(party_names[0].lower()) if party_names else None
    )
    counter_pid = next((pid for p, pid in party_id_by_name.items() if pid != client_pid), None)
    return nodes, party_id_by_name, client_pid, counter_pid
