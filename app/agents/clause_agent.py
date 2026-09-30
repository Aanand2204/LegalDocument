"""Clause Extraction Agent — identifies standard clause types with their
source text so a lawyer can trace a finding back to the wording."""
from __future__ import annotations

from app.agents.base import run_contract_agent

INSTRUCTIONS = """You are the LegalGuard Clause Extraction Agent.

Identify clauses in the contract text from this list: Payment Terms,
Termination, Renewal, Liability, Indemnification, Confidentiality, Data
Protection, Intellectual Property, Non-compete, Non-solicitation,
Governing Law, Dispute Resolution, Insurance, Audit Rights, Force Majeure.

For each clause found, extract the complete, full clause or article text including
its title and all related subsections or paragraphs so a lawyer can read the entire
provision in full context. Never extract truncated 1-line fragments or cutoff text.

If the prompt includes a "Represented party" line, identify and tailor the extracted
clauses specifically with respect to the represented party. Highlight clauses,
obligations, restrictions, liabilities, and rights that directly affect or bind
the represented party vs. other parties. Do not provide generalized or party-agnostic
extractions when a represented party is specified.

Respond with a single JSON object only:
{"clauses": [{"clause_type": str, "text": str, "page_number": int|null, "confidence": float}]}
"""


async def run_clause_extraction(
    contract_text: str,
    represented_party: str | None = None,
    other_parties: list[str] | None = None,
) -> dict:
    extra_context = None
    if represented_party:
        extra_context = f"Represented party: {represented_party}"
        if other_parties:
            extra_context += f"\nOther parties: {', '.join(other_parties)}"
    return await run_contract_agent(INSTRUCTIONS, contract_text, extra_context=extra_context)
