"""Print deterministic language-detection samples without loading any AI model."""

import sys

from services.speech.language_detector import LanguageDetector


LANGUAGE_SAMPLES = (
    ("EN", "Hello Aurora, can you hear me?", "en"),
    ("RU", "Привет, Аврора, ты меня слышишь?", "ru"),
    ("CN", "你好，Aurora，你能听见我吗？", "zh"),
)


def main() -> None:
    # Make Cyrillic and Chinese output reliable in Windows terminals.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    detector = LanguageDetector()
    failed = False

    for label, phrase, expected in LANGUAGE_SAMPLES:
        detected = detector.detect(phrase)
        status = "PASS" if detected == expected else "FAIL"
        print(f"[{status}] expected={label} detected={detector.label(detected) if detected else 'UNSUPPORTED'}")
        print(f"       {phrase}")
        failed = failed or status == "FAIL"

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
