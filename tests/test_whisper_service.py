import unittest

import numpy as np

from services.speech.whisper_service import WhisperService


class _Segment:
    text = " Hello"


class _Info:
    language = "ru"
    language_probability = 0.98


class _Model:
    def transcribe(self, audio, **kwargs):
        self.audio = audio
        self.kwargs = kwargs
        return iter([_Segment(), _Segment()]), _Info()


class WhisperServiceTests(unittest.TestCase):
    def test_transcription_uses_the_injected_local_model(self):
        captured = {}

        def factory(model_name, **kwargs):
            captured["model_name"] = model_name
            captured.update(kwargs)
            return _Model()

        service = WhisperService(
            model_name="models/faster-whisper/small",
            device="cpu",
            compute_type="int8",
            model_factory=factory,
        )
        result = service.transcribe_result(np.array([[0.1], [0.2]], dtype=np.float32))

        self.assertEqual(result.text, "Hello Hello")
        self.assertEqual(result.language, "ru")
        self.assertEqual(captured, {
            "model_name": "models/faster-whisper/small",
            "device": "cpu",
            "compute_type": "int8",
        })

    def test_empty_audio_does_not_load_a_model(self):
        service = WhisperService(model_factory=lambda *args, **kwargs: self.fail("unexpected load"))
        self.assertEqual(service.transcribe(np.array([], dtype=np.float32)), "")


if __name__ == "__main__":
    unittest.main()
