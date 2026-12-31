# The window

Rules for the look and the behavior of the Windows app and the Android app. The mockup in `design/mockup` was approved on 2026-12-30. Where the window differs, the window counts.

| Part | Place |
| --- | --- |
| Pages and parts of the Windows app | `src/molt/gui/qml`, with the light effects in `qml/shaders` |
| State and texts | `qml/parts/Store.qml` |
| Colors and sizes | `qml/parts/Theme.qml`, springs in `Motion.qml` |
| The same for Android | `android/app/src/main/kotlin/com/vinceretutal/molt/ui`: `Look.kt`, `Glass.kt`, `Pane.kt`, `Kit.kt`, `Window.kt`, `Pages.kt`, `HomePage.kt`, `ExtrasPage.kt`, `HelpPage.kt` |

`python -m molt.gui.app --demo` opens the window with a simulated tablet. `--layout-check` measures every page in several hundred combinations of size, scaling, theme and text size, and `--ui-test` clicks through a whole run. `tools/android_pictures/run.sh` draws the pages of the Android app.

## Principles

- Every command has a place in the window. No step needs a terminal.
- ADB and downloads run hidden. The window shows the current step, a progress value and the result. A details panel shows the commands.
- Nothing changes on the device before a review page with the full list and a confirm button.
- Undo is visible on every screen that shows a change.

## Screens

| Screen | Content |
| --- | --- |
| Splash | The logo, then the checks of program files, ADB and device. The window behind it is blurred. It stays for at least 3 seconds after the first picture, also when the start is faster or motion is off |
| Introduction | Three steps on top of Home at the first start: what Molt does, ADB, the device. On a PC without ADB it shows the license and installs ADB inside. A press beside it does not close it |
| Home | Opens at every start. A greeting, the next step with one button, and an arrow with a short text for each entry of the menu. The arrows end at the entries when the window has the room, otherwise the lines are a list |
| Device | Picture, state, last run, next useful action |
| Setup | Which devices work, until the setup is done: above the steps without a device, below them with one. Exact steps per brand from `data/setup.json`. The other pages open after the last step. **Home** and **Help** are always open, and **Get apps** too in the Android app, because Android can install an app without ADB |
| Apps | Search, levels with a line that says what each one selects, a row per app with its real icon. Details with all actions, and the line **On this ROM** when the ROM refuses one. Without data, the page offers **Check for bloat** |
| Review | Every change, progress and result. **Done in another way** lists what the ROM refused and what Molt did in its place |
| Repair | What an update brought back, and new apps |
| Undo | Runs and single apps |
| Tweaks | Settings of the device, sets of tweaks, apps by other developers |
| Get apps | Apps by other developers and free replacements, with **Install** and **Update** |
| Extras (Android) | What needs a program that runs all the time |
| Help | The manual, opened at the chapter for the page, and tools: export for an AI, saved state, Molt on the device, adb in every terminal |
| About | Version, colors, motion or glass, the helper for Android 17. A sheet on the PC. On Android a page: in the menu of a wide window, and otherwise beside **Manual** and **Tools** |
| Log | Every adb command, and the log of the device |

## Look

| Part | Rule |
| --- | --- |
| Typeface | Google Sans Flex (OFL) for everything, one family with optical sizes. Google Sans Code only in the log. Both apps ship the files |
| Window color | The background takes a tint from the color of the connected device. A green tablet gives a green-grey window, a white phone a cool grey one |
| Place of the device | Always on the right. Apps, Review, Repair and Undo share one panel with a drawing of the device's screen. The list on the left changes, the panel stays |
| Main button | Always at the lower right of that panel: Review, then Apply, or Repair. In a window below 1060 px the panel becomes a floating bar of glass at the bottom |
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
| Already changed | Off, Suspended, Limited, Silent. The details name Molt with the date, or "changed outside Molt" | on |
| Already changed, switch moved back | Will turn on again | off |
| Brought back by an update | On. The details say so, and Repair lists it | off |
| Does not apply | Not installed, or Only on vivo | grey, locked |

### Connection

The device tile at the upper left shows the picture, the name, the ROM and one of these states: Connected, Connected by Wi-Fi, Not authorized, Offline, Not connected. A press on the tile opens the choice between cable and Wi-Fi. Without a connection the picture turns grey, and only Device and Setup open.

### Setup lock

Setup has the steps that the brand needs and is stored for each device. Apps, Tweaks, Repair and Undo stay locked until the last step is done for the connected device. The core enforces the same rule (`require_setup`). `restore` and the rollback files are never locked.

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
| Qt | `SpringAnimation` or `NumberAnimation` with a custom curve on `x`, `scale` and `opacity` only. A blur over moving content only in a small pane, at half the resolution |


## Glass

| Material | Where | Why |
| --- | --- | --- |
| Clear: 56 to 62% color over a light blur | The message at the lower edge, the pill with the number of changes | Few bold words, on the screen for a short time or in one place |
| Frosted: 66 to 90% color over a blur | The bar at the bottom, the header over the list of apps, menus, sheets, the loading screen | Several words, and content moves below |
| Solid | Rows, panels, text, buttons inside a page, the side navigation | People read there. Nothing lies below that would be worth seeing |

- Glass shows the real content below it, bends it at the edge and splits its colors slightly. It is never a grey layer with a border.
- A pane of glass never lies on another pane of the same page.
- Text on glass keeps a contrast of 4.5:1 in both themes, over light and dark content.
- Without a graphics card, with less motion, in the battery saver of Windows, on Android 11 and with **Solid** in About, a pane is a solid surface.

The reason for these limits: Apple asks for glass in the layer of controls only and for the frosted form when there is more text ([guidelines](https://developer.apple.com/design/human-interface-guidelines/materials)), and the Nielsen Norman Group found controls and text on clear glass hard to see ([article](https://www.nngroup.com/articles/liquid-glass/)).

| | Windows and Fedora | Android |
| --- | --- | --- |
| Pane | `qml/parts/GlassPane.qml`, `qml/shaders/pane.frag` | `ui/Pane.kt` |
| Light that follows the finger | `Glass.qml`, `glass.frag` | `ui/Glass.kt` |

After a change of a `.frag` file, run `python tools/build_shaders.py` and commit the `.qsb` files.

## Forms

The size of the window decides, and never the kind of device.

| Android app | Form |
| --- | --- |
| Narrower than 600 dp | Bar at the bottom. The page scrolls under it |
| 600 to 999 dp, such as an open foldable or a tablet that stands | Small rail with words |
| Lower than 480 dp, such as a phone on its side | Small rail without words |
| 1000 dp and more | Rail with words |
| Page of 860 dp and more | The details of an app stand beside the list |
| Page of 760 dp and more | Two columns in Tweaks |

Text columns get no wider than 720 to 760 dp. The app does not start again when the device turns, folds or enters split screen.

The window on the PC has a side panel from 1060 px and a floating bar below that. The layout check covers 16:9, 16:10, 3:2, 5:4, 21:9, 32:9 and portrait screens with their Snap layouts.

### Small windows and large text

These rules hold on all three systems. The layout checks fail when a page breaks one.

- No text is cut or shortened with dots, and no word breaks in the middle. A text wraps, and its row grows. Three exceptions: the last line of the log, the description in a row of the app list on Android with normal letters (its details show all of it), and names of packages, files, addresses and compounds with a hyphen, which may break.
- Words and a control stand side by side only with room for both. Otherwise the control goes below the words: `Split`, `Searched` and `tight` in `ui/Kit.kt`, `slim`, `stacked` and `Flow` in the QML files. Measure the room in letters: `Theme.px(...)` on the PC, `tight(...)` on Android.
- A button in a `Flow` is never wider than the page. Its text wraps.
- On the PC, the text size of Windows (up to 225%) applies as far as the window has room for 340 x 240 at normal size (decision 67). On Android, the menu, the keys and large titles grow less than the text (`held`).
- The end of each page can be scrolled above the bar that floats over it.
- Something that opens over the page, such as a sheet or a message, measures its own width and not that of the page behind it.
- In Setup of the Android app, the steps come before **Devices that work**, because the list pushed **Start pairing** under the bar of a small phone.

| Check | What it measures |
| --- | --- |
| `--layout-check` | All pages with everything open, sheets, states and the guide of every brand, at the windows of common screens and Snap layouts, with text sizes of 100, 125, 150, 200 and 225%. It also measures what lies below the edge of the window. `QT_SCALE_FACTOR` adds the scaling of the screen |
| `tools/android_pictures/run.sh --check` | 52 pages, sheets and states in 22 windows from 320 x 480 to a large tablet, each with 6 text sizes from 85 to 200% |

## Logo files

[icons.md](icons.md) names the place of each of the four logos.

`python tools/make_icons.py` rebuilds every size. A stable taskbar icon needs three things, as in Resolvent: the icon inside the exe, a fixed AppUserModelID set before the first window, and the same id on the Start menu shortcut.
