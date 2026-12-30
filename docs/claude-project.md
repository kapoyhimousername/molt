# Claude Project

Optional, and only after the release, when the owner has confirmed it. [continue.md](continue.md) works with every LLM.

This page is about developing Molt. Nobody needs Claude to use it.

The repository holds the knowledge. The Project only points to it, so nothing is lost when a chat or the Project ends.

## Create it

1. Open claude.ai, then **Projects**, then create a project named `Molt`.
2. Paste the text below as the project instructions.
3. Add the repository `kapoyhimousername/molt` through the GitHub connection of the project knowledge, branch `dev`. Select `AGENTS.md`, `docs`, `src`, `tests` and `tools`. Leave out `archive`, `reference` and `assets`, because they use space and are rarely needed.
4. Start a chat with the handoff prompt.

## Project instructions

```text
This Project develops Molt, which manages the preinstalled apps of Android phones and tablets without root and with an undo record. The repository github.com/kapoyhimousername/molt is the only source of truth.

At the start of a chat, read AGENTS.md, then docs/tracker.md, docs/decisions.md and docs/fixes.md. docs/files.md says what each file is for. Follow the rules in AGENTS.md.

Do not repeat settled decisions as questions. Ask only when the answer changes the result.
Do not call something tested on a device unless the tracker names the device, the build and the date.
Update docs/tracker.md in the same commit as the work.
Work on the branch dev. Never put serial numbers, certificates, passwords or tokens into the repository or the chat.
```

## Handoff prompt

```text
Continue Molt. Read AGENTS.md and docs/tracker.md in the repository, branch dev. Then tell me in five lines at most: the current phase, the next task, what blocks it, and what you need from me. Start the next task if nothing blocks it.
```
