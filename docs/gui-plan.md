# GUI plan

The window is not built. The owner reviewed the first mockup on 2026-12-30 and asked for changes. The second one waits for his approval.

## Mockup

`design/mockup/Main.dc.html` is the clickable mockup, second version of 2026-12-30. `build.py` joins it from `style.css`, `markup.html` and `logic.js`. `preview.py` renders one screen as a picture. It is a Design artifact on the owner's Claude account with the title "Molt app mockup". Its data is an example. The pictures are uploads of that artifact and are not in the repository, see [device-pictures.md](device-pictures.md).

The mockup replaces the older text below where they differ.

## Principles

- Every command has a place in the window. No step needs a terminal.
- ADB and downloads run hidden. The window shows the current step, a progress value and the result. A details panel shows the commands.
- Nothing changes on the device before a review page with the full list and a confirm button.
- Undo is visible on every screen that shows a change.

## Screens

| Screen | Content |
| --- | --- |
| Start | Connected device, ROM, state after the last update, next useful action |
| Setup | Wizard, below. Opens by itself until everything is green |
| Apps | Search, filters (brand, risk, state), a table with icons, plain text and risk. Levels Minimal and Recommended |
| Plan | What will change, what the ROM is expected to refuse, what comes instead |
| Run | Live list with one line per item, restart, unlock request, checks |
| Report | Measured values before and after, refused items with the manual way |
| Repair | Drift after an update: undone, new and removed apps |
| Tweaks | Settings with probe, journal and undo |
| Undo | Runs, single apps and settings |
| Devices | Several devices with their own states and names |
| Help | The reference documents inside the app |

## Setup wizard

| Step | Automatic check | What the user does |
| --- | --- | --- |
| 1. ADB | Version, checksum, newest stable release | Accepts Google's license, then one button downloads and tests it |
| 2. Cable or Wi-Fi | Device visible in `adb devices` or `adb mdns services` | Data cable and File transfer, or the same Wi-Fi network |
| 3. Developer options | Visible only after authorization | Steps with the Chinese and English labels for the brand |
| 4. Authorization | State `unauthorized` or `device`, or the result of `adb pair` | Unlocks and taps Allow. On Wi-Fi: types the address and the pairing code |
| 5. ColorOS switch | A probe with one harmless app-op that is set back | Turns 禁止权限监控 or 禁用系统优化 on |
| 6. Owner check | `owners` | See `managed-device.md` |
| 7. Package list | Age of the UAD-ng copy | One button |

After every run, a card asks the user to turn Developer options off. It stays until the user closes it. Features that need Developer options permanently show this before they are turned on.

## Look

| Part | Rule |
| --- | --- |
| Typeface | Google Sans Flex (OFL) for everything, one family with optical sizes. Google Sans Code only in the log. The PC app ships both files |
| Window color | The background takes a tint from the color of the connected device. A green tablet gives a green-grey window, a white phone a cool grey one |
| Place of the device | Always on the right. Apps, Review, Repair and Undo share one panel with a drawing of the device's screen. The list on the left changes, the panel stays |
| Main button | Always at the lower right of that panel: Review, then Apply, or Repair. In a window below 1060 px the panel becomes a bar at the bottom |
| App icons | The icon of an app that is off, limited or silent peels at its corner like the logo, in the list and on the drawn screen |
| Surfaces | Rows lie on one plain surface per group. No frames around frames, no outlined cards |
| Row height | 40 px in a wide window with name and description on one line, 50 px in a narrow one with two lines |
| Colors | Blue `#2451B4` turn off and limit, and the main button. Green `#1F824A` silent, connected and done. Orange `#E25624` uninstall and warnings. A state always has a word besides its color |
| Text | A sentence starts on its own line and is not broken inside a wide window. A line says what is or what a control does |

### States

A switch shows what is on the device, never only what Molt did. `snapshot` reads it.

| State | Row | Switch |
| --- | --- | --- |
| Not changed | On | off |
| Selected | Will turn off, Will be limited, Will be silenced, Will be uninstalled | on |
| Already changed | Off, Limited, Silent. The details name Molt with the date, or "changed outside Molt" | on |
| Already changed, switch moved back | Will turn on again | off |
| Brought back by an update | On. The details say so, and Repair lists it | off |
| Does not apply | Not installed, or Only on vivo | grey, locked |

### Connection

The device tile at the upper left shows the picture, the name, the ROM and one of these states: Connected, Connected by Wi-Fi, Not authorized, Offline, Not connected. A press on the tile opens the choice between cable and Wi-Fi. Without a connection the picture turns grey, and only Device and Setup open.

### Setup lock

Setup has five steps and is stored for each device. Apps, Tweaks, Repair and Undo stay locked until the last step is done for the connected device. The core enforces the same rule (`require_setup`). `restore` and the rollback files are never locked.

### Log

The panel at the bottom shows every adb command and its answer while it runs, in the format of `adb logcat -v threadtime`. The second tab shows the log of the device. A selected line gets the button **Search the web for this line**. The core writes the same lines to `logs/adb.log` in the workspace, without serial number, address, pairing code, names and e-mail addresses.

### Rules from the mockup

| Part | Rule |
| --- | --- |
| Contrast | Body text 7:1 or more, small labels 4.5:1 or more, measured on every surface in both themes |
| Names of controls | Bold, in the color of the control, on a light tint with a rim. A press scrolls to the control, and the control answers with one pulse |
| Large selection moves | A spring of 0.36 s with bounce 0.15. The thumb stretches while it moves and settles |
| Small switches | A spring of 0.38 s with bounce 0.32 |
| One choice that changes many rows | The rows follow with 34 ms between them and at most 300 ms in total. Counter, sliders and button text change in the same moment |
| Theme switch | All colors fade together in 0.42 s. The sun turns into the moon |
| Done items | They peel off to the right and the list closes the gap |
| Interruption | A new press starts from the current position. No animation blocks a press |
| Reduced motion | Every animation is off, and every state is reached at once |
| Qt | `SpringAnimation` or `NumberAnimation` with a custom curve on `x`, `scale` and `opacity` only. No blur over moving content |


## Logo files

[icons.md](icons.md) names the place of each of the four logos.

`python tools/make_icons.py` rebuilds every size. A stable taskbar icon needs three things, as in Resolvent: the icon inside the exe, a fixed AppUserModelID set before the first window, and the same id on the Start menu shortcut.
