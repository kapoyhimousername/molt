# Icons and logos

`python tools/make_icons.py` builds every icon from four files in `assets/brand/source` and prints the measured contrast. Then `make_android_icons.py` and `make_installer_images.py` in the same folder make the launcher icon and the pictures of the installer.

## The four logos and where each is used

| Logo | In files | In the apps |
| --- | --- | --- |
| `Molt_square_simple` | `Molt.ico` up to 48 px (taskbar, title bar, Start list), Linux menu | Messages at the lower edge, tab icon of the review page |
| `Molt_square_detailed` | `Molt.ico` from 60 px, README | Icon of the window from 60 px, small picture of the installer |
| `Molt_simple` | `Molt-phone.ico` up to 48 px | Icon of `Molt-device-test.exe` in small sizes |
| `Molt_detailed` | `Molt-phone.ico` from 60 px, launcher icon for Android | Loading screen, sidebar, About, Setup, Device without a connection, review page, side picture of the installer |

Rule: the square one goes where the frame is square, and the phone goes where height is free or a device is meant. The simple one goes below 60 px, and the detailed one from 60 px.

## Why the small icons have a rim

The body is `#1D1F20`. The dark taskbar of Windows is about `#202020`. Their contrast is 1.0 to 1, so only the sliders and the cream corner stayed visible.

| Question | Finding | Result |
| --- | --- | --- |
| How much contrast? | Microsoft asks that at least half of an icon reaches 3.0:1 on the light and the dark theme ([source](https://learn.microsoft.com/windows/apps/design/iconography/app-icon-design)). WCAG 1.4.11 uses the same 3:1 for graphics ([source](https://www.w3.org/WAI/WCAG22/Techniques/general/G207)) | 3:1 is the target |
| Which color? | Only greys from about `#6B6B6B` to `#8C8C8C` reach 3:1 against `#202020` and `#F3F3F3` | `#8A9096` at the top, `#747A80` at the bottom. A white rim was tested and rejected, because it fails on the light taskbar |
| How wide? | One pixel is the smallest line without blur. Two take 25% of a 16 px icon | 1 px up to 48 px, 1.5 px up to 96 px |
| Where? | The cream corner has enough contrast by itself. A full ring looks like a sticker | The rim fades out at the corner, so the peel stays the brightest edge |
| Which light? | Microsoft describes ambient light from the top left. The detailed logo has the same light on its edge | The rim is lighter at the top |
| Large sizes? | The detailed logo has its own bevel, and the picture is large enough | No rim from 256 px |

Perception: a closed outline separates figure and ground, and people recognize a small icon by its silhouette and color blocks before its details. This is general design knowledge. No study was read for it here.

## Measured

Share of the outline pixels of `Molt.ico` that reach 3:1:

| Size | Dark taskbar before | Dark taskbar now | Light taskbar now |
| --- | --- | --- | --- |
| 16 px | 21% | 100% | 73% |
| 24 px | 23% | 98% | 50% |
| 32 px | 23% | 100% | 56% |
| 48 px | 23% | 98% | 31% |

On the light taskbar the half-transparent rim pixels count as misses. The dark body directly behind them has a contrast above 10 to 1, so the shape stays clear.

## Sizes

Windows 11 shows the taskbar icon at 24, 30, 36, 48, 60, 72 or 96 px, depending on the scaling, and the title bar icon at 16 to 64 px. It takes an exact size first and otherwise scales a larger one down ([source](https://learn.microsoft.com/en-us/windows/apps/design/iconography/app-icon-construction)). `Molt.ico` holds all of these: 16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96 and 256 px. `assets/icons/png` has both logos in all of these sizes and in 512 and 1024 px as single PNG files. The window has its own ten in `src/molt/data/brand/app`.
