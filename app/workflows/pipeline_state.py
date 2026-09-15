"""State carried between every stage of one contract's review run."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PipelineState:
    # agent_framework deep-copies messages between executors, so this
    # carries only plain, copyable data — no Session/ORM objects.
    contract_id: int
    text: str
    current_document_hash: str
    represented_party: str | None = None
    clause_refs: list[dict] = field(default_factory=list)  # [{"id": int, "clause_type": str}, ...]
    risk_scores: list[int] = field(default_factory=list)
    confidences: list[float] = field(default_factory=list)
    risks_raw: list[dict] = field(default_factory=list)
    compliance_score: float = 100.0
    compliance_violations: list[str] = field(default_factory=list)
