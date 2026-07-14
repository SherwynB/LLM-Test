# Troubleshooting

## Ollama says port 11434 is already in use

Ollama is already running. Do not start a second server. Run Aurora in another
terminal, or check the installed models with `ollama list`.

## Echo-TTS starts a large Hugging Face download

Echo-TTS weights are not present in the cache selected by `ECHO_HF_CACHE`. Let
the download finish, point the private `.env` at an existing local Hugging Face
cache, or provision a cache before setting `AURORA_OFFLINE=1`.

If `AURORA_OFFLINE=1` is set before the assets exist, Echo-TTS fails instead of
downloading. That is deliberate.

## Echo-TTS source cannot be imported

Run the source setup script from the repository root:

```powershell
.\scripts\get_echo_tts.ps1 -InstallRequirements
```

The expected local source folder is `models/echo_tts`. It is ignored by Git.

## ONNX Runtime reports missing CUDA or TensorRT libraries

Aurora may print a TensorRT or CUDA provider warning when a dependency probes
available acceleration. If it continues after the warning, the component fell
back to CPU. This is separate from faster-whisper and Echo-TTS GPU support.

Use `WHISPER_DEVICE=cpu` and `WHISPER_COMPUTE_TYPE=int8` if a Whisper CUDA setup
is unstable. CUDA acceleration requires matching GPU drivers and libraries.

## Aurora records from noise or stops early

Raise `AURORA_VAD_THRESHOLD` to ignore more room noise. Raise
`AURORA_VAD_SILENCE_SECONDS` if silence detection ends phrases too early.

## A language is rejected

Aurora intentionally accepts only English, Russian, and Chinese. Japanese,
Korean, and other languages are rejected before memory, LLM, and TTS stages.
Use `language_demo.py` to check the fixed samples.

## VSeeFace does not react

Open VSeeFace first, load a VRM0 avatar, then enable the VMC receiver in
VSeeFace's General settings. The VMC receiver port belongs there, not on the
OpenSeeFace-tracking startup screen. Aurora's default receiver target is
`127.0.0.1:39539`.

Use `vmc_demo.py` before testing the full conversation. UDP does not return a
connection acknowledgement, so the sender can run without proving that VSeeFace
received the packets.

## Avatar movement looks wrong

Set `VMC_TALK_MOTION=0` to disable generated root motion. Keep mouth movement
and expressions enabled, then raise the value again gradually if the model
handles it well.
