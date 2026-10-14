"""Deterministic mock chat client for offline and automated testing."""
from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import UTC, datetime

from agent_framework import BaseChatClient, ChatResponse, ChatResponseUpdate, Message

from app.llm.mock_handlers import DISPATCH


class MockChatClient(BaseChatClient):
    """Zero-cost, offline stand-in for a real LLM chat client."""

    OTEL_PROVIDER_NAME = "mock"

    async def _inner_get_response(
        self, *, messages: Sequence[Message], stream: bool, options, **kwargs
    ):
        # Agent marker-bearing system instructions arrive via options["instructions"].
        instructions = (options or {}).get("instructions", "") if hasattr(options, "get") else ""
        prompt_text = "\n".join(m.text for m in messages if m.text)

        payload: dict = {"note": "no matching mock agent handler found"}
        for marker, handler in DISPATCH:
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
