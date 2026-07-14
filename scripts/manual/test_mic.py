"""Record one microphone utterance to an ignored WAV file."""

import soundfile as sf

from services.speech.microphone import Microphone


mic = Microphone()
audio = mic.listen()
sf.write("mic_test.wav", audio, 16000)
print("Saved mic_test.wav")
