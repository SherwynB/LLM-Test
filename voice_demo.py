"""Speak Aurora's fixed English, Russian, and Chinese samples without microphone input."""

from __future__ import annotations

import argparse

from services.avatar.vmc_client import VMCClient
from services.speech.audio_player import AudioPlayer
from services.tts.echo_tts_engine import EchoTTSEngine


VOICE_SAMPLES = (
    ("EN", "en", "joy", "Hello. I am Aurora. This is my English voice test."),
    ("RU", "ru", "fun", "Привет. Я Аврора. Это проверка моего русского голоса."),
    ("CN", "zh", "joy", "你好，我是 Aurora。这是我的中文语音测试。"),
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Play Aurora's built-in language voice samples.")
    parser.add_argument(
        "--language",
        choices=("all", "en", "ru", "zh"),
        default="all",
        help="Choose one language or play all three.",
    )
    parser.add_argument(
        "--vmc",
        action="store_true",
        help="Animate the VSeeFace avatar while each sample plays.",
    )
    args = parser.parse_args()

    tts = EchoTTSEngine()
    player = AudioPlayer()
    avatar = VMCClient() if args.vmc else None

    for label, language, emotion, text in VOICE_SAMPLES:
        if args.language not in {"all", language}:
            continue

        print(f"\n[Aurora/{label}] {text}")
        audio_data = tts.generate(text=text, language=language)
        if avatar is not None:
            selected = avatar.set_emotion(emotion)
            print(f"[Avatar] Demo emotion: {selected}")
            avatar.start_speaking(audio_data)
        try:
            player.play(audio_data)
        finally:
            if avatar is not None:
                avatar.stop_speaking()

    print("\nVoice demo complete.")


if __name__ == "__main__":
    main()
