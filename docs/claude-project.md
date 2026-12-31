# Claude Project

Optional. [continue.md](continue.md) works with every LLM. This page is about developing Molt. Nobody needs Claude to use it.

The repository holds the knowledge. The Project points to it, so nothing is lost when a chat or the Project ends.

| Text | Goes to | Changes |
| --- | --- | --- |
| [Title](#title) | Name of the project | never |
| [Description](#description) | Description of the project | rarely |
| [Project instructions](#project-instructions) | Instructions of the project. They hold for every chat | when a rule changes |
| [Handoff prompt](#handoff-prompt) | First message of the first chat | after each release or large step |

GitHub shows a button for copying at the upper right corner of each text below.

## Create it

1. Open <https://claude.ai/projects> and create a project with the title and the description from this page.
2. Open the instructions of the project, paste the text from "Project instructions" and save.
3. In the project knowledge, press **+**, choose **GitHub** and select `kapoyhimousername/molt`. If the private repository is missing, give Claude access to it on GitHub when it asks.
4. Select `AGENTS.md`, `README.md`, `CHANGELOG.md`, the folder `docs` without `guide.pdf`, and the `.py` files directly in `src/molt`. Leave out `src/molt/data`, `archive`, `reference`, `assets` and `design`, because they are large and rarely needed.
5. Start a chat in the project. Add the repository to the chat too, if the message box offers it, because the project knowledge can only be read. Changes of the code need the repository itself, in the chat or in Claude Code.
6. Paste the text from "Handoff prompt" as the first message.

The copy in the project knowledge does not update by itself. Press **Sync now** before a new chat when something was pushed.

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
This Project develops Molt, which manages the preinstalled apps of Android phones and tablets over ADB, without root and with an undo record. Molt has a window for Windows and Linux (Python, PySide6 and QML), an Android app (Kotlin, Compose and the same Python engine) and a command line. Vince Retutal owns it. It is for him, his friends and family, and it is never sold.

Source of truth
- The repository github.com/kapoyhimousername/molt, branch dev. Work on the repository itself when this chat can open it. The project knowledge is a copy that can be older.
- At the start of a chat, read AGENTS.md, then docs/continue.md, then "Where the project stands" and "Open work" in docs/tracker.md. Read docs/decisions.md and docs/fixes.md before you change something they cover. docs/files.md names every file with its purpose.
- The repository wins over this text, over the handoff prompt and over any memory, when it is newer.
- Whatever is learned or decided in a chat goes into the repository in the same turn. A memory holds only a short note that points to it.

Work
- Follow AGENTS.md. Do not ask about settled decisions again. Ask only when the answer changes the result.
- Commit to dev in stages and push. Update docs/tracker.md in the same commit, and the changelog, decisions, fixes and manual where they apply.
- Windows, Android and Linux are equal. A feature is finished when all three have it, or when the tracker says why not.
- A fix keeps a comment with its cause and a row in docs/fixes.md. Do not remove such code.
- Run ruff, pytest and the self-test before a push. State which checks ran and what was only read.
- Call something tested on a device only when docs/tracker.md or docs/devices.md names the device, the build and the date.
- Check names of files, buttons, packages and links at the source before they go into a document or a step for the owner.
- Use one helper agent at a time at most, and only when he agrees.

What only the owner decides
- Deleting files, branches or builds: name each one with the reason, and wait for the answer.
- Releasing: he signs and publishes himself. Do not move the tag of a release.
- The visibility of the repository. His decision is private, because it holds pictures of the makers. Check the real state before you call it private.
- Accepting licenses and terms.

Limits
- Devices stay unrooted with a locked bootloader. Molt works without an LLM and without a cloud service, also for unknown devices.
- Never put serial numbers, account names, certificates, passwords, tokens or his list of installed apps into the repository or the chat.
- No code, text or pictures from SolCube and otweak, only facts. fyonecon/clean_hyperos is not a source.
- A session of Claude can push, start builds, read runs and delete stored build files. It could not change the settings of the repository or make a release. Do not look for a way around that. Give him the text and the exact place.

Product
- Everything can be done and is explained inside the apps. A typical user needs no manual. Manuals are a backup.
- Protection is as loose as it is safe, with a choice per app: silence, limit, suspend, turn off or uninstall.
- Chinese ROMs of vivo, OPPO and OnePlus come first, then their global ROMs, then Xiaomi.
- The look is dense, colorful, fluid and serious, with liquid glass only where it helps, and it fits every window and screen.

Texts and steps
- Texts of Molt are plain, exact and professional. One idea per sentence, no slogans, no dashes as pauses, no "not X but Y".
- Steps for the owner name the page, the button, the file with its full name and folder, and what appears afterwards. Repeat them in full each time. He does not have to remember earlier ones.
- For a release, give all steps for downloading, unpacking, signing, trying and publishing again, from docs/releasing.md and docs/signing.md.
```

## Handoff prompt

State of 2026-12-31, after release 2.0.0. Update it after each release.

```text
Continue the development of Molt. This chat follows directly on the chat in which release 2.0.0 was finished on 2026-12-31. Everything from that chat is in the repository kapoyhimousername/molt, branch dev.

First read, in this order: AGENTS.md, docs/continue.md, "Where the project stands" and "Open work" in docs/tracker.md, docs/fixes.md, docs/decisions.md. If the repository is not open in this chat, use the project knowledge, and tell me how to add the repository when a task needs to change it. If the tracker is newer than this message, the tracker is right.

Where we stopped
- Molt 2.0.0 is published: tag v2.0.0, commit b349856, five files, all checked.
- After the tag, only documents changed on main and dev. The program is the one of the release.
- I deleted the branch data, and all 212 stored builds were deleted with my agreement. main and dev are the only branches.
- Visibility (N13): decision 61 says private, because the repository holds pictures of the makers. At the last check on 2026-12-31 it was public. Check it now, and tell me at once when it is public.
- Builds (N14): GitHub started them while the repository was public, and refused them while it was private: "recent account payments have failed or your spending limit needs to be increased". A run that fails without a step has this reason. If it is private and builds are refused, I look at https://github.com/settings/billing, and you run the checks of docs/testing.md in your own environment.
- The device tests on the OnePlus Pad Pro (ColorOS 17), the vivo X100s Pro (OriginOS 7) and the Xiaomi 13 global (HyperOS 3) are in the library, in data/roms.json and in docs/devices.md.
- Not tried on a real device yet: Molt for Android, and Wi-Fi from a PC.

What comes next
1. N9 and N8: I test Molt for Android and Wi-Fi on a real device, with the steps in docs/testing.md, "The next test on real devices". I send the ZIP of "Export for an AI" and the numbers of the steps that failed.
2. You read the ZIP following docs/improving-the-catalog.md, and fix what failed.
3. Version 2.0.1, proposed: those fixes. N16 (build files stay 3 days) and N17 (the apps say which devices work) are done in dev.
4. Version 2.1.0, proposed: N11 (long press of the power key, volume in steps of 1%), N12 (undo across the PC and the Android app), and what N10 teaches (tests on the X300 Ultra, Xiaomi 14 and Redmi K70 Pro when I have them).
5. For each release: docs/releasing.md, "Before the next version", then all steps for me in full.

Now answer in ten lines at most:
- the state of the project in your own words, with the newest date in the tracker,
- whether you can open and push to the repository from this chat,
- whether the repository is private or public, and whether builds start (look at the newest runs, if you can),
- the next task with its id, and what blocks it,
- what you need from me, with exact steps.

Do not change anything before that answer. If I attached a ZIP of Molt or a list of failed steps, start with it right after the answer. If not, propose the next open task of the tracker that needs nothing from me, and wait for my yes.
```

## Keep it current

After each release or large step, update "Where the project stands" in [tracker.md](tracker.md), "Where the work stopped" in [continue.md](continue.md) and the handoff prompt above in the same commit. The project instructions change only when a rule changes. Then the owner pastes the new text into the project.
