# Testing

Run checks in stages. Each stage removes a dependency, so a failure has a
smaller search area.

## 1. Source and unit checks

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\venv\Scripts\python.exe -m compileall -q .
```

The unit suite covers language filtering, memory storage and retrieval,
explicit EN/RU/CN profile facts, the configurable short-term history limit,
Whisper adapter behavior, avatar-expression parsing, and VMC message shape. It
does not load large models or contact Ollama.

## 2. Language samples

```powershell
.\venv\Scripts\python.exe language_demo.py
```

Expected labels are `EN`, `RU`, and `CN`. This does not use the microphone,
Whisper, Ollama, TTS, or VSeeFace.

## 3. Microphone and STT

```powershell
.\venv\Scripts\python.exe main.py --list-devices
.\venv\Scripts\python.exe main.py --once
```

Speak one short EN, RU, or CN phrase. Aurora should print a label such as
`[You/RU]` before it asks Ollama for a response.

## 4. Verify long-term memory

Run two one-turn conversations. In the first, say an explicit fact such as
`My name is Sam and I like chess.` Stop Aurora, start it again, then ask
`What do you know about me?` Aurora should have the saved profile fact and the
relevant earlier conversation available locally. The exact wording of its reply
depends on the installed Ollama model.

To reset the private test memory, close Aurora and remove only the contents of
`data/`. Do not do this if you want to keep your saved conversations.

## 5. Voice samples

```powershell
.\venv\Scripts\python.exe voice_demo.py
```

This plays fixed English, Russian, and Chinese sentences without microphone or
Ollama input. Test a single language with `--language en`, `--language ru`, or
`--language zh`.

## 6. Avatar transport

Open VSeeFace with a VRM0 avatar and its VMC receiver enabled, then run:

```powershell
.\venv\Scripts\python.exe vmc_demo.py --seconds 10
```

The avatar should show the configured expression and generated talk motion; its
mouth stays closed because this test does not use audio. This test does not use
TTS, Ollama, microphone, or webcam.

## 7. Voice and avatar together

```powershell
.\venv\Scripts\python.exe voice_demo.py --vmc
```

The fixed language samples play through Echo-TTS while VSeeFace receives
audio-driven mouth movement and generated animation.

## 8. Full conversation

```powershell
.\venv\Scripts\python.exe main.py --tts echo --vmc --once
```

The expected sequence is: accepted transcript, Aurora text reply, selected
avatar expression, TTS audio, and avatar animation. Use the same command
without `--once` only after the single-turn test is reliable.

## Manual diagnostics

The repository also keeps a few small diagnostics under `scripts/manual/`:

| Script | Use |
| --- | --- |
| `scripts/manual/test_mic.py` | Records one microphone turn to an ignored WAV file. |
| `scripts/manual/test_whisper.py` | Records one turn, then transcribes it. |
| `scripts/manual/stream_test.py` | Sends a fixed text prompt through the assistant engine. |

These scripts are useful while diagnosing a single component, but the staged
checks above are the supported verification path for the project.
