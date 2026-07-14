"""Language guard for Aurora's English, Russian, and Chinese modes."""

from __future__ import annotations

import re

from langdetect import DetectorFactory, LangDetectException, detect

from services.config import SUPPORTED_LANGUAGE_LABELS


DetectorFactory.seed = 0


class LanguageDetector:
    """Identify supported input and reject other languages before a reply."""

    supported = frozenset(SUPPORTED_LANGUAGE_LABELS)
    short_english_phrases = frozenset(
        {
            "hello",
            "hi",
            "hey",
            "yes",
            "no",
            "okay",
            "ok",
            "thanks",
            "thank you",
            "goodbye",
            "bye",
            "aurora",
        }
    )

    @staticmethod
    def _normalise(language: str | None) -> str | None:
        if not language:
            return None
        language = language.lower().replace("_", "-")
        if language in {"zh", "zh-cn", "zh-tw", "cn"}:
            return "zh"
        return language.split("-", maxsplit=1)[0]

    @staticmethod
    def label(language: str) -> str:
        return SUPPORTED_LANGUAGE_LABELS[language]

    def detect(self, text: str, whisper_language: str | None = None) -> str | None:
        """Return en, ru, or zh. Return None when the input is unsupported."""
        text = text.strip()
        if not text:
            return None

        if re.search(r"[\u3040-\u30ff\uac00-\ud7af]", text):
            return None
        if re.search(r"[\u4e00-\u9fff]", text):
            return "zh"
        if re.search(r"[\u0400-\u04ff]", text):
            return "ru"

        detected = self._normalise(whisper_language)
        if detected in self.supported:
            return detected

        try:
            detected = self._normalise(detect(text))
        except LangDetectException:
            detected = None

        if detected in self.supported:
            return detected

        words = " ".join(re.findall(r"[A-Za-z]+", text.lower()))
        if words in self.short_english_phrases:
            # Whisper and language detectors can misidentify a one-word greeting.
            return "en"
        return None
