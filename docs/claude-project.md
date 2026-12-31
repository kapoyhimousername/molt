# Claude Project

Optional. The owner confirmed the release on 2026-12-31, so the Project can be created. [continue.md](continue.md) works with every LLM.

This page is about developing Molt. Nobody needs Claude to use it.

The repository holds the knowledge. The Project only points to it, so nothing is lost when a chat or the Project ends.

## Create it

1. Open <https://claude.ai/projects> and create a project. Paste the title and the description from below.
2. Open the instructions of the project and paste the text from "Project instructions".
3. In the project knowledge, press **+**, choose **GitHub** and select `kapoyhimousername/molt`. If the private repository is missing, give Claude access to it on GitHub when it asks.
4. Select `AGENTS.md`, `README.md`, `CHANGELOG.md`, the folder `docs` without `guide.pdf`, and the `.py` files directly in `src/molt`. Leave out `src/molt/data`, `archive`, `reference`, `assets` and `design`, because they are large and rarely needed.
5. Press **Sync now** before a new chat when something was pushed since the last time. The copy in the project does not update by itself.
6. For a change of the code, use Claude Code or a chat in which the repository itself is open. The project knowledge can only be read.

## Title

```text
Molt
```

## Description

```text
Development of Molt, the app manager for Android phones and tablets on Windows, Linux and Android. The repository kapoyhimousername/molt holds the code, the decisions and the open work.
```

## Project instructions

```text
This Project develops Molt, which manages the preinstalled apps of Android phones and tablets without root and with an undo record. It has a window for Windows and Linux (Python, PySide6 and QML), an Android app (Kotlin, Compose and the same Python engine) and a command line. Version 2.0.0 was published on 2026-12-31.

Source of truth
- The private repository github.com/kapoyhimousername/molt, branch dev. The project knowledge is a copy that can be older. When the repository is open in the chat, read it there.
- At the start of a chat, read AGENTS.md, docs/continue.md and the section "Open work" of docs/tracker.md. Then read docs/decisions.md and docs/fixes.md as far as the task touches them. docs/files.md says what each file is for.
- Follow AGENTS.md. Its rules come before habits of the model.

Work
- Do not ask about settled decisions again. Ask only when the answer changes the result.
- Commit to dev in stages. Update docs/tracker.md in the same commit, and the changelog, decisions, fixes and manual where they apply.
- After a release, do not move its tag.
- Before a file is deleted, name it and the reason, and wait for the answer.
- State what was run and what was only read. Call something tested on a device only when docs/tracker.md or docs/devices.md names the device, the build and the date.
- New names of packages, files, buttons and links are checked at the source before they go into a document or a step for the owner.

Limits
- Devices stay unrooted with a locked bootloader. Molt works without an LLM and without a cloud service.
- Never put serial numbers, account names, certificates, passwords, tokens or the owner's list of installed apps into the repository or the chat.
- No code, text or pictures from SolCube and otweak. fyonecon/clean_hyperos is not a source.
- The repository stays private.

Texts and steps
- Texts of Molt are plain and exact, one sentence per idea, without slogans, dashes as pauses and "not X but Y".
- Steps for the owner name the page, the button, the file with its full name and folder, and what appears afterwards. Repeat them in full. He does not have to remember earlier ones.
```

## Handoff prompt

```text
Continue the development of Molt after release 2.0.0.

Read AGENTS.md, docs/continue.md and "Open work" in docs/tracker.md, from the repository kapoyhimousername/molt, branch dev. If you cannot open the repository, use the project knowledge and tell me the date of the newest entry you find in the tracker.

Then answer in eight lines at most:
1. The state of the project and the last thing that was finished.
2. The next task by its id in the tracker, and what blocks it.
3. What you need from me, with exact steps.

Start the next task if nothing blocks it. If I attach an export or a device test of Molt, read it first, following docs/improving-the-catalog.md.
```
