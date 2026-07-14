"""Start Aurora's local conversation loop."""

from __future__ import annotations

import argparse

from services.memory.chromadb_service import ChromaService
from services.memory.memory_manager import MemoryManager
from services.orchestrator.assistant_engine import AssistantEngine
from services.avatar.vmc_client import VMCClient
from services.config import VMC_ENABLED
from services.speech.microphone import Microphone
from services.speech.speech_manager import SpeechManager


def build_tts(name: str):
    if name == "none":
        return None
    if name == "echo":
        from services.tts.echo_tts_engine import EchoTTSEngine

        return EchoTTSEngine()
    raise ValueError(f"Unsupported TTS engine: {name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Aurora local voice assistant")
    parser.add_argument("--tts", choices=("none", "echo"), default="none")
    parser.add_argument("--vmc", action="store_true", help="Send facial animation to a VMC receiver.")
    parser.add_argument("--once", action="store_true", help="Process one spoken utterance then exit.")
    parser.add_argument("--list-devices", action="store_true", help="Show microphone device IDs then exit.")
    args = parser.parse_args()

    if args.list_devices:
        print(Microphone.list_devices())
        return

    memory = MemoryManager(ChromaService())
    avatar = VMCClient() if args.vmc or VMC_ENABLED else None
    speech = SpeechManager(
        assistant=AssistantEngine(memory),
        tts=build_tts(args.tts),
        avatar=avatar,
    )
    if avatar is not None:
        print(f"VMC avatar output: {avatar.host}:{avatar.port}")
    print("Aurora is listening. Speak naturally; press Ctrl+C to stop.")

    try:
        while True:
            speech.process_audio()
            if args.once:
                break
    except KeyboardInterrupt:
        print("\nAurora stopped.")
    except RuntimeError as error:
        print(f"\nAurora could not continue: {error}")


if __name__ == "__main__":
    main()
