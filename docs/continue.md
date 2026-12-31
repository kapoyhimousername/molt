# Continue the work

For any person or LLM, in any program. Nothing here depends on one provider, and Molt itself never needs an LLM.

## Where things are

| Question | Place |
| --- | --- |
| Rules and checks | [AGENTS.md](../AGENTS.md) |
| What each file is for | [files.md](files.md) |
| What is done, what is next | [tracker.md](tracker.md). The first section lists everything that is open |
| What the owner wants | the section below, and the requirements Q1 to Q80 in the tracker |
| What is settled | [decisions.md](decisions.md) |
| Which fixes must not be undone | [fixes.md](fixes.md) |
| How the code is built | [architecture.md](architecture.md) |
| What real devices showed | [devices.md](devices.md) |
| How to test | [testing.md](testing.md) |
| Texts for a Claude Project | [claude-project.md](claude-project.md) |
| How to release | [releasing.md](releasing.md), [signing.md](signing.md) |
| How to use an export of a user | [improving-the-catalog.md](improving-the-catalog.md) |

## Start

1. Clone `https://github.com/kapoyhimousername/molt` and check out `dev`. If the repository is private, the program needs access that the owner gave.
2. `python -m venv .venv`, then `.venv/bin/pip install -e ".[window,dev]"` (Windows: `.venv\Scripts\pip`).
3. Run the first three checks of [testing.md](testing.md). They pass on every commit of `dev`.
4. Take the first item of the tracker that is `next`.

A program without access to GitHub can work with the ZIP of the repository. It returns changed files or a patch, and the owner commits them.

## Where the work stopped

State of 2026-12-31, after release 2.0.0. The tracker has the details and wins when it is newer.

- Release 2.0.0 is published and checked. The changes for 2.0.1 are in `dev`, and the tracker lists them.
- The branch `data` and all stored builds are deleted. `main` and `dev` are the only branches.
- The repository was public at the last check on 2026-12-31, although the decision is private (N13). The owner has to confirm one of the two. GitHub starts builds while it is public, and refused them while it was private (N14). A failed run without any step in it has this reason, and the code is not at fault. Read the message of the run before you look for a fault.
- The owner tests Molt for Android and Wi-Fi next (N8, N9). His answer is the ZIP of **Export for an AI** and the numbers of the points that failed. Work on it follows [improving-the-catalog.md](improving-the-catalog.md).
- Then come the fixes for version 2.0.1, and later N10 to N12. N16 and N17 are done in `dev`.

## What the owner wants

Collected from his messages up to 2026-12-31. Release 2.0.0 was published on 2026-12-31. Newer wishes go into the tracker as a requirement, and here when they hold for all future work.

- Molt is for him, his friends and family. It is never sold. The repository stays private, also after the release, and the pictures of the devices stay inside.
- Devices stay unrooted with a locked bootloader. Chinese ROMs of vivo, OPPO and OnePlus come first, then their global ROMs, then Xiaomi.
- Molt must not open abruptly: a splash screen of at least 3 seconds, an introduction at the first start, and Home with arrows to the menu at every start.
- Everything can be done in the apps, with help inside them. Files such as the manual are a backup. A typical user finds every step, prerequisite and explanation on the page where it is needed.
- No LLM at run time, on old, new and unknown devices. An LLM may improve Molt with an export.
- Windows 11, Android and Linux are equal parts of the first release. Fedora is the distribution he uses.
- Setup and signing steps are exact: which page, which button, what to see afterwards. "Download and install ADB" is not a step.
- The look is dense, colorful, fluid and serious. Liquid glass is used where it helps (window.md). Nothing is stretched or cramped on any screen.
- The four logos stay as they are. About says "by Vince Retutal", and the license is small.
- Developer options are on during the use and off afterwards. Both apps say so.
- Protection is as loose as it is safe. A lock needs a reason: start, unlock, screen, calls or ADB. He may lift a lock that is only a guess. He decides per app between silence, limit, suspend, turn off and uninstall.
- All features of otweak, OriginOS Toolkit and SolCube, in own code, and the installation of the original apps. Molt downloads apps by itself, without a browser.
- The app lists of all projects that he named are sources of the library, besides being references for features.
- The library should be complete. Exports may name the apps that he installed, and entries about such apps are welcome. His list itself stays private.
- His lists and exports add to the first prompts and the other projects. They do not replace them.
- Maximum function and no known fault come before a short test time. Tests that would only repeat an unchanged result can be left out.
- He forgets details between sessions. Repeat all steps for signing, trying and publishing in full when a release is ready, with the exact places.
- Work goes in stages, with a commit and a push for each stage.
- He decides what is deleted. Name each file, branch or build with the reason, and wait for his answer. A question such as "is there something to delete?" asks for the list.
- He decides when something is released, and he signs and publishes himself.
- When he asks what a step means, he needs the exact file names and folders, and what each folder contains.
- Every file is documented with its purpose, and there are no dead files. The project has to make sense to an LLM that sees it for the first time.
- Texts about Molt sound professional and are true. They describe the product and avoid slang such as "debloater" at the start.
- Every message, page and comment is plain and exact. No slogans, no dashes as pauses, no "not X but Y", no praise.

| Device | Version | State |
| --- | --- | --- |
| OnePlus Pad Pro, green | China, ColorOS 17 | tested from Windows and Fedora. "Disable system optimization" is on since 2026-12-30 |
| vivo X100s Pro | China, OriginOS 7 | tested |
| Xiaomi 13 | global, HyperOS 3 | tested |
| vivo X300 Ultra, white | China, OriginOS 7 | not at hand |
| Xiaomi 14, black | China | not at hand |
| Redmi K70 Pro, black | China | not at hand |

The look and the signing come from Resolvent, his Windows app in the repository `kapoyhimousername/resolvent-win`. He uses Windows 11 and a ThinkBook with Fedora 44. He has not reported a test of the Android app on a real device yet. The first version came from another LLM under the name cndebloat, see [archive/README.md](../archive/README.md).

## Finish a piece of work

1. The checks pass.
2. The tracker, and where it applies the changelog, decisions, fixes and the manual, change in the same commit.
3. A feature counts as final only when the repository describes it. A program with a memory of its own stores a short note there too, with the name of the document. The repository stays the source, and the memory only points to it.
