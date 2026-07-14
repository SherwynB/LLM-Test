"""Connect the microphone, STT, assistant engine, and voice output."""

from __future__ import annotations

from services.speech.audio_player import AudioPlayer
from services.speech.language_detector import LanguageDetector
from services.speech.microphone import Microphone
from services.speech.whisper_service import WhisperService


class SpeechManager:
    def __init__(
        self,
        assistant,
        tts=None,
        microphone: Microphone | None = None,
        whisper: WhisperService | None = None,
        detector: LanguageDetector | None = None,
        player: AudioPlayer | None = None,
        avatar=None,
    ) -> None:
        self.assistant = assistant
        self.microphone = microphone or Microphone()
        self.whisper = whisper or WhisperService()
        self.language = detector or LanguageDetector()
        self.player = player or AudioPlayer()
        self.tts = tts
        self.avatar = avatar

    def process_audio(self):
        """Handle one phrase from the microphone."""
        audio = self.microphone.listen()
        if audio is None:
            return None

        result = self.whisper.transcribe_result(audio)
        text = result.text.strip()
        if not text:
            return None

        language = self.language.detect(text, result.language)
        if language is None:
            print("\n[Aurora] I currently support English, Russian, and Chinese only.")
            return None

        print(f"\n[You/{self.language.label(language)}] {text}")
        return self.process_text(text, language=language)

    def process_text(self, text: str, language: str | None = None):
        text = text.strip()
        if not text:
            return None

        language = language or self.language.detect(text)
        if language not in self.language.supported:
            print("\n[Aurora] I currently support English, Russian, and Chinese only.")
            return None
        reply = self.assistant.process_with_emotion(text)
        response = reply.text
        print(f"\n[Aurora] {response}")

        if self.tts is not None and response:
            audio_data = self.tts.generate(text=response, language=language)
            if self.avatar is not None:
                selected = self.avatar.set_emotion(reply.emotion)
                print(f"[Avatar] LLM emotion: {selected}")
                self.avatar.start_speaking(audio_data)
            try:
                self.player.play(audio_data)
            finally:
                if self.avatar is not None:
                    self.avatar.stop_speaking()

        return response
