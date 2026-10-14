"""Risk severity and score band mapping shared across risk agent and mock."""

from __future__ import annotations

# each entry is ceiling, level, representative_score
_LEVEL_BANDS: tuple[tuple[int, str, int], ...] = (
    (30, "LOW", 20),
    (60, "MEDIUM", 45),
    (80, "HIGH", 72),
    (100, "CRITICAL", 90),
)


def classify_risk_level(score: int) -> str:
    for ceiling, level, _ in _LEVEL_BANDS:
        if score <= ceiling:
            return level
    return "CRITICAL"


def representative_score(severity: str) -> int:
    for _, level, score in _LEVEL_BANDS:
        if level == severity:
            return score
    return _LEVEL_BANDS[-1][2]
