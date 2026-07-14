# Aurora avatar creation and LLM emotion testing

Aurora's avatar is not a webcam puppet. VSeeFace is only the local VRM
renderer, while Aurora's LLM selects one emotion for each reply and sends it
over VMC:

```text
User speech -> Aurora LLM reply + private emotion -> VMC -> VSeeFace avatar
```

The LLM may select `neutral`, `joy`, `fun`, `sorrow`, or `angry`. Aurora removes
that private marker before it reaches the console response, memory, or TTS. It
then animates the avatar's matching VRM expression, mouth, and restrained
generated talk motion while Aurora's voice plays. Mouth openness follows the
generated WAV signal, so silence keeps the mouth closed. The motion uses a
subtle breathing lift and slow posture changes rather than a rapid bounce.
There is no webcam, face, eye, body, hand, or user-motion tracking in this
Aurora integration.

## Phase 1 - create a test avatar

1. Download [VRoid Studio](https://vroid.com/en/studio) for Windows and create
   a character from a preset.
2. Keep the initial face simple and make the mouth visible. Customize the
   character only after the animation test works.
3. Save the editable `.vroid` project somewhere private and back it up.
4. Export as **VRM0 / VRM 0.x**, not VRM 1.0. VSeeFace supports VRM0 only.
5. Save the exported `.vrm` outside the public Aurora repository unless you
   deliberately intend to publish that avatar and its license permits it.

VRoid avatars normally include the VRM0 mouth preset `A` and expressions such
as `Joy`, which Aurora uses. VMC expression names are case-sensitive.

## Phase 2 - configure VSeeFace as a renderer

1. Download VSeeFace only from its [official site](https://www.vseeface.icu/),
   unzip it, and start it.
2. Load the exported VRM0 avatar. Keep the avatar visible, but do not enable
   webcam, face, iPhone, body, or hand tracking.
3. In **General settings**, enable the **VMC protocol receiver** and set its
   receiving port to `39539`.
4. Leave the VMC sender off. If it is ever enabled, use a different port so
   VSeeFace cannot send VMC packets back to itself.
5. In the VMC receiver settings, leave every **Track ...** option disabled.
   Aurora supplies only expressions and mouth movement; VSeeFace should not
   apply a second tracking source over them.

## Phase 3 - test the VMC connection alone

This test deliberately uses a fixed `Joy` expression. It proves the avatar,
VSeeFace receiver, port, and Aurora VMC sender work before testing the LLM.

```powershell
.\venv\Scripts\python.exe vmc_demo.py --seconds 10
```

Expected result: a light `Joy` expression appears for ten seconds and the
avatar makes small, slow posture changes, then returns to neutral at the end.
The mouth stays closed because this connection test does not play audio.
It does not read from any camera, microphone, LLM, or TTS model.

If VSeeFace is on another PC, use that receiver PC's LAN address and allow its
selected UDP port through the firewall:

```powershell
.\venv\Scripts\python.exe vmc_demo.py --host <VSeeFace-LAN-IP> --port 39539
```

## Phase 4 - test LLM emotion with Aurora speech

After the standalone VMC test works, run one complete Aurora turn:

```powershell
.\venv\Scripts\python.exe main.py --tts echo --vmc --once
```

Try a phrase with a clear tone, for example:

- EN: “I finally finished my project!”
- EN: “I feel really disappointed today.”
- RU: “Я очень рад, что всё получилось!”
- CN: “今天我有点难过。”

Aurora prints the selected value as `[Avatar] LLM emotion: joy` (or another
allowed emotion). During its spoken answer, VSeeFace should show the matching
expression, audio-driven mouth movement, and gentle talking motion. The mouth
should close during silent audio frames. The private `[[emotion:...]]` marker must never
be heard in TTS or appear in stored conversation text.

Keep `VMC_ENABLED=0`; `--vmc` enables the bridge for only this test run. Set
`VMC_ENABLED=1` only after repeated tests are reliable.

## Settings

Keep these values in your private `.env`:

```dotenv
VMC_ENABLED=0
VMC_HOST=127.0.0.1
VMC_PORT=39539
VMC_TALK_BLENDSHAPE=A
VMC_SPEAKING_EXPRESSION=Joy
VMC_EXPRESSION_STRENGTH=0.2
VMC_TALK_MOTION=1
VMC_TALK_MOTION_STRENGTH=0.025
```

`VMC_SPEAKING_EXPRESSION` is used only by `vmc_demo.py` as the fixed connection
test expression. During Aurora conversation, LLM emotion selects `Joy`, `Fun`,
`Sorrow`, or `Angry`; `neutral` clears the expression.

`VMC_TALK_MOTION` controls Aurora's generated breathing and posture movement
during spoken audio. It is not camera or user tracking. Set it to `0` if a
particular avatar does not react well to root movement, or lower
`VMC_TALK_MOTION_STRENGTH` for a smaller motion.

## Troubleshooting

- **No avatar movement:** confirm the VMC receiver is enabled on port `39539`.
  UDP has no acknowledgement, so a clean Aurora terminal does not prove the
  receiver got the packets.
- **Mouth moves but no emotion:** keep `VMC_TALK_BLENDSHAPE=A`, then try a
  different test expression in `.env`, such as `Fun`, for `vmc_demo.py`.
- **LLM emotion prints but has no visual effect:** ensure the model has the
  matching VRM0 expression (`Joy`, `Fun`, `Sorrow`, or `Angry`) and that all
  VSeeFace VMC `Track ...` options are off.
- **Avatar acts strangely:** keep the VSeeFace VMC sender disabled or give it
  a different port from the receiver.

References: [VRoid Studio](https://vroid.com/en/studio),
[VSeeFace VMC support](https://www.vseeface.icu/), and the
[VMC protocol](https://protocol.vmc.info/english.html).
