"""Local Ollama client used by Aurora."""

from __future__ import annotations

from collections.abc import Iterator

import ollama

from services.config import MODEL_NAME, OLLAMA_HOST, REPEAT_PENALTY, TEMPERATURE, TOP_K, TOP_P
from services.llm.sentence_buffer import SentenceBuffer


class LLMService:
    """Send one local chat request and yield complete response sentences."""

    def __init__(self) -> None:
        self.client = ollama.Client(host=OLLAMA_HOST)

    def stream(self, system_prompt: str, user_prompt: str) -> Iterator[str]:
        buffer = SentenceBuffer()
        stream = self.client.chat(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=True,
            options={
                "temperature": TEMPERATURE,
                "top_p": TOP_P,
                "top_k": TOP_K,
                "repeat_penalty": REPEAT_PENALTY,
            },
        )

        for chunk in stream:
            if "message" not in chunk:
                continue
            piece = chunk["message"].get("content", "")
            if not piece:
                continue
            yield from buffer.add(piece)

        yield from buffer.flush()

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Return a complete response for callers that do not need streaming."""
        return " ".join(self.stream(system_prompt, user_prompt)).strip()
