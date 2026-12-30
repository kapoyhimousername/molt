# Working on Molt

This file is the entry point for every contributor, human or LLM. Read it, then `docs/tracker.md`, before any change.

## Order of reading

1. This file.
2. `docs/tracker.md`: what is done, what is next, what is open.
3. `docs/decisions.md`: what is settled. Do not reopen a decision without new evidence.
4. `docs/architecture.md`, and the source files that the task touches.

## Rules that no change may break

1. No root, no bootloader unlock, and nothing that needs either.
2. The undo line is on the disk before the change is made.
3. Every change is read back. A result counts only after the read-back.
4. Molt changes user 0 only.
5. Protection rules win over every plan. The user's own rules in `config/protect_user.json` survive updates.
6. An unknown package is never suggested and never uninstalled. The user may limit it, or turn off one unknown system app per run. The locks in `planner.unknown_lock()` and the protection rules stay.
7. No LLM and no network is needed at run time, for known and unknown devices. Research may add catalog entries, but it never becomes a step that a user has to do.
8. Serial numbers, account names and owner names never reach a file or a log.
9. Text from other projects never reaches a device by itself. A person merges it here first.
10. A command that fails never reports success. This includes the rollback scripts.

## Before a commit

```
python -m ruff check .
python -m pytest -q
python molt-cli.py selftest
```

The build server has a monthly limit of minutes for this private repository. `dev` runs the workflow Tests only. **Windows app** and **Android app** run on `main`, and by hand with **Run workflow**, which also starts the emulators. Collect changes before a push, and run the checks above locally first.

The self-test takes about three minutes and uses simulated devices. Every fixed defect gets a check in `scenario_regressions` in `src/molt/selftest.py`.

State in the commit or the reply which checks ran. Behavior on a real device counts as unverified until the tracker names the device, the ROM build and the date.

## Branches and versions

- `dev` takes all work. `main` holds released states.
- The version is in `src/molt/__init__.py` and nowhere else.
- `CHANGELOG.md` gets an entry for each change that a user can notice.

## Names

- The product is "Molt". The Python package and the command are `molt`. The launcher in a repository copy is `molt-cli.py`, because a file named `molt.py` would hide the package.
- The names `cndebloat` and `AndroidDebloat` appear only in `archive/`, in history texts and in the tests that refer to version 1.0.1.

## Privacy and secrets

- Workspaces of real devices (`devices/`, `config/`, `upstream/`) stay out of the repository. Fixtures in `tests/fixtures` hold build properties only.
- The signing certificate (`.pfx`), its password and tokens never enter the repository, a chat or the build server.

## Code from other projects

| Source | Allowed |
| --- | --- |
| Resolvent | Everything. Same owner |
| UAD-ng, BloatGuard, ShizuWall (GPL-3.0) | Code and data, with a notice |
| Canta (LGPL-3.0), originos-toolkit, android-17-uninstall, android-debloat-prompt (MIT) | Code and data, with a notice |
| SolCube (all rights reserved) | No code, text or images. Facts such as a settings key may be tested and used in new code |
| otweak (MIT badge, no license file) | Treated like SolCube until its author adds a license |

Each reuse gets a line in `THIRD_PARTY_NOTICES.md`.

## Writing

Documents, UI text, comments and commit messages read like a service manual. Use short sentences with a subject and a verb, facts and numbers instead of adjectives, and sentence case in headings. Do not use em dashes, semicolons in prose, emojis, slogans or praise.

## After a change

Update `docs/tracker.md` in the same commit: the state of the item, the date and the evidence. Add a decision to `docs/decisions.md` when one was made.
