# Privacy and public release

This repository is arranged as source code only. A clean public repository must
not include local configuration, conversation history, voice references, model
weights, avatar files, or a virtual environment.

That distinction matters because a file can be harmless to the program and
still be personal to its owner. A microphone name can identify hardware. A
conversation database can contain names, places, and routine details. A voice
reference can be biometric data. Treat all of them as private unless there is a
clear reason to publish them.

## Files that stay local

The root `.gitignore` excludes the following paths and file types:

| Local item | Why it stays out of Git |
| --- | --- |
| `.env` | May contain local paths, device choices, and service settings. |
| `data/` | Contains profile facts and Chroma conversation memory. |
| `reference/` and audio files | Voice recordings may be personal or licensed only for local use. |
| `models/`, caches, and weights | Large external assets with their own distribution terms. |
| `*.vrm`, `*.vroid`, `*.blend`, `*.fbx` | Avatar assets may be private or have separate redistribution rules. |
| `venv/`, logs, and generated output | Machine-specific, reproducible files. |

The repository intentionally keeps small `README.md` placeholders inside
`data/`, `reference/`, and `models/`. They explain what a new user should put
there without exposing your own files.

## Release procedure

Run these commands from the project root in a terminal owned by the GitHub
account that will publish the repository.

1. Create a local repository if this copy does not have one yet.

   ```powershell
   git init
   ```

2. Run the automated check before staging. It verifies the main private paths
   are ignored and searches text candidates for common machine-path markers.

   ```powershell
   .\scripts\audit_public_release.ps1
   ```

3. Stage the source, then run the stricter form of the same check.

   ```powershell
   git add .
   .\scripts\audit_public_release.ps1 -RequireStagedFiles
   git diff --cached --check
   git diff --cached --name-only
   ```

4. Read the staged diff, not just the file list. Look closely at documentation,
   configuration templates, screenshots, and any newly added audio or avatar
   asset.

   ```powershell
   git diff --cached
   ```

5. Check the author identity attached to the public commit. Git records that
   name and email in the commit metadata.

   ```powershell
   git config user.name
   git config user.email
   ```

   If either value is not appropriate for a public repository, set a
   repository-specific public identity before committing.

   ```powershell
   git config user.name "Your public name"
   git config user.email "your-public-email@example.com"
   ```

6. Make the first commit only after the staged diff is clean.

   ```powershell
   git commit -m "Initial public release"
   ```

## What the audit does and does not prove

`audit_public_release.ps1` is a guardrail. It confirms that selected private
paths are ignored, checks staged paths for private folders and asset types, and
looks for several common absolute-path patterns in text files. It cannot decide
whether a sentence, an image, an opaque binary file, or an unusual filename
contains identifying information. The manual staged-diff review is still
required.

`.gitignore` only affects untracked files. It does not remove a file that was
already committed. If a private file was pushed, stop publishing from that
history, rotate any exposed secret, and remove the file from every relevant
commit before treating the repository as public.

## Before making the GitHub repository public

- Confirm `.env`, `data/`, `reference/`, `models/`, `venv/`, and avatar assets
  are absent from `git diff --cached --name-only`.
- Remove personal names, hardware names, local paths, account names, and
  screenshots that reveal them.
- Confirm that all voice, avatar, model, and code assets have terms compatible
  with public distribution. See [Third-party components](THIRD_PARTY.md).
- Choose a license for Aurora's original code. Until a license is added,
  viewers can read the repository but do not receive a reuse permission. See
  [LICENSING.md](../LICENSING.md).
- Consider testing a fresh clone in a different folder or Windows user account.
  It should follow [Setup](SETUP.md) without relying on your private cache or
  reference clips.

## Ongoing hygiene

Keep private changes in `.env` and the ignored data folders. Before each pull
request or release, run the staged audit again. Do not work around an ignore
rule to share a model or voice file; document a download or creation step
instead.
