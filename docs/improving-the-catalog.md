# Improving the catalog

Molt never needs an LLM. New devices, new Android versions and unknown packages work without one: Molt suggests what it recognizes and keeps the rest.

Research makes the suggestions better. It can come from a person or from any LLM, and it is always optional.

## What works without research

| Case | What Molt does |
| --- | --- |
| Known brand, new model | Same catalog, same rules |
| New brand | Name patterns for feeds, the UAD-ng list and the protection rules |
| New Android version | It tries the approved action, reads the result, and uses the strongest change that the ROM accepts |
| No internet | The package list that ships with Molt |
| Unknown package | Never suggested. The user can keep it, limit it or turn it off, see below |

## Unknown apps

`unknown` lists the apps of the last snapshot that no source describes. Each one has an id such as U3.

| Action | Command | Limit |
| --- | --- | --- |
| Keep | nothing to do | |
| Limit in the background | `plan --limit U1,U2` | |
| Turn off | `plan --turn-off U3` | one system app per run |

The review page has the same three choices. Molt never uninstalls an unknown app, and it writes the undo line first, as for every change.

These unknown apps have no action, because a device may not start without them: apps with the identity of the system (`android.uid.*` or a user id below 10000), apps that the system keeps running (`PERSISTENT`), overlays and modules.

## Ask an LLM about unknown apps

1. Run `unknown --copy`. The prompt is on the clipboard and in `unknown_prompt.txt` of the run. It names the model, the Android version and up to 40 packages. It leaves out the apps that the user installed.
2. Paste the prompt into any LLM that can search the web. Copy its whole answer.
3. Run `unknown --paste`, or save the answer and run `unknown --add-answer FILE`.
4. Run `plan` again.

| Answer | Result |
| --- | --- |
| Safe, with a known kind and a source | The app is offered in the review with its description. It is never selected in advance |
| Not sure, or no source | The app gets a description and stays an unknown app |
| Not safe, or a system part | The app gets a description and is locked |
| A package that was not asked, or a protected one | Skipped, with a message |

The library grows with every answer. It is `config/catalog_user.json`, and an update of Molt does not touch it.

## Add a full catalog file

This way sets every field of an entry, also the level.

1. Run `snapshot` and `plan`. The folder of the run then holds `unknown_packages.json`. It has the model, the build and the package names. It has no serial number and no account.
2. Give this file to an LLM with the prompt below, or research the packages yourself.
3. Save the answer as `new.json` and run:
   ```powershell
   py -3 molt-cli.py catalog --add-file new.json
   ```
   Molt checks the file and names each problem. Entries that touch protected packages are left out.
4. Run `plan` again. The new entries are part of the review.

The entries are stored in `config/catalog_user.json`. An update of Molt does not touch them. Entries that proved right on a device can move into `src/molt/data/catalog.json` for everyone.

## Work with an export

A user sends a ZIP file from **Help**, **Tools**, **Export for an AI**, or from the command `share`. It holds what Molt read from the devices (all apps, settings, refusals, runs) and what other LLMs answered before. Each part names the version of Molt that wrote it.

1. Unpack the ZIP outside of the repository and read its `START_HERE.md`.
2. Compare it with the present source code. This prints only what is still unknown here:
   ```
   python tools/read_export.py "Molt export 2026-12-30.zip" --write ../work
   ```
3. Research the packages of `new_apps.csv`, 20 to 40 at a time, with the rules in [research/brief.md](research/brief.md). `answers.json` holds what is known already.
4. Add the entries to `src/molt/data/catalog.json` with `tools/merge_research.py`. An entry that was tested on the device gets `proven-cn` and the build of the ROM as evidence.
5. A wrong lock: change `src/molt/data/protect_rules.json` or the `tier` of the entry, with the proof in the commit message. A user can lift only a lock that is a guess, for his own device. `rules.json` in the export shows which ones he lifted, and `runs.json` what happened then.
6. A new refusal: add it to `src/molt/data/roms.json` with the device, the build and the date, and add the fact to [devices.md](devices.md).
7. Read `devices/<id>/tests`. `refusals` shows for each app whether this ROM lets Molt turn it off, `ways` which way to uninstall works, and `restart` what survives.
8. Do the same for each folder under `imported`.
9. Correct `KNOWLEDGE_PACKAGES.md` and `PLANNER_PROMPT.md` in `src/molt/data/assistant` when a result differs from them.
10. Run the checks of [testing.md](testing.md), update the tracker and the changelog.

Never commit the export or the list of apps with `own` = yes. An entry about such an app may go into the catalog when it describes the app for everybody and names a source that was opened. `tools/third_party_apps.txt` and `tools/look_up_apps.py` do this with Google Play.

## Limits for every import

- The protection rules win.
- An unverified entry is never selected in advance.
- A downloaded app is never selected in advance, because an uninstall deletes its data.
- An import changes nothing on a device. The review, the dry run and the undo lines stay as they are.

## Prompt for the research

```text
Research the Android packages in the attached unknown_packages.json for exactly this brand, ROM and Android version. Use sources: UAD-ng, vendor pages, ROM communities (also in Chinese), and repositories with device tests. Do not guess. Leave a package out when no source explains it.

Answer with one JSON object only:
{"schema": "molt-catalog/1", "entries": [
  {"match": "com.example.app", "name": "short everyday name", "group": "A1|A2|A4|R|V|E|C", "action": "disable|uninstall|mute|bg_restrict", "level": 0, "risk": "safe|use|data",
   "does": "one short sentence", "lose": "one short sentence", "evidence": "proven-cn|proven-global|unverified", "source": "link or name of the source"}]}

Groups: A1 lock-screen feeds, A2 ads and promotions, A4 app stores (action mute), R safe leftovers, V features some people use, E risky, C keep but limit in the background.
level: 1 for A1, A2 and A4, 2 for R, and 0 for everything else. Use 1 or 2 only with risk "safe" and evidence that names a test on a real device.
risk: "data" when an uninstall deletes the app for good.
Never include parts for calls, SIM, Wi-Fi, Bluetooth, camera, gallery, keyboard, lock screen, updates, payment, power or heat control.
```
