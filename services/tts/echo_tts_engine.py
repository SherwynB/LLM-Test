"""Echo-TTS voice output."""

from __future__ import annotations

import io
from functools import partial
import os
from pathlib import Path
import wave

import numpy as np
import torch

from services.config import (
    CN_VOICE_REFERENCE,
    ECHO_HF_CACHE,
    EN_VOICE_REFERENCE,
    OFFLINE_MODE,
    PROJECT_ROOT,
    RU_VOICE_REFERENCE,
)
from services.tts.tts_engine import TTSEngine


class EchoTTSEngine(TTSEngine):
    def __init__(
        self,
        cn_voice_path: str | Path | None = None,
        en_voice_path: str | Path | None = None,
        ru_voice_path: str | Path | None = None,
    ) -> None:
        ECHO_HF_CACHE.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("HF_HOME", str(ECHO_HF_CACHE))
        if OFFLINE_MODE:
            os.environ["HF_HUB_OFFLINE"] = "1"
        try:
            from models.echo_tts.inference import (
                load_audio,
                load_fish_ae_from_hf,
                load_model_from_hf,
                load_pca_state_from_hf,
                sample_euler_cfg_independent_guidances,
                sample_pipeline,
            )
        except ImportError as error:
            raise RuntimeError(
                "Echo-TTS is not present or its dependencies are missing. "
                "Install the requirements before using --tts echo."
            ) from error

        self._sample_pipeline = sample_pipeline
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[EchoTTS] Loading model on {self.device}...")
        self.model = load_model_from_hf(
            device=self.device,
            delete_blockwise_modules=True,
        )
        self.fish_ae = load_fish_ae_from_hf(device=self.device)
        self.pca_state = load_pca_state_from_hf(device=self.device)

        self.cn_speaker_audio = self._load_speaker(load_audio, cn_voice_path or CN_VOICE_REFERENCE)
        self.en_speaker_audio = self._load_speaker(load_audio, en_voice_path or EN_VOICE_REFERENCE)
        self.ru_speaker_audio = self._load_speaker(load_audio, ru_voice_path or RU_VOICE_REFERENCE)
        self.sample_fn = partial(
            sample_euler_cfg_independent_guidances,
            num_steps=40,
            cfg_scale_text=3.0,
            cfg_scale_speaker=8.0,
            cfg_min_t=0.5,
            cfg_max_t=1.0,
            truncation_factor=0.8,
            rescale_k=None,
            rescale_sigma=None,
            speaker_kv_scale=None,
            speaker_kv_min_t=None,
            speaker_kv_max_layers=None,
            sequence_length=640,
        )
        print("[EchoTTS] Ready")

    def _load_speaker(self, load_audio, path: str | Path):
        resolved = Path(path)
        if not resolved.is_absolute():
            resolved = PROJECT_ROOT / resolved
        if not resolved.exists():
            raise FileNotFoundError(f"Echo-TTS reference voice was not found: {resolved}")
        return load_audio(str(resolved)).to(self.device)

    def _get_speaker_audio(self, language: str):
        language = language.lower()
        if language.startswith(("zh", "cn")):
            return self.cn_speaker_audio
        if language.startswith("ru"):
            return self.ru_speaker_audio
        return self.en_speaker_audio

    def generate(self, text: str, language: str = "en") -> bytes:
        with torch.inference_mode():
            audio_out, _ = self._sample_pipeline(
                model=self.model,
                fish_ae=self.fish_ae,
                pca_state=self.pca_state,
                sample_fn=self.sample_fn,
                text_prompt=text,
                speaker_audio=self._get_speaker_audio(language),
                rng_seed=0,
            )

        samples = audio_out[0].detach().cpu().squeeze().numpy()
        pcm16 = (np.clip(samples, -1.0, 1.0) * 32767).astype(np.int16)
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(44100)
            wav_file.writeframes(pcm16.tobytes())
        return buffer.getvalue()
