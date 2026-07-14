"""Local faster-whisper integration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import numpy as np
from faster_whisper import WhisperModel

from services.config import (
    WHISPER_BEAM_SIZE,
    WHISPER_COMPUTE_TYPE,
    WHISPER_DEVICE,
    WHISPER_MODEL,
)


@dataclass(frozen=True)
class Transcription:
    text: str
    language: str | None
    language_probability: float | None


class WhisperService:
    """Turn a mono 16 kHz numpy array into text."""

    def __init__(
        self,
        model_name: str = WHISPER_MODEL,
        device: str = WHISPER_DEVICE,
        compute_type: str = WHISPER_COMPUTE_TYPE,
        model_factory: Callable[..., Any] = WhisperModel,
    ) -> None:
        self.model_name = model_name
        self.device, self.compute_type = self._resolve_runtime(device, compute_type)
        self._model_factory = model_factory
        self._model: Any | None = None

    @staticmethod
    def _resolve_runtime(device: str, compute_type: str) -> tuple[str, str]:
        if device == "auto":
            try:
                import ctranslate2

                device = "cuda" if ctranslate2.get_cuda_device_count() else "cpu"
            except Exception:
                device = "cpu"
        if compute_type == "auto":
            compute_type = "float16" if device == "cuda" else "int8"
        return device, compute_type

    @property
    def model(self) -> Any:
        if self._model is None:
            try:
                self._model = self._model_factory(
                    self.model_name,
                    device=self.device,
                    compute_type=self.compute_type,
                )
            except Exception as error:
                raise RuntimeError(
                    "Could not load the local Whisper model. Set WHISPER_MODEL to "
                    "a downloaded CTranslate2 model directory (for example "
                    "models/faster-whisper/small), or use a model name once during "
                    "initial setup to download it."
                ) from error
        return self._model

    def transcribe_result(self, audio: np.ndarray, language: str | None = None) -> Transcription:
        audio = np.asarray(audio, dtype=np.float32).reshape(-1)
        if audio.size == 0:
            return Transcription("", None, None)

        segments, info = self.model.transcribe(
            audio,
            language=language,
            beam_size=WHISPER_BEAM_SIZE,
            vad_filter=True,
            condition_on_previous_text=False,
        )
        text = "".join(segment.text for segment in segments).strip()
        return Transcription(
            text=text,
            language=getattr(info, "language", None),
            language_probability=getattr(info, "language_probability", None),
        )

    def transcribe(self, audio: np.ndarray, language: str | None = None) -> str:
        return self.transcribe_result(audio, language).text
