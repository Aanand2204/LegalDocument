"""Builds AI agent execution pipeline workflow nodes and edges for the graph."""
from __future__ import annotations

from typing import Any

from app.schemas.interaction_graph import AgentWorkflowData, AgentWorkflowEdge, AgentWorkflowNode
from app.services.graph_constants import AGENT_INFO_BY_NAME

PIPELINE_STAGES = [
    "intake_agent",
    "clause_agent",
    "risk_agent",
    "deadline_agent",
    "compliance",
    "governance",
]


def build_agent_workflow(contract_status: str, gov_events: list[Any]) -> AgentWorkflowData:
    event_by_agent: dict[str, Any] = {}
    for ev in gov_events:
        name = (ev.agent_name or "").lower()
        if name:
            event_by_agent[name] = ev

    agent_nodes: list[AgentWorkflowNode] = []
    agent_edges: list[AgentWorkflowEdge] = []

    for i, stage in enumerate(PIPELINE_STAGES):
        default_meta = {"title": stage.replace("_", " ").title(), "desc": "Analysis pipeline agent"}
        meta = AGENT_INFO_BY_NAME.get(stage, default_meta)
        ev = event_by_agent.get(stage)
        agent_nodes.append(
            AgentWorkflowNode(
                id=stage,
                name=stage,
                title=meta["title"],
                description=meta["desc"],
                status="Completed" if contract_status != "uploaded" else "Pending",
                model=ev.model_name if ev else "gemini-3.8-flash",
                model_version=ev.model_version if ev else "latest",
                timestamp=ev.timestamp.isoformat() if ev and ev.timestamp else None,
                input_hash=ev.input_hash if ev else None,
                output_hash=ev.output_hash if ev else None,
            )
        )
        if i > 0:
            agent_edges.append(
                AgentWorkflowEdge(
                    id=f"wf_{PIPELINE_STAGES[i-1]}_{stage}",
                    source=PIPELINE_STAGES[i-1],
                    target=stage,
                    label="Pipelined output",
                )
            )

    return AgentWorkflowData(nodes=agent_nodes, edges=agent_edges)
