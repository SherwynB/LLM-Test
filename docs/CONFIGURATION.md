# Configuration

Aurora reads settings from `.env` at startup. Copy `.env.example` to `.env` and
keep `.env` private. Restart Aurora after changing a setting.

## Models and network

| Setting | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_MODEL` | `qwen3:8b` | Model name installed in Ollama. |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Local Ollama endpoint. |
| `WHISPER_MODEL` | `medium` | Hugging Face model name or local CTranslate2 directory. |
| `WHISPER_DEVICE` | `auto` | `auto`, `cuda`, or `cpu`. |
| `WHISPER_COMPUTE_TYPE` | `auto` | `float16` on CUDA or `int8` on CPU when automatic. |
| `WHISPER_BEAM_SIZE` | `5` | Beam search width for transcription. |
| `AURORA_OFFLINE` | `0` | Prevents Hugging Face model requests when set to `1`. Use only after provisioning local files. |
| `ECHO_HF_CACHE` | `models/echo-tts-cache` | Cache location used by Echo-TTS model downloads. A machine-specific override belongs only in `.env`. |

## Microphone and turn detection

| Setting | Default | Purpose |
| --- | --- | --- |
| `AURORA_MIC_DEVICE` | blank | Windows default microphone. Set an ID from `--list-devices` to force one device. |
| `AURORA_SAMPLE_RATE` | `16000` | Audio sample rate passed to faster-whisper. |
| `AURORA_VAD_THRESHOLD` | `0.015` | RMS level that starts a recording. Raise it for a noisy room; lower it for a quiet microphone. |
| `AURORA_VAD_SILENCE_SECONDS` | `0.8` | Silence needed to end a turn. Raise it if phrases are cut off. |
| `AURORA_VAD_MAX_SECONDS` | `20` | Maximum duration of one recorded turn. |

## Memory

| Setting | Default | Purpose |
| --- | --- | --- |
| `AURORA_DATA_DIR` | `data` | Base folder for private Aurora data. |
| `CHROMA_PATH` | `data/chroma` | Local Chroma database folder. |
| `MAX_MEMORY_RESULTS` | `5` | Number of retrieved memories included in a reply context. |
| `MAX_HISTORY_MESSAGES` | `10` | Recent message count retained in short-term context. |

Chroma stores completed turns in `CHROMA_PATH`. Explicit profile facts are
stored in `data/profiles/profile.json`; both locations are private and ignored
by Git. `MAX_HISTORY_MESSAGES` applies to the current process only, while
Chroma memory remains after a restart.

## LLM sampling

| Setting | Default | Purpose |
| --- | --- | --- |
| `TEMPERATURE` | `0.7` | Variation in model output. Lower is steadier; higher is less predictable. |
| `TOP_P` | `0.9` | Nucleus sampling limit. |
| `TOP_K` | `40` | Candidate-token limit. |
| `REPEAT_PENALTY` | `1.1` | Mild discouragement for repeated wording. |

## Voice references

| Setting | Default | Purpose |
| --- | --- | --- |
| `AURORA_CN_VOICE_REFERENCE` | `reference/CN.wav` | Chinese reference clip. |
| `AURORA_EN_VOICE_REFERENCE` | `reference/EN.wav` | English reference clip. |
| `AURORA_RU_VOICE_REFERENCE` | `reference/RU.wav` | Russian reference clip. |

Reference recordings can identify a person. Keep them out of Git and use only
voices you are allowed to use.

## VSeeFace / VMC

| Setting | Default | Purpose |
| --- | --- | --- |
| `VMC_ENABLED` | `0` | Enables VMC for every normal run. Prefer the `--vmc` flag while testing. |
| `VMC_HOST` | `127.0.0.1` | VSeeFace receiver host. |
| `VMC_PORT` | `39539` | VSeeFace VMC receiver UDP port. |
| `VMC_TALK_BLENDSHAPE` | `A` | VRM0 mouth blendshape used while Aurora speaks. |
| `VMC_SPEAKING_EXPRESSION` | `Joy` | Fixed expression used by `vmc_demo.py`. |
| `VMC_EXPRESSION_STRENGTH` | `0.2` | Strength of the active expression, from `0` to `1`. |
| `VMC_TALK_MOTION` | `1` | Enables generated breathing and posture motion. It is not camera tracking. |
| `VMC_TALK_MOTION_STRENGTH` | `0.025` | Controls the subtle root-motion range. Set `0` or disable the feature if an avatar reacts poorly. |

During a live reply, Aurora's LLM selects `neutral`, `joy`, `fun`, `sorrow`, or
`angry`. The private emotion marker is removed before text is displayed, stored,
or sent to TTS.
