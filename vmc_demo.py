"""Exercise Aurora's VMC avatar output without the microphone, LLM, or TTS."""

from __future__ import annotations

import argparse
from time import monotonic, sleep

from services.avatar.vmc_client import VMCClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Send an expression-and-motion test to VSeeFace.")
    parser.add_argument("--host", default=None, help="VSeeFace receiver host; defaults to .env.")
    parser.add_argument("--port", type=int, default=None, help="VSeeFace receiver port; defaults to .env.")
    parser.add_argument("--seconds", type=float, default=10.0, help="How long to animate the avatar.")
    args = parser.parse_args()

    if args.seconds <= 0:
        parser.error("--seconds must be greater than zero.")

    client_args = {}
    if args.host:
        client_args["host"] = args.host
    if args.port:
        client_args["port"] = args.port
    avatar = VMCClient(**client_args)

    print(f"Sending VMC test animation to {avatar.host}:{avatar.port} for {args.seconds:g} seconds.")
    print("Watch for posture movement and the speaking expression. The mouth stays closed because this test has no audio.")
    avatar.start_speaking()
    deadline = monotonic() + args.seconds
    try:
        while monotonic() < deadline:
            sleep(0.1)
    except KeyboardInterrupt:
        print("\nStopping VMC test.")
    finally:
        avatar.stop_speaking()
        print("VMC test finished; Aurora reset the mouth and expression to neutral.")


if __name__ == "__main__":
    main()
