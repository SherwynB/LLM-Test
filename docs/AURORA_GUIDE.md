# Aurora development guide

This guide explains the parts of Aurora that are normally changed during local
development. It describes the private development copy, not the public GitHub
mirror. Keep models, voice clips, `.env`, and `data/` in the private copy.

## What happens during a voice turn

`main.py` builds this local pipeline:

```text
Microphone
  -> Microphone.listen()
  -> faster-whisper transcription
  -> EN / RU / CN language check
  -> local profile and Chroma lookup
  -> Qwen through local Ollama
  -> completed turn stored in local memory
  -> optional Echo-TTS
  -> Windows audio output
  -> optional VSeeFace VMC animation
```

The microphone waits for speech, records until it detects a pause, then sends
one phrase to Whisper. Aurora repeats this loop until `Ctrl+C` is pressed.

## Start and stop

Open PowerShell in the private Aurora folder:

```powershell
cd "C:\Users\My PC\Desktop\C\Test\Aurora"
ollama serve
.\venv\Scripts\python.exe main.py
```

If Ollama is already running, do not start a second server. Use these commands
while configuring or diagnosing input:

```powershell
.\venv\Scripts\python.exe main.py --list-devices
.\venv\Scripts\python.exe main.py --once
```

Set `AURORA_MIC_DEVICE` in your private `.env` when Windows' default input is
not the intended microphone. Add `--tts echo` after text conversation works.
Add `--vmc` only after VSeeFace receives the standalone demo.

## Files that matter

| File or folder | Purpose | Typical change |
| --- | --- | --- |
| `.env` | Private runtime settings | Device, model paths, memory limits, and VMC settings. |
| `main.py` | Command-line entry point | Add a supported command-line option or TTS selection. |
| `services/speech/` | Microphone, STT, language gate, and playback | Adjust utterance timing or replace STT. |
| `services/orchestrator/assistant_engine.py` | One complete assistant turn | Change how local context is assembled. |
| `services/llm/prompt_builder.py` | Professional LLM instructions | Adjust answer style or prompt structure. |
| `services/memory/` | Chroma recall, profile data, and explicit-fact rules | Add a safe profile rule or change retrieval limits. |
| `services/tts/` | Voice-engine boundary | Add another TTS engine implementing `generate()`. |
| `services/avatar/vmc_client.py` | VSeeFace/VMC sender | Change animation or expression mapping. |
| `data/` | Private long-term memory and profile | Back up privately; never commit it. |
| `models/` | Local model files and caches | Copy privately to a new computer after provisioning. |

## Memory behavior

Aurora has real local memory, but it is deliberately simple and inspectable.

- `data/chroma/` is the persistent Chroma database. It stores each completed
  user/assistant turn and retrieves relevant older turns for the next prompt.
- `data/profiles/profile.json` is a small JSON profile for direct user facts.
- `HistoryManager` holds recent turns only while Aurora is running. Its limit
  is `MAX_HISTORY_MESSAGES`.

`FactExtractor` saves only direct statements. It supports names, languages
being studied, dog names, interests, and explicit notes in English, Russian,
and Chinese. Examples include:

```text
My name is Sam.
Меня зовут Анна.
我叫小林。
I enjoy chess.
Я изучаю японский.
请记住我喜欢简短的回答。
```

The LLM does not infer new personal facts. To erase all local memory, stop
Aurora and remove the contents of `data/`. Back up `data/` before doing this.

## Important `.env` settings

The full reference is in [Configuration](CONFIGURATION.md). The usual settings
to adjust are:

| Setting | Default | Effect |
| --- | --- | --- |
| `AURORA_MIC_DEVICE` | blank | Uses the Windows default microphone when blank. |
| `AURORA_VAD_THRESHOLD` | `0.015` | Higher ignores more room noise; lower catches quieter speech. |
| `AURORA_VAD_SILENCE_SECONDS` | `0.8` | Pause length that ends a phrase. Increase it if speech is cut off. |
| `WHISPER_MODEL` | `medium` | Faster-Whisper model name or local model path. |
| `OLLAMA_MODEL` | `qwen3:8b` | Local Ollama model used for answers. |
| `MAX_MEMORY_RESULTS` | `5` | Maximum relevant Chroma turns sent to Ollama. |
| `MAX_HISTORY_MESSAGES` | `10` | Recent turns kept in RAM for this run. |
| `VMC_ENABLED` | `0` | Enables VMC output for normal runs. |

Restart Aurora after editing `.env`.

## Models and portability

The source repository does not contain model weights, personal memory, or voice
references. Provision them in the private development copy:

- **Qwen:** managed outside the project by Ollama. Run `ollama pull qwen3:8b`.
- **Faster-Whisper:** downloads on first transcription unless `WHISPER_MODEL`
  points at a local CTranslate2 directory.
- **Echo-TTS:** source is installed into ignored `models/echo_tts` with
  `scripts/get_echo_tts.ps1`; weights download to `ECHO_HF_CACHE` on first use.
- **Voice references:** put privately owned `CN.wav`, `EN.wav`, and `RU.wav`
  under `reference/`.

For offline use, provision the required local models and caches first, then set
`AURORA_OFFLINE=1`. Ollama models remain managed by Ollama and are not made
portable merely by copying Aurora's folder.

## Changing behavior safely

Keep the assistant professional by changing only the concise instructions in
`services/llm/prompt_builder.py`. Do not reintroduce relationship scoring,
dating prompts, hidden moods, or fabricated personal facts. If a new behavior
needs saved data, add an explicit rule in `services/memory/fact_extractor.py`
and a matching unit test.

To add a voice engine, implement `generate(text, language) -> bytes` from
`services/tts/tts_engine.py` and add its option in `build_tts()` in `main.py`.
`SpeechManager` plays the returned WAV bytes and can forward them to the VMC
client for audio-driven mouth movement.

## Recommended test order

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\venv\Scripts\python.exe language_demo.py
.\venv\Scripts\python.exe main.py --list-devices
.\venv\Scripts\python.exe main.py --once
.\venv\Scripts\python.exe voice_demo.py --language en
.\venv\Scripts\python.exe vmc_demo.py --seconds 10
.\venv\Scripts\python.exe main.py --tts echo --vmc --once
```

The VMC demo needs VSeeFace open with a VRM0 avatar and its VMC receiver
enabled. It uses generated movement only and does not track the user.

## Public GitHub workflow

Develop and test only in the private Aurora folder. Once a change is working,
copy public-safe source changes into `LLM-Test` with the approved Robocopy
command, stage the result, run the release audit, inspect the staged diff, and
then commit. Do not copy `.env`, `data/`, `reference/`, models, audio, or avatar
assets into the public repository.
