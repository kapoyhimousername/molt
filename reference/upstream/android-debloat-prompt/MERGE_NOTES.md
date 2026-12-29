# Sources and merge notes

Source: <https://github.com/beebom-team/android-debloat-prompt> (MIT, see LICENSE in this folder).

| File | Upstream commit | State upstream |
| --- | --- | --- |
| `PROMPT.md` | `31efd6fc371ab5d3ce6c4a865e0c00542314b838` | current file on 2026-12-30 |
| `PROMPT_v2.md` | `1762b50a256d658f0f46288579202677823fa96a` | removed on 2026-12-17 by commit `6913903`, recovered from the history |

Both files are unchanged copies. The merged result is `src/molt/data/assistant/PLANNER_PROMPT.md`.

## What came from which file

| Part | Source |
| --- | --- |
| Groups A1 to A4, partner preloads, "probably yours", keep-for-safety list, dependency rule in both directions | PROMPT.md |
| Review page, risk and level fields, "does / lose / affects", settings and manual tabs | PROMPT_v2.md |
| Disable first for maker packages, evidence labels, ROM limits, plan.json | cndebloat 1.0.1 project instructions |

## Flaws found and changed

| In the sources | In Molt |
| --- | --- |
| Both let the assistant run adb commands itself | The program runs them. The assistant only chooses, so each run behaves the same way |
| Both stop on any Device Owner or Profile Owner | Only an owner of user 0 stops the run, and the app is named. See `docs/managed-device.md` |
| PROMPT.md preselects all of Group A, including uninstalls | Items are selected by level, and system apps are disabled first |
| PROMPT.md taps the screen with `uiautomator` and English labels | No automated taps. Chinese ROMs show other labels, so the review gives the switch names |
| PROMPT_v2.md forbids `pm suspend` | `suspend` stays available as an approved fallback, because ColorOS accepts it for apps that refuse disable |
| PROMPT_v2.md can turn Developer options off through `settings put` | The user turns them off. Molt shows the reminder |
| PROMPT_v2.md loads a web font | The template has no network access |
| Restrict items use the ids B1, B2 in v2 and C1, C2 in v1 | C ids only |

## Second comparison, 2026-12-30

Upstream made `PROMPT.md` its only prompt on 2026-12-17 (commit `6913903`: "Keeping one prompt means safety fixes only need to be made once"). The current text is version 2026-12-18.2, and its file is the copy in this folder. Its newest commit `79b2797` changes the README only.

Every package and rule of `PROMPT.md` was compared with the merged prompt and with the protection rules. Corrections:

| Found | Correction |
| --- | --- |
| 10 packages of the brand keep lists were not protected (payment protection, Find My Mobile, Samsung Pass, phone managers, caller ID, push) | Added to the rules |
| `com.qualcomm.qti.xrcb` and 22 other name patterns for SIM, Wi-Fi calling, payment, color, touch and mainline parts were not protected | Added to the rules |
| Three lock-screen feeds were blocked by our own word rules: `com.glance.lockscreenM`, `com.mfashiongallery.emag`, `com.miui.android.fashiongallery` | Allowed by name |
| The exception `com.samsung.android.service.pentastic` was missing | Added |
| The merged list of ad services was shorter | Completed, and part of the catalog |
| ColorOS puts apps back in the old standby bucket at a restart | `finish` sets approved ones again and names the limit as temporary |
| "Job cancelled" of the compile job was not noticed | `finish` says so |
| The list of checks by hand after the restart was missing | Part of the report |
| Store switches and sponsored tiles were missing | Part of the manual steps |

Kept different on purpose: partner preloads are never selected in advance, because an uninstall deletes their data and `/data/app` does not show who installed an app. Everything in the first table above also stays.

`tests/test_repository.py` checks the keep lists, so a later change cannot drop them.

## Updating

Upstream text never reaches a device by itself. To take over a change, compare the new upstream file with the copy here, edit the merged prompt by hand, replace the copy and record the commit in the table above.
