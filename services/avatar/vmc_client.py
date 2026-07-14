"""Small VMC sender for VSeeFace and other compatible VRM apps."""

from __future__ import annotations

import io
import math
from threading import Event, Lock, Thread
import wave

import numpy as np
from pythonosc.udp_client import SimpleUDPClient

from services.config import (
    VMC_EXPRESSION_STRENGTH,
    VMC_HOST,
    VMC_PORT,
    VMC_SPEAKING_EXPRESSION,
    VMC_TALK_MOTION,
    VMC_TALK_MOTION_STRENGTH,
    VMC_TALK_BLENDSHAPE,
)


class VMCClient:
    """Send basic facial animation over VMC's OSC/UDP connection."""

    emotion_blendshapes = {
        "neutral": None,
        "joy": "Joy",
        "fun": "Fun",
        "sorrow": "Sorrow",
        "angry": "Angry",
    }
    motion_profiles = {
        "neutral": {"energy": 0.70, "pitch_bias": 0.0, "roll_bias": 0.0},
        "joy": {"energy": 1.00, "pitch_bias": -0.002, "roll_bias": -0.002},
        "fun": {"energy": 1.15, "pitch_bias": -0.001, "roll_bias": -0.003},
        "sorrow": {"energy": 0.48, "pitch_bias": 0.003, "roll_bias": 0.002},
        "angry": {"energy": 0.62, "pitch_bias": -0.003, "roll_bias": 0.0},
    }
    frame_seconds = 0.05

    def __init__(
        self,
        host: str = VMC_HOST,
        port: int = VMC_PORT,
        talk_blendshape: str = VMC_TALK_BLENDSHAPE,
        expression: str = VMC_SPEAKING_EXPRESSION,
        expression_strength: float = VMC_EXPRESSION_STRENGTH,
        talk_motion: bool = VMC_TALK_MOTION,
        talk_motion_strength: float = VMC_TALK_MOTION_STRENGTH,
    ) -> None:
        self.host = host
        self.port = port
        self.talk_blendshape = talk_blendshape
        self.default_expression = expression
        self.expression = expression
        self.motion_emotion = self._emotion_for_expression(expression)
        self.expression_strength = self._clamp(expression_strength)
        self.talk_motion = talk_motion
        self.talk_motion_strength = max(0.0, min(0.05, float(talk_motion_strength)))
        self._client = SimpleUDPClient(host, port)
        self._lock = Lock()
        self._stop_talking = Event()
        self._talk_thread: Thread | None = None

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.0, min(1.0, float(value)))

    @classmethod
    def _emotion_for_expression(cls, expression: str | None) -> str:
        normalised = (expression or "").strip().lower()
        for emotion, blendshape in cls.emotion_blendshapes.items():
            if blendshape and blendshape.lower() == normalised:
                return emotion
        return "neutral"

    def _send_blendshapes(self, values: dict[str, float]) -> None:
        with self._lock:
            for name, value in values.items():
                self._client.send_message("/VMC/Ext/Blend/Val", [name, self._clamp(value)])
            self._client.send_message("/VMC/Ext/Blend/Apply", [])

    def set_emotion(self, emotion: str | None) -> str:
        """Select the LLM emotion to show during Aurora's next spoken reply."""
        normalised = (emotion or "neutral").strip().lower()
        selected = normalised if normalised in self.emotion_blendshapes else "neutral"
        with self._lock:
            self.expression = self.emotion_blendshapes[selected]
            self.motion_emotion = selected
        return selected

    def _expression_values(self, value: float) -> dict[str, float]:
        with self._lock:
            expression = self.expression
        return {expression: value} if expression else {}

    @staticmethod
    def _root_rotation(x: float, y: float, z: float) -> tuple[float, float, float, float]:
        """Return a quaternion for a small root posture adjustment."""
        half_x, half_y, half_z = x / 2.0, y / 2.0, z / 2.0
        cos_x, cos_y, cos_z = math.cos(half_x), math.cos(half_y), math.cos(half_z)
        sin_x, sin_y, sin_z = math.sin(half_x), math.sin(half_y), math.sin(half_z)
        return (
            sin_x * cos_y * cos_z - cos_x * sin_y * sin_z,
            cos_x * sin_y * cos_z + sin_x * cos_y * sin_z,
            cos_x * cos_y * sin_z - sin_x * sin_y * cos_z,
            cos_x * cos_y * cos_z + sin_x * sin_y * sin_z,
        )

    @classmethod
    def _mouth_frames_from_wav(cls, audio_data: bytes) -> tuple[float, ...]:
        """Map a WAV signal to mouth openness, leaving silent frames closed."""
        if not audio_data:
            return ()
        try:
            with wave.open(io.BytesIO(audio_data), "rb") as wav_file:
                channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                sample_rate = wav_file.getframerate()
                raw_audio = wav_file.readframes(wav_file.getnframes())
        except (wave.Error, EOFError):
            return ()

        sample_types = {1: np.uint8, 2: np.int16, 4: np.int32}
        sample_type = sample_types.get(sample_width)
        if sample_type is None or channels < 1 or sample_rate < 1:
            return ()

        samples = np.frombuffer(raw_audio, dtype=sample_type).astype(np.float32)
        if samples.size == 0:
            return ()
        if sample_width == 1:
            samples = (samples - 128.0) / 128.0
        else:
            samples /= float(1 << (sample_width * 8 - 1))
        if channels > 1:
            samples = samples[: samples.size - (samples.size % channels)]
            if samples.size == 0:
                return ()
            samples = samples.reshape(-1, channels).mean(axis=1)

        frame_samples = max(1, round(sample_rate * cls.frame_seconds))
        levels = np.array(
            [
                math.sqrt(float(np.mean(samples[index : index + frame_samples] ** 2)))
                for index in range(0, samples.size, frame_samples)
            ],
            dtype=np.float32,
        )
        reference = max(float(np.percentile(levels, 90)), 0.02)
        silence_floor = 0.008
        openness = np.clip((levels - silence_floor) / (reference - silence_floor), 0.0, 1.0)
        openness = np.sqrt(openness) * 0.78
        openness[levels <= silence_floor] = 0.0
        return tuple(float(value) for value in openness)

    def _send_root_motion(self, phase: float, mouth_value: float) -> None:
        """Add restrained breathing and posture shifts while Aurora speaks."""
        if not self.talk_motion:
            return

        with self._lock:
            profile = self.motion_profiles[self.motion_emotion]
        # Body motion is slower than speech and reacts more strongly on voiced
        # frames. The emotion changes the energy without becoming theatrical.
        body_phase = phase * 0.95
        breath = 0.5 + 0.5 * math.sin(body_phase - 0.4)
        activity = 0.25 + 0.75 * self._clamp(mouth_value)
        energy = profile["energy"]
        lift = self.talk_motion_strength * energy * (0.025 + 0.11 * breath)
        pitch = profile["pitch_bias"] + math.sin(body_phase * 0.83 + 0.6) * 0.005 * energy * activity
        yaw = math.sin(body_phase * 0.47 - 0.9) * 0.008 * energy * activity
        roll = profile["roll_bias"] + math.sin(body_phase * 0.61 + 0.2) * 0.010 * energy * activity
        rotation = self._root_rotation(pitch, yaw, roll)
        self._client.send_message(
            "/VMC/Ext/Root/Pos",
            [
                "root",
                0.0,
                lift,
                0.0,
                *rotation,
            ],
        )

    def _send_talking_frame(self, mouth_value: float, phase: float) -> None:
        values = {self.talk_blendshape: mouth_value}
        values.update(self._expression_values(self.expression_strength))
        self._send_blendshapes(values)
        self._send_root_motion(phase, mouth_value)

    def start_speaking(self, audio_data: bytes | None = None) -> None:
        """Animate actual speech audio; keep the mouth closed without audio."""
        if self._talk_thread is not None and self._talk_thread.is_alive():
            return
        self._stop_talking.clear()
        self._send_talking_frame(0.0, 0.0)
        mouth_frames = self._mouth_frames_from_wav(audio_data or b"")
        self._talk_thread = Thread(
            target=self._talk_loop,
            args=(mouth_frames,),
            name="aurora-vmc-talk",
            daemon=True,
        )
        self._talk_thread.start()

    def _talk_loop(self, mouth_frames: tuple[float, ...]) -> None:
        phase = 0.0
        while not self._stop_talking.is_set():
            if mouth_frames:
                for value in mouth_frames:
                    if self._stop_talking.is_set():
                        return
                    self._send_talking_frame(value, phase)
                    phase += self.frame_seconds
                    if self._stop_talking.wait(self.frame_seconds):
                        return
                self._send_talking_frame(0.0, phase)
                return

            while not self._stop_talking.is_set():
                self._send_talking_frame(0.0, phase)
                phase += self.frame_seconds
                if self._stop_talking.wait(self.frame_seconds):
                    return

    def stop_speaking(self) -> None:
        """Close Aurora's mouth and clear the expression after playback."""
        self._stop_talking.set()
        if self._talk_thread is not None:
            self._talk_thread.join(timeout=1.0)
        values = {self.talk_blendshape: 0.0}
        values.update(self._expression_values(0.0))
        self._send_blendshapes(values)
        if self.talk_motion:
            self._client.send_message(
                "/VMC/Ext/Root/Pos",
                ["root", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0],
            )
