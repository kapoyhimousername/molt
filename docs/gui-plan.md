# GUI plan

Nothing here is built. The owner approves a mockup before work on the window starts.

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

## Logo files

| Place | File |
| --- | --- |
| Taskbar, Start menu, window, installer | `assets/icons/Molt.ico` (square, simple up to 48 px) |
| Lists and small places in the window | `assets/icons/png/square-<N>.png` |
| Start page, about page, installer picture | `assets/brand/source/Molt_detailed.png`, scaled |
| Tall narrow places | `assets/icons/Molt-phone.ico`, `phone-<N>.png` |

`python tools/make_icons.py` rebuilds every size. A stable taskbar icon needs three things, as in Resolvent: the icon inside the exe, a fixed AppUserModelID set before the first window, and the same id on the Start menu shortcut.
