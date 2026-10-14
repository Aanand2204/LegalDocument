"""Compliance checking handler for mock LLM client."""
from __future__ import annotations

import re


def mock_compliance(text: str) -> dict:
    found_text = re.search(r"CLAUSES_FOUND:\s*(.*)", text).group(1)
    found = {c.strip().lower() for c in found_text.split(",") if c.strip()}
    required_text = re.search(r"REQUIRED_CLAUSES:\s*(.*)", text).group(1)
    required = [r.strip() for r in required_text.split(",") if r.strip()]

    results = [{"requirement": req, "satisfied": req.lower() in found} for req in required]
    violations = [r["requirement"] for r in results if not r["satisfied"]]
    score = 100.0 * (len(results) - len(violations)) / len(results) if results else 100.0
    return {"results": results, "violations": violations, "score": round(score, 1)}
