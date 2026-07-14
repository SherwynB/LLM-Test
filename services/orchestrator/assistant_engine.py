"""Coordinate memory, prompting, and a single Aurora response."""

from __future__ import annotations

from dataclasses import dataclass
import re

from services.llm.llm_service import LLMService
from services.llm.prompt_builder import PromptBuilder
from services.memory.fact_extractor import FactExtractor
from services.memory.history_manager import HistoryManager
from services.memory.profile_manager import ProfileManager


@dataclass(frozen=True)
class AssistantReply:
    """User-facing text plus the visual-expression label for an avatar."""

    text: str
    emotion: str


class AssistantEngine:
    """Build one professional assistant response from local context."""

    avatar_emotions = frozenset({"neutral", "joy", "fun", "sorrow", "angry"})
    _emotion_tag = re.compile(
        r"^\s*\[\[emotion:\s*([a-z]+)\s*\]\]\s*",
        re.IGNORECASE,
    )

    def __init__(self, memory) -> None:
        self.memory = memory
        self.llm = LLMService()
        self.prompt_builder = PromptBuilder()
        self.profile = ProfileManager()
        self.history = HistoryManager()
        self.extractor = FactExtractor()

    def _prepare_context(self, text: str) -> tuple[str, str]:
        self.history.add("user", text)
        profile = self.extractor.extract(text, self.profile.load())
        self.profile.save(profile)
        return self.prompt_builder.build(
            profile=profile,
            memories=self.memory.search(text),
            history=self.history.get(),
            user_message=text,
        )

    @classmethod
    def _parse_reply(cls, raw_response: str) -> AssistantReply:
        """Remove the private visual tag before text reaches memory or TTS."""
        match = cls._emotion_tag.match(raw_response)
        if match is None:
            return AssistantReply(text=raw_response.strip(), emotion="neutral")

        emotion = match.group(1).lower()
        return AssistantReply(
            text=raw_response[match.end():].strip(),
            emotion=emotion if emotion in cls.avatar_emotions else "neutral",
        )

    def process_with_emotion(self, text: str) -> AssistantReply:
        """Generate one response and preserve its optional avatar expression."""
        system_prompt, user_prompt = self._prepare_context(text)
        reply = self._parse_reply(" ".join(self.llm.stream(system_prompt, user_prompt)))
        if reply.text:
            self.history.add("assistant", reply.text)
            self.memory.store(text=text, assistant=reply.text)
        return reply

    def process(self, text: str) -> str:
        """Return only user-facing text for text-only callers."""
        return self.process_with_emotion(text).text

    def stream(self, text: str):
        """Compatibility wrapper for callers that expect an iterable reply."""
        reply = self.process_with_emotion(text)
        if reply.text:
            yield reply.text
