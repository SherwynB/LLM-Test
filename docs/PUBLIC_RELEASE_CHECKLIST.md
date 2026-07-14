# Public release checklist

Use this short checklist immediately before the first public commit. For the
reason behind each item and the exact commands, read
[Privacy and public release](PRIVACY_AND_RELEASE.md).

- [ ] The private `.env` is untracked; only `.env.example` is present.
- [ ] No `data/` memory, `reference/` audio, `models/` files, virtual
      environments, avatar assets, or generated media are staged.
- [ ] The staged diff contains no names, hardware labels, local paths, account
      details, screenshots, or voice recordings.
- [ ] `.\scripts\audit_public_release.ps1 -RequireStagedFiles` passes.
- [ ] `git diff --cached --check` passes.
- [ ] The Git commit author name and email are suitable for public metadata.
- [ ] Licenses and redistribution terms have been checked for code, models,
      voices, and avatar assets.
- [ ] A license has been selected for Aurora's original code.
- [ ] A fresh clone has been tested without relying on private files.

Do not publish until every applicable item is checked. An ignore rule prevents
new files from being added by default; it does not erase a file that was
committed earlier.
