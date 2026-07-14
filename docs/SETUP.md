# Setup

This guide is for a fresh clone. It assumes that no models, voices, or
conversation data were copied from another machine.

## Requirements

- Windows 10 or 11
- Python 3.11 or 3.12, including the `py` launcher
- Git, if Echo-TTS source will be used
- Ollama, with a local model such as `qwen3:8b`
- sufficient free disk space for Whisper and optional TTS models

VSeeFace is optional. It is needed only for avatar output.

## Create the environment

From the project root:

```powershell
.\bootstrap.ps1
Copy-Item .env.example .env
```

`bootstrap.ps1` creates `venv` and installs Aurora as an editable package. The
editable install keeps local scripts and the optional Echo-TTS checkout
available from the working tree.

If the Python launcher is unavailable, create the environment manually:

```powershell
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -e .
```

## Build a distribution (optional)

Aurora is defined as a Python package in `pyproject.toml`. The normal local
workflow is the editable install above. To create a source archive and wheel
for a private test or a package registry, install the build helper and run it
from the project root:

```powershell
.\venv\Scripts\python.exe -m pip install build
.\venv\Scripts\python.exe -m build
```

The generated `build/`, `dist/`, and `*.egg-info/` folders are ignored by Git.
Inspect the archive before sharing it. The distribution contains Aurora source
and configuration only; it cannot contain your local models, voice clips,
memory, `.env`, or avatar files.

## Configure Ollama

Install Ollama, then download the selected model once:

```powershell
ollama pull qwen3:8b
```

Aurora expects Ollama at `http://127.0.0.1:11434` by default. Start it only if
it is not already running:

```powershell
ollama serve
```

If `ollama serve` says the port is already in use, another Ollama process is
already listening and no second server is needed.

## Configure speech-to-text

The public `.env.example` starts with `WHISPER_MODEL=medium` and
`AURORA_OFFLINE=0`. The first transcription downloads the selected
faster-whisper model through Hugging Face.

For a portable offline copy, download the model into the project once:

```powershell
.\venv\Scripts\python.exe -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='Systran/faster-whisper-medium', local_dir='models/faster-whisper/medium')"
```

Then change the private `.env` file:

```dotenv
WHISPER_MODEL=models/faster-whisper/medium
AURORA_OFFLINE=1
```

The `models/` folder is intentionally ignored by Git. Copy it privately when
moving a working offline build to another computer.

## Configure Echo-TTS

Echo-TTS source is a separate third-party checkout and is not included in the
public repository. Fetch it into the ignored `models/` directory:

```powershell
.\scripts\get_echo_tts.ps1 -InstallRequirements
```

Place your private reference clips in `reference/`:

```text
reference/CN.wav
reference/EN.wav
reference/RU.wav
```

They are excluded from Git. Echo-TTS downloads its own model weights the first
time it is used unless the private `.env` points `ECHO_HF_CACHE` at an existing
local Hugging Face cache. Set `AURORA_OFFLINE=1` only after all required files
are already present.

Test voice output without microphone input:

```powershell
.\venv\Scripts\python.exe voice_demo.py --language en
```

## Select a microphone

List devices first:

```powershell
.\venv\Scripts\python.exe main.py --list-devices
```

Leave `AURORA_MIC_DEVICE` blank to use Windows' default microphone. Otherwise
put the selected device ID in the private `.env` file. Do not publish that
setting because device names can identify local hardware.

## Optional avatar output

Create or obtain a VRM0 avatar, open it in VSeeFace, and enable VSeeFace's VMC
receiver. Aurora never needs webcam tracking for this integration. The detailed
steps are in [VMC_VSEE_FACE_SETUP.md](VMC_VSEE_FACE_SETUP.md).

## First complete check

Run the tests in this order:

```powershell
.\venv\Scripts\python.exe language_demo.py
.\venv\Scripts\python.exe main.py --once
.\venv\Scripts\python.exe voice_demo.py
```

Once text and voice work, use `--vmc` with VSeeFace open.
