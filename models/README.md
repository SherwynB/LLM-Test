# Local model assets

This directory is intentionally ignored by Git. Keep downloaded Whisper and
Echo-TTS data, local caches, and third-party source checkouts here rather than
committing them to the public repository.

For a clean clone, fetch the Echo-TTS source with:

```powershell
.\scripts\get_echo_tts.ps1 -InstallRequirements
```

The script creates `models/echo_tts`. Model weights are still separate local
downloads. See [the setup guide](../docs/SETUP.md) and
[third-party component notes](../docs/THIRD_PARTY.md) before redistributing any
asset.
