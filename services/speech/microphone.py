"""Microphone input and simple speech/silence splitting."""

from __future__ import annotations

from collections import deque
import queue
from typing import Iterator

import numpy as np
import sounddevice as sd

from services.config import (
    MIC_DEVICE,
    SAMPLE_RATE,
    VAD_MAX_SECONDS,
    VAD_SILENCE_SECONDS,
    VAD_THRESHOLD,
)


class Microphone:
    """Capture one spoken phrase from the configured input device."""

    def __init__(
        self,
        device: int | str | None = MIC_DEVICE,
        sample_rate: int = SAMPLE_RATE,
        channels: int = 1,
        block_duration: float = 0.1,
        speech_threshold: float = VAD_THRESHOLD,
        silence_duration: float = VAD_SILENCE_SECONDS,
        max_duration: float = VAD_MAX_SECONDS,
        pre_roll_duration: float = 0.3,
    ) -> None:
        self.device = int(device) if isinstance(device, str) and device.isdigit() else device
        self.sample_rate = sample_rate
        self.channels = channels
        self.blocksize = max(1, int(sample_rate * block_duration))
        self.speech_threshold = speech_threshold
        self.silence_duration = silence_duration
        self.max_duration = max_duration
        self.pre_roll_blocks = max(0, int(pre_roll_duration / block_duration))
        self._audio_queue: queue.Queue[np.ndarray] = queue.Queue(maxsize=200)

    @staticmethod
    def list_devices() -> str:
        return str(sd.query_devices())

    def _callback(self, indata: np.ndarray, frames: int, time, status) -> None:
        if status:
            print(f"[Microphone] {status}")
        try:
            self._audio_queue.put_nowait(indata.copy())
        except queue.Full:
            pass

    def _clear_queue(self) -> None:
        while True:
            try:
                self._audio_queue.get_nowait()
            except queue.Empty:
                return

    def listen(self, start_timeout: float | None = None) -> np.ndarray | None:
        """Wait for speech, then return audio after the speaker pauses."""
        self._clear_queue()
        pre_roll: deque[np.ndarray] = deque(maxlen=self.pre_roll_blocks)
        utterance: list[np.ndarray] = []
        started = False
        silent_blocks = 0
        max_blocks = max(1, int(self.max_duration * self.sample_rate / self.blocksize))
        required_silent_blocks = max(1, int(self.silence_duration * self.sample_rate / self.blocksize))
        waited_blocks = 0
        max_wait_blocks = (
            None
            if start_timeout is None
            else max(1, int(start_timeout * self.sample_rate / self.blocksize))
        )

        with sd.InputStream(
            device=self.device,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="float32",
            blocksize=self.blocksize,
            callback=self._callback,
        ):
            while True:
                block = self._audio_queue.get()
                energy = float(np.sqrt(np.mean(np.square(block), dtype=np.float64)))
                is_speech = energy >= self.speech_threshold

                if not started:
                    pre_roll.append(block)
                    waited_blocks += 1
                    if is_speech:
                        started = True
                        utterance.extend(pre_roll)
                    elif max_wait_blocks is not None and waited_blocks >= max_wait_blocks:
                        return None
                    continue

                utterance.append(block)
                silent_blocks = 0 if is_speech else silent_blocks + 1
                if silent_blocks >= required_silent_blocks or len(utterance) >= max_blocks:
                    break

        return np.concatenate(utterance, axis=0).reshape(-1).astype(np.float32, copy=False)

    def utterances(self) -> Iterator[np.ndarray]:
        while True:
            audio = self.listen()
            if audio is not None:
                yield audio
