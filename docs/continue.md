# Continue the work

For any person or LLM, in any program. Nothing here depends on one provider, and Molt itself never needs an LLM.

## Where things are

| Question | Place |
| --- | --- |
| Rules and checks | [AGENTS.md](../AGENTS.md) |
| What is done, what is next | [tracker.md](tracker.md). The first section lists everything that is open |
| What the owner wants | the section below, and the requirements Q1 to Q68 in the tracker |
| What is settled | [decisions.md](decisions.md) |
| Which fixes must not be undone | [fixes.md](fixes.md) |
| How the code is built | [architecture.md](architecture.md) |
| What real devices showed | [devices.md](devices.md) |
| How to test | [testing.md](testing.md) |
| How to release | [releasing.md](releasing.md), [signing.md](signing.md) |
| How to use an export of a user | [improving-the-catalog.md](improving-the-catalog.md) |

## Start

1. Clone `https://github.com/kapoyhimousername/molt` and check out `dev`. The repository is private, so the program needs access that the owner gave.
2. `python -m venv .venv`, then `.venv/bin/pip install -e ".[window,dev]"` (Windows: `.venv\Scripts\pip`).
3. Run the first three checks of [testing.md](testing.md). They pass on every commit of `dev`.
4. Take the first item of the tracker that is `next`.

A program without access to GitHub can work with the ZIP of the repository. It returns changed files or a patch, and the owner commits them.

## What the owner wants

Collected from his messages up to 2026-12-30. Newer wishes go into the tracker as a requirement, and here when they hold for all future work.

- Molt is for him, his friends and family. It is never sold. The repository stays private, also after the release, and the pictures of the devices stay inside.
- Devices stay unrooted with a locked bootloader. Chinese ROMs of vivo, OPPO and OnePlus come first, then their global ROMs, then Xiaomi.
- Everything can be done in the apps, with help inside them. Files such as the manual are a backup.
- No LLM at run time, on old, new and unknown devices. An LLM may improve Molt with an export.
- Windows 11, Android and Linux are equal parts of the first release. Fedora is the distribution he uses.
- Setup and signing steps are exact: which page, which button, what to see afterwards. "Download and install ADB" is not a step.
- The look is dense, colorful, fluid and serious. Liquid glass is used where it helps (window.md). Nothing is stretched or cramped on any screen.
- The four logos stay as they are. About says "by Vince Retutal", and the license is small.
- Developer options are on during the use and off afterwards. Both apps say so.
- Protection is as loose as it is safe. A lock needs a reason: start, unlock, screen, calls or ADB. He may lift a lock that is only a guess. He decides per app between silence, limit, suspend, turn off and uninstall.
- All features of otweak, OriginOS Toolkit and SolCube, in own code, and the installation of the original apps. Molt downloads apps by itself, without a browser.
- The library should be complete. Exports may name the apps that he installed, and entries about such apps are welcome. His list itself stays private.
- His lists and exports add to the first prompts and the other projects. They do not replace them.
- Maximum function and no known fault come before a short test time. Tests that would only repeat an unchanged result can be left out.
- He forgets details between sessions. Repeat the exact steps when he needs them.
- Every message, page and comment is plain and exact. No slogans, no dashes as pauses, no "not X but Y", no praise.

His devices, all Chinese versions: OnePlus Pad Pro in green, vivo X300 Ultra in white, vivo X100s Pro (for tests), Xiaomi 14 in black, Redmi K70 Pro in black. He uses Windows 11 and a laptop with Fedora.

## Finish a piece of work

1. The checks pass.
2. The tracker, and where it applies the changelog, decisions, fixes and the manual, change in the same commit.
3. A feature counts as final only when the repository describes it. A program with a memory of its own stores a short note there too, with the name of the document. The repository stays the source, and the memory only points to it.
