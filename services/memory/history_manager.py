"""Short-term conversation context for one Aurora process."""

from collections import deque

from services.config import MAX_HISTORY_MESSAGES


class HistoryManager:
    """Keep the configured number of recent user and assistant turns."""

    def __init__(self, max_messages: int | None = None) -> None:
        limit = MAX_HISTORY_MESSAGES if max_messages is None else max_messages
        if limit < 1:
            raise ValueError("max_messages must be at least 1.")
        self._history: deque[dict[str, str]] = deque(maxlen=limit)

    def add(self, role: str, content: str) -> None:
        self._history.append({"role": role, "content": content})

    def get(self) -> list[dict[str, str]]:
        return list(self._history)

    def clear(self) -> None:
        self._history.clear()
