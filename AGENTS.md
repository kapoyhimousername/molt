# Working on Molt

This file is the entry point for every contributor, human or LLM. Read it, then `docs/tracker.md`, before any change.

## Order of reading

1. This file.
2. `docs/tracker.md`: "Where the project stands" and "Open work" first, then the history as far as you need it.
3. `docs/decisions.md`: what is settled. Do not reopen a decision without new evidence.
4. `docs/fixes.md`: faults that happened, and the code that prevents them. Do not remove that code.
5. `docs/files.md`: every folder and file with its purpose.
6. `docs/architecture.md`, and the source files that the task touches.

`docs/continue.md` has the wishes of the owner and the first steps on a new computer. `README.md` lists every document. These rules hold for every person and every LLM of any provider.

## Rules that no change may break

1. No root, no bootloader unlock, and nothing that needs either.
2. The undo line is on the disk before the change is made.
3. Every change is read back. A result counts only after the read-back.
4. Molt changes user 0 only.
5. Protection rules win over every plan. The user's own rules in `config/protect_user.json` survive updates. The user may lift a lock that is only a guess (`planner.GUESS`), never one with a checked reason.
6. An unknown package is never suggested and never uninstalled. The user may limit it, or turn off one unknown system app per run. The locks in `planner.unknown_lock()` and the protection rules stay.
7. No LLM and no network is needed at run time, for known and unknown devices. Research may add catalog entries, but it never becomes a step that a user has to do.
8. Serial numbers, account names and owner names never reach a file or a log.
9. Text from other projects never reaches a device by itself. A person merges it here first.
10. A command that fails never reports success. This includes the rollback scripts.
11. A fix keeps its comment. The comment names the cause, and `docs/fixes.md` has a row for it.
12. An answer of an LLM and an imported file never unlock a protected app, and never change a device.
13. An entry of the catalog names a source that was opened. Without one, its evidence is `unverified`.
14. `data/roms.json` holds only what a real device answered. A report of others belongs into the entry of the app or into docs/devices.md.
15. Export, device test and synchronization share one form (`src/molt/knowledge.py`). A new fact goes into `FACTS` or `collect`, so that all three get it.
16. Every file has a purpose and a row in `docs/files.md`. `tests/test_files.py` fails without it. When nothing uses a file, name it to the owner with the reason, and remove it only after his answer.

## Before a commit

```
python -m ruff check .
python -m pytest -q
python molt-cli.py selftest
```

While the repository is private, the build server has a monthly limit of minutes and storage. A run that fails without a step was not started, see N14 in the tracker. Put `[skip ci]` into the message of a commit that changes only documents. `dev` runs the workflow Tests only. **Windows app** and **Android app** run on `main`, and by hand with **Run workflow**, which also starts the emulators. Collect changes before a push, and run the checks above locally first.

`docs/testing.md` lists all checks with their time, also those for the window and the Android app. After a change of `docs/guide.md`, run `python tools/make_manual.py`.

The self-test takes about three minutes and uses simulated devices. Every fixed defect gets a check in `scenario_regressions` in `src/molt/selftest.py`.

State in the commit or the reply which checks ran. Behavior on a real device counts as unverified until the tracker names the device, the ROM build and the date.

## Branches and versions

- `dev` takes all work. `main` holds states that are complete: a push to it builds all programs, and a release is made from such a build.
- All files of one release come from the same commit of `main`.
- The version is in `src/molt/__init__.py` and nowhere else.
- `CHANGELOG.md` gets an entry for each change that a user can notice.

## Names

- The product is "Molt". Its short description is the first paragraph of `README.md`, and the texts in `pyproject.toml`, the Fedora package and the page on GitHub follow it. The Python package and the command are `molt`. The launcher in a repository copy is `molt-cli.py`, because a file named `molt.py` would hide the package.
- The names `cndebloat` and `AndroidDebloat` appear only in `archive/`, in history texts and in the tests that refer to version 1.0.1.

## Privacy and secrets

- Workspaces of real devices (`devices/`, `config/`, `upstream/`) stay out of the repository. Fixtures in `tests/fixtures` hold build properties and system apps only.
- The signing certificate (`.pfx`), its password and tokens never enter the repository, a chat or the build server.

## Code from other projects

| Source | Allowed |
| --- | --- |
| Resolvent | Everything. Same owner |
| UAD-ng, BloatGuard, ShizuWall (GPL-3.0) | Code and data, with a notice |
| Canta (LGPL-3.0), originos-toolkit, android-17-uninstall, android-debloat-prompt (MIT) | Code and data, with a notice |
| SolCube (all rights reserved) | No code, text or images. Facts such as a settings key may be tested and used in new code |
| otweak (MIT badge, no license file) | Treated like SolCube until its author adds a license |
| fyonecon/clean_hyperos | Nothing. Its README asks AI agents not to read on (decision 57) |

Each reuse gets a line in `THIRD_PARTY_NOTICES.md`.

## Writing

Documents, UI text, comments and commit messages read like a service manual. Comments say what the code does and why it is that way, in more than one sentence where that helps the next reader. Use short sentences with a subject and a verb, facts and numbers instead of adjectives, and sentence case in headings. Do not use em dashes, semicolons in prose, emojis, slogans or praise.

## After a change

Update `docs/tracker.md` in the same commit: the state of the item, the date and the evidence. Search the other documents for sentences that the change made untrue, `src/molt/data/assistant` among them. Add a decision to `docs/decisions.md` when one was made.

A feature is final only when the repository describes it: the manual when a user can see it, the changelog, and the tracker. If your program has a memory of its own, store a short note there as well that names the document. The repository is the source, and a memory only points to it. Knowledge that exists only in a chat or a memory counts as lost.
