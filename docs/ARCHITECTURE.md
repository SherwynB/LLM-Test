# Architecture

Aurora is a local Windows voice assistant. Its components are intentionally
separate so that speech, memory, language models, voice output, and avatar
animation can be changed without rewriting the whole application.

```text
Microphone
  -> silence-gated audio turn
  -> faster-whisper transcription
  -> CN / EN / RU language guard
  -> local memory retrieval and prompt construction
  -> local Ollama response with a private avatar-expression tag
  -> completed turn stored in local memory
  -> optional Echo-TTS playback
  -> optional VMC mouth, expression, and generated talk motion
```

## Runtime entry points

| Entry point | Role |
| --- | --- |
| `main.py` | Main microphone conversation loop. |
| `language_demo.py` | Fixed language-detection samples. |
| `voice_demo.py` | Fixed TTS samples without microphone or LLM input. |
| `vmc_demo.py` | Fixed VMC animation without microphone, LLM, or TTS. |

## Speech path

`services/speech/microphone.py` records one utterance after its RMS threshold
is crossed and stops after sustained silence. `whisper_service.py` loads
faster-whisper lazily, so device listing and non-audio tests do not load the
STT model. `language_detector.py` accepts only English, Russian, and Chinese
before a transcript can reach memory or Ollama.

## Memory

Aurora has two separate local memory layers:

- **Short-term context:** `HistoryManager` retains the most recent turns in
  RAM for the current process. `MAX_HISTORY_MESSAGES` controls the limit.
- **Long-term recall:** `MemoryManager` saves each completed user/assistant
  turn to the persistent Chroma database. Before a response, Chroma returns up
  to `MAX_MEMORY_RESULTS` relevant earlier turns for the prompt.

`ProfileManager` stores a small JSON profile beside the Chroma database.
`FactExtractor` only saves facts stated directly by the user—for example a
name, language being studied, pet name, interest, or a request to remember a
note. It supports these explicit patterns in English, Russian, and Chinese; it
does not ask the LLM to infer personal information.

All memory is under `data/`, which is private state rather than source code.
Deleting that folder resets memory. Copying it transfers memory and must be
treated as a private backup operation.

## LLM and avatar metadata

`AssistantEngine` combines profile facts, short-term context, relevant Chroma
results, and the new user message. `PromptBuilder` instructs Ollama to provide
clear, professional help in the user's language. No relationship, mood, goal,
or personality system is included.

The model prefixes a reply with a private visual-expression marker. Aurora
removes that marker before printing, speaking, or saving the answer. The marker
only selects an optional VSeeFace expression; it is not camera tracking or a
claim about Aurora having feelings.

## Voice output

`EchoTTSEngine` selects a private reference clip from `reference/CN.wav`,
`reference/EN.wav`, or `reference/RU.wav` according to the accepted input
language. The adapter returns WAV bytes, so a different supported TTS engine
can later replace it without changing the conversation path.

## Avatar output

`VMCClient` sends VMC/OSC UDP messages to VSeeFace. It reads no webcam, iPhone,
body, hand, or face-tracking data. While output audio plays, it sends the
selected expression, an audio-driven `A` mouth blendshape, and small generated
root posture changes. Silent audio frames keep the mouth closed.

## Boundaries that matter

- `services/config.py` is the only runtime settings reader.
- `.env` is private; `.env.example` is the public template.
- `models/`, `reference/`, and `data/` are local-only folders.
- The TTS and avatar layers receive text/audio plus a language or expression;
  they do not access Chroma or Ollama directly.
