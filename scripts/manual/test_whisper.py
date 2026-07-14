"""Record one microphone utterance and transcribe it with Whisper."""

from services.speech.microphone import Microphone
from services.speech.whisper_service import WhisperService


mic = Microphone()
whisper = WhisperService()
audio = mic.listen()

print("Transcribing...")
print(whisper.transcribe(audio))
