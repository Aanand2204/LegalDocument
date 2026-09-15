"""Deterministic mock chat client — implements BaseChatClient with regex/
keyword heuristics instead of a real model, dispatched by a marker phrase
in each agent's instructions. See app/llm/mock/ for the per-agent logic."""
from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import UTC, datetime

from agent_framework import BaseChatClient, ChatResponse, ChatResponseUpdate, Message

from app.llm.mock.clause import mock_clause
from app.llm.mock.compliance import mock_compliance
from app.llm.mock.deadline import mock_deadline
from app.llm.mock.intake import mock_intake
from app.llm.mock.risk import mock_risk

_DISPATCH: tuple[tuple[str, callable], ...] = (
    ("Intake Agent", mock_intake),
    ("Clause Extraction Agent", mock_clause),
    ("Risk Analysis Agent", mock_risk),
    ("Deadline Agent", mock_deadline),
    ("Compliance Agent", mock_compliance),
)


class MockChatClient(BaseChatClient):
    OTEL_PROVIDER_NAME = "mock"

    async def _inner_get_response(
        self, *, messages: Sequence[Message], stream: bool, options, **kwargs
    ):
        # Marker-bearing instructions arrive via options["instructions"],
        # not messages (agent_framework.Agent).
        instructions = (options or {}).get("instructions", "") if hasattr(options, "get") else ""
        prompt_text = "\n".join(m.text for m in messages if m.text)

        payload: dict = {"note": "no matching mock agent handler found"}
        for marker, handler in _DISPATCH:
            if marker in instructions:
                payload = handler(prompt_text)
                break

        reply_text = json.dumps(payload)

        if stream:

            async def _stream():
                yield ChatResponseUpdate(role="assistant", contents=[{"type": "text", "text": reply_text}])

            return _stream()

        return ChatResponse(
            messages=[Message(role="assistant", contents=[reply_text])],
            response_id=f"mock-{datetime.now(UTC).timestamp():.0f}",
            model="mock-heuristic-v1",
        )
