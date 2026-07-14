"""Turn streamed LLM fragments into complete sentences."""

from __future__ import annotations

import re


class SentenceBuffer:
    def __init__(self) -> None:
        self._buffer = ""

    def add(self, text: str) -> list[str]:
        self._buffer += text
        completed: list[str] = []

        while match := re.search(r"[.!?]+[\s\n]", self._buffer):
            completed.append(self._buffer[: match.end()].strip())
            self._buffer = self._buffer[match.end() :]

        return completed

    def flush(self) -> list[str]:
        remaining = self._buffer.strip()
        self._buffer = ""
        return [remaining] if remaining else []
