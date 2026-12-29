# Improving the catalog

Molt never needs an LLM. New devices, new Android versions and unknown packages work without one: Molt suggests what it recognizes and keeps the rest.

Research makes the suggestions better. It can come from a person or from any LLM, and it is always optional.

## What works without research

| Case | What Molt does |
| --- | --- |
| Known brand, new model | Same catalog, same rules |
| New brand | Name patterns for feeds, the UAD-ng list and the protection rules |
| New Android version | It tries the approved action, reads the result, and uses the next allowed limit when the ROM refuses |
| No internet | The package list that ships with Molt |
| Unknown package | Kept, and listed in `unknown_packages.json` of the run |

## Add researched packages

1. Run `snapshot` and `plan`. The folder of the run then holds `unknown_packages.json`. It has the model, the build and the package names. It has no serial number and no account.
2. Give this file to an LLM with the prompt below, or research the packages yourself.
3. Save the answer as `new.json` and run:
   ```powershell
   py -3 molt-cli.py catalog --add-file new.json
   ```
   Molt checks the file and names each problem. Entries that touch protected packages are left out.
4. Run `plan` again. The new entries are part of the review.

The entries are stored in `config/catalog_user.json`. An update of Molt does not touch them. Entries that proved right on a device can move into `src/molt/data/catalog.json` for everyone.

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
