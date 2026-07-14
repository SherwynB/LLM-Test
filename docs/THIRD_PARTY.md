# Third-party components and local assets

Aurora's public repository contains the application code and setup helpers. It
does not redistribute models, cloned voices, avatar files, or third-party
source checkouts. Those assets are installed locally because they are large,
change independently, and may have their own licenses or access terms.

## Components used at runtime

| Component | Purpose in Aurora | How it is obtained |
| --- | --- | --- |
| [Ollama](https://ollama.com/) | Runs the local conversation model. | Install Ollama separately, then pull the model named in `.env`. |
| Qwen model selected in `.env` | Produces replies and emotion metadata. | Pulled by Ollama; review the model card and license before redistribution. |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Converts microphone audio to text. | Installed as a Python dependency; the selected Whisper model downloads locally on first use unless already cached. |
| [Echo-TTS](https://github.com/jordandare/echo-tts) | Produces speech from text and a local reference clip. | Clone its source with `scripts/get_echo_tts.ps1`; its weights download or are supplied through a local cache. |
| [Chroma](https://www.trychroma.com/) | Stores local conversation-memory embeddings. | Installed as a Python dependency; its stored data lives in ignored `data/`. |
| [VSeeFace](https://www.vseeface.icu/) | Receives optional VMC avatar animation. | Install separately; Aurora only sends local UDP/OSC messages. |

The links are starting points, not a substitute for reviewing each component's
current license, model card, and redistribution terms. Requirements that are
Python packages are declared in `pyproject.toml`; Echo-TTS has additional
requirements in its own cloned source tree.

## Assets that must be supplied locally

### Language reference clips

Create or provide these files after cloning:

```text
reference/CN.wav
reference/EN.wav
reference/RU.wav
```

They are ignored by Git. Use only recordings you created yourself or have clear
permission to use for voice synthesis and, if relevant, publication. A voice
clip may carry personal, contractual, and biometric implications even when it
contains no spoken name.

### Models and caches

Whisper, Echo-TTS, and Ollama model data are not part of the repository. The
first run may download them. For an offline installation, provision the local
cache first and then set `AURORA_OFFLINE=1` in the private `.env`; details are
in [Setup](SETUP.md).

### Avatar files

VRM, VRoid, Blender, and other avatar files are excluded. Before sharing an
avatar, check its creator's terms and the terms of any textures, hair, clothing,
or other resources used to make it. Aurora's VMC bridge works with an
already-running avatar application and does not bundle an avatar.

## Packaging boundary

`pyproject.toml` packages Aurora's own Python modules. It does not include
`models/`, `reference/`, `data/`, or avatar assets. This makes an editable
installation suitable for development and a source checkout while keeping local
assets private. A published package still needs the setup steps in
[Setup](SETUP.md) before TTS, STT, or an LLM can run.

## Before changing a dependency

Record the reason and version range in `pyproject.toml`, test the relevant
stage in [Testing](TESTING.md), and check whether the replacement introduces a
new model download, a new license, or a change to supported languages. Do not
copy a third-party source folder into this repository unless its license and
every included asset permit that distribution.
