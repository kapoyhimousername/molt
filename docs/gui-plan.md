# GUI plan

The window is not built. The owner approves the mockup before work on it starts.

## Mockup

`design/mockup/Main.dc.html` is the source of the clickable mockup, dated 2026-12-30. It is a Design artifact on the owner's Claude account with the title "Molt app mockup". Its data is an example. The pictures are uploads of that artifact and are not in the repository, see [device-pictures.md](device-pictures.md).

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
| 2. Cable | Device visible in `adb devices` | Data cable, File transfer. A picture per brand |
| 3. Developer options | Visible only after authorization | Steps with the Chinese and English labels for the brand |
| 4. Authorization | State `unauthorized` or `device` | Unlocks and taps Allow |
| 5. ColorOS switch | A probe with one harmless app-op that is set back | Turns 禁止权限监控 or 禁用系统优化 on |
| 6. Owner check | `owners` | See `managed-device.md` |
| 7. Package list | Age of the UAD-ng copy | One button |

After every run, a card asks the user to turn Developer options off. It stays until the user closes it. Features that need Developer options permanently show this before they are turned on.

## Look

- Base: Resolvent's shell, title bar, light and dark theme, tips and keyboard use.
- Denser: smaller row height in tables, two columns from 1100 px, details in a side panel.
- More color: the logo gives the main colors. Each section has its own color for its marks, its header light and its progress ring.

| Color | From the logo | Use |
| --- | --- | --- |
| Blue `#2451B4` | first slider | apps and plan |
| Green `#1F824A` | second slider | done, healthy, undo |
| Orange `#E25624` | third slider | changes, warnings, the main action |
| Cream `#F2EEE8` | peeled corner | light surfaces |
| Charcoal `#1D1F20` | body | dark surfaces |

- Motion: the logo's peel is the theme. A finished item peels away from the list. Switches slide like the logo's sliders. The run screen moves the three sliders with its real progress. Motion follows the system setting for reduced motion.
- Every state has text or a shape besides its color.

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
