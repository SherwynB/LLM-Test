"""Project settings loaded from .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

def _project_path(value: str | Path) -> Path:
    """Treat relative paths in .env as project-relative."""
    path = Path(value).expanduser()
    return path if path.is_absolute() else PROJECT_ROOT / path


def _positive_int_setting(name: str, default: int) -> int:
    """Read a positive integer setting and fail early on invalid input."""
    value = int(os.getenv(name, str(default)))
    if value < 1:
        raise ValueError(f"{name} must be at least 1.")
    return value


DATA_DIR = _project_path(os.getenv("AURORA_DATA_DIR", "data"))
CHROMA_PATH = _project_path(os.getenv("CHROMA_PATH", "data/chroma"))
PROFILE_PATH = DATA_DIR / "profiles" / "profile.json"

MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen3:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "auto")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "auto")
WHISPER_BEAM_SIZE = int(os.getenv("WHISPER_BEAM_SIZE", "5"))
ECHO_HF_CACHE = _project_path(os.getenv("ECHO_HF_CACHE", "models/echo-tts-cache"))
OFFLINE_MODE = os.getenv("AURORA_OFFLINE", "0").strip().lower() in {"1", "true", "yes"}
CN_VOICE_REFERENCE = _project_path(os.getenv("AURORA_CN_VOICE_REFERENCE", "reference/CN.wav"))
EN_VOICE_REFERENCE = _project_path(os.getenv("AURORA_EN_VOICE_REFERENCE", "reference/EN.wav"))
RU_VOICE_REFERENCE = _project_path(os.getenv("AURORA_RU_VOICE_REFERENCE", "reference/RU.wav"))
SUPPORTED_LANGUAGE_LABELS = {"en": "EN", "ru": "RU", "zh": "CN"}

VMC_ENABLED = os.getenv("VMC_ENABLED", "0").strip().lower() in {"1", "true", "yes"}
VMC_HOST = os.getenv("VMC_HOST", "127.0.0.1")
VMC_PORT = int(os.getenv("VMC_PORT", "39539"))
VMC_TALK_BLENDSHAPE = os.getenv("VMC_TALK_BLENDSHAPE", "A")
VMC_SPEAKING_EXPRESSION = os.getenv("VMC_SPEAKING_EXPRESSION", "Joy")
VMC_EXPRESSION_STRENGTH = float(os.getenv("VMC_EXPRESSION_STRENGTH", "0.2"))
VMC_TALK_MOTION = os.getenv("VMC_TALK_MOTION", "1").strip().lower() in {"1", "true", "yes"}
VMC_TALK_MOTION_STRENGTH = float(os.getenv("VMC_TALK_MOTION_STRENGTH", "0.025"))

MIC_DEVICE = os.getenv("AURORA_MIC_DEVICE") or None
SAMPLE_RATE = int(os.getenv("AURORA_SAMPLE_RATE", "16000"))
VAD_THRESHOLD = float(os.getenv("AURORA_VAD_THRESHOLD", "0.015"))
VAD_SILENCE_SECONDS = float(os.getenv("AURORA_VAD_SILENCE_SECONDS", "0.8"))
VAD_MAX_SECONDS = float(os.getenv("AURORA_VAD_MAX_SECONDS", "20"))

MAX_MEMORY_RESULTS = _positive_int_setting("MAX_MEMORY_RESULTS", 5)
MAX_HISTORY_MESSAGES = _positive_int_setting("MAX_HISTORY_MESSAGES", 10)

TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))
TOP_P = float(os.getenv("TOP_P", "0.9"))
TOP_K = int(os.getenv("TOP_K", "40"))
REPEAT_PENALTY = float(os.getenv("REPEAT_PENALTY", "1.1"))
