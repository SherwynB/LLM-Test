# Contributing to Aurora

Keep changes small enough to test locally. New runtime settings belong in
`.env.example` and in [the configuration guide](docs/CONFIGURATION.md). New
commands need a short entry in the README or testing guide.

Do not commit any of the following:

- `.env` files, tokens, passwords, or local service URLs
- conversation memory, profile data, or logs
- microphone recordings, reference voices, avatar files, or screenshots
- model weights, Hugging Face caches, or virtual environments

Before opening a pull request, run:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\venv\Scripts\python.exe -m compileall -q .
.\scripts\audit_public_release.ps1
```

Keep comments focused on intent, not on restating the code. Preserve licenses
and notices for third-party code. A public contribution should be understandable
without access to a contributor's local models, voices, or devices.
