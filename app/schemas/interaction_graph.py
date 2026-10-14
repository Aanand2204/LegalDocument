from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict


class GraphNode(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: str  # "party", "clause", "risk", "deadline", "agent"
    label: str
    sublabel: str | None = None
    category: str | None = None
    role: str | None = None  # for party: "represented" | "counterparty"
    relevance: str | None = None  # for clause: "high" | "neutral" | "low"
    risk_level: str | None = None  # for risk: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW"
    risk_score: int | None = None
    confidence: float | None = None
    status: str | None = None
    page_number: int | None = None
    details: dict[str, Any] = {}


class GraphEdge(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    source: str
    target: str
    type: str  # "obligation", "benefit", "mutual", "risk", "deadline", "cross_clause", "agent_flow"
    label: str | None = None
    severity: str | None = None
    direction: str = "directed"  # "directed" | "bidirectional"
    details: dict[str, Any] = {}


class GraphStats(BaseModel):
    total_nodes: int
    total_edges: int
    party_count: int
    clause_count: int
    risk_count: int
    deadline_count: int
    high_or_critical_risk_count: int
    cross_clause_interactions: int
    client_obligations: int
    client_protections: int
    counterparty_obligations: int
    represented_party: str | None = None
    contract_status: str


class AgentWorkflowNode(BaseModel):
    id: str
    name: str
    title: str
    description: str
    status: str
    model: str | None = None
    model_version: str | None = None
    timestamp: str | None = None
    input_hash: str | None = None
    output_hash: str | None = None


class AgentWorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    label: str | None = None


class AgentWorkflowData(BaseModel):
    nodes: list[AgentWorkflowNode]
    edges: list[AgentWorkflowEdge]


class InteractionGraphResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    contract_id: int
    contract_number: str
    filename: str
    contract_type: str | None
    represented_party: str | None
    parties: list[str]
    stats: GraphStats
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    agent_workflow: AgentWorkflowData
