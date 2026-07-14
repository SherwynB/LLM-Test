import unittest

from services.speech.language_detector import LanguageDetector


class LanguageDetectorTests(unittest.TestCase):
    def setUp(self):
        self.detector = LanguageDetector()

    def test_supported_language_samples(self):
        self.assertEqual(self.detector.detect("Hello Aurora, can you hear me?"), "en")
        self.assertEqual(self.detector.detect("Привет, Аврора, ты меня слышишь?"), "ru")
        self.assertEqual(self.detector.detect("你好，Aurora，你能听见我吗？"), "zh")

    def test_known_short_english_greeting_beats_bad_whisper_guess(self):
        self.assertEqual(self.detector.detect("HELLO!", whisper_language="de"), "en")

    def test_unknown_short_latin_phrase_is_rejected(self):
        self.assertIsNone(self.detector.detect("hola", whisper_language="es"))

    def test_unsupported_language_is_rejected(self):
        self.assertIsNone(self.detector.detect("こんにちは、元気ですか？"))


if __name__ == "__main__":
    unittest.main()
