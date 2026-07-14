# Aurora

Aurora is a local Windows voice assistant. It listens for one spoken turn at a
time, transcribes it, retrieves local conversation context, asks a local Ollama
model for a reply, and can speak the reply through a reference-conditioned TTS
engine. An optional VSeeFace bridge gives a VRM0 avatar mouth movement,
LLM-selected expressions, and generated talking motion.

The repository is source-only by design. It does not contain conversation
history, voice recordings, model weights, virtual environments, or avatar
assets.

`pyproject.toml` makes the project installable with `pip install -e .`. A
source archive or wheel can be created with the optional build instructions in
[the setup guide](docs/SETUP.md).

## What is included

- microphone capture with silence detection
- faster-whisper speech-to-text
- English, Russian, and Chinese input guard
- Ollama-backed assistance and local Chroma memory
- Echo-TTS adapter with separate CN, EN, and RU reference clips
- VMC output for VSeeFace without webcam or body tracking
- fixed language, voice, and avatar test commands

## Quick start

Use Python 3.11 or 3.12 and run the setup steps from the repository root:

```powershell
.\bootstrap.ps1
Copy-Item .env.example .env
ollama pull qwen3:8b
```

Start Ollama in one terminal if it is not already running:

```powershell
ollama serve
```

Then run Aurora in another terminal:

```powershell
.\venv\Scripts\python.exe main.py --list-devices
.\venv\Scripts\python.exe main.py --once
```

The first public-clone setup needs additional local assets before Whisper or
Echo-TTS can run. Follow [the setup guide](docs/SETUP.md) in order.

## Common commands

```powershell
# Check language handling without microphone or models.
.\venv\Scripts\python.exe language_demo.py

# Hear fixed EN, RU, and CN samples without microphone or LLM input.
.\venv\Scripts\python.exe voice_demo.py

# Send a VMC animation test to an already-running VSeeFace instance.
.\venv\Scripts\python.exe vmc_demo.py --seconds 10

# Run one live conversation turn with voice and avatar output.
.\venv\Scripts\python.exe main.py --tts echo --vmc --once
```

## Documentation

Start with the [documentation index](docs/README.md). It covers installation,
runtime settings, architecture, testing, VSeeFace, third-party assets,
troubleshooting, and the public-release process.

Before publishing, run the release audit after `git init`:

```powershell
.\scripts\audit_public_release.ps1
git add .
.\scripts\audit_public_release.ps1 -RequireStagedFiles
```

## Licensing

No license has been selected for Aurora's original project code. Public
visibility alone does not grant reuse rights. Choose and add a license before
accepting outside contributions or inviting others to reuse the code. See
[LICENSING.md](LICENSING.md).
