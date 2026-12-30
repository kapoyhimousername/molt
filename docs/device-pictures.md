# Device pictures

The window shows a picture of the connected device. The owner decided on 2026-12-30 that the pictures are part of the repository, and that the repository stays private for that reason (decision 31). The makers own these pictures. They are not under the GPL, and they must be removed, together with the history that holds them, before the repository becomes public.

## How Molt gets a picture (task G8)

1. The model code selects the entry in `src/molt/data/device_pictures.json`. Only the exact code counts. They belong to the Chinese versions. The Xiaomi 13 also has the code of its global version, which has the same body.
2. The entry names the file in `src/molt/data/pictures`, the color of the device and the color of the light behind it.
3. Without an entry, Molt shows one of two own drawings, `fallback-phone.webp` or `fallback-tablet.webp` in `src/molt/data/pictures`. Their sources are the SVG files in `tools/device_pictures`.
4. The user can choose the color. ADB does not report it reliably.

## Phone or tablet

`doctor` and `snapshot` decide it in this order (`present.form_factor`):

1. `ro.build.characteristics` contains `tablet`.
2. The short side of the screen has 600 dp or more, calculated from `wm size` and `wm density`. A device with a hinge sensor counts as a phone.

## Sources, checked on 2026-12-30

| Device | Source | Note |
| --- | --- | --- |
| vivo X300 Ultra, green, black and white | `https://cn-exstatic-vivofs.iqoo.com/Br81IMbjh1IEtVmx/product/1782820279212/images/pc/color1.png` to `color3.png` | Straight view, lying on its side. Outline measured at 0.472, the device is 76.81 x 162.98 mm (0.471) |
| vivo X100s Pro, titanium, black and white | `https://wwwstatic.vivo.com.cn/vivoportal/files/resource/product/1736854732621/images/pc/color1.png` to `color3.png` | Turned view |
| OnePlus Pad Pro, khaki green (卡其绿) | JD item 100276712828, path `jfs/t1/207627/39/41969/37865/6673dad3Fa981342b/cc829a69c1d7335b.png` | Picture of the maker in its JD shop |
| Xiaomi 14, black, 23127PN0CC | JD item 100076459074, path `jfs/t1/237972/24/2259/20287/654c6f43F1053f88d/950c048beba81ed2.jpg` | Chinese version |
| Redmi K70 Pro, black (墨羽), 23117RK66C | JD item 100076770437, path `jfs/t1/236715/13/5210/52194/6567ef9aFe0ac53c5/2e796d72151b3362.jpg` | Chinese version |
| OnePlus Pad Pro, space grey | `https://oasis.opstatics.com/content/dam/oasis/page/2024/global/product/rainbow/specgrey.png` | Published for the OnePlus Pad 2, the global version of the same tablet. Transparent already |
| Xiaomi 13, green | the product page of Xiaomi 13 on `mi.com`, folder `mi-com-product/fly-birds/xiaomi-13/pc` | Turned view with water drops |

The address of a JD picture is `https://img14.360buyimg.com/pop/` and the path. The folder `n0` in place of `pop` adds a watermark. Pictures of review sites carry watermarks and are not used.

The device tests confirmed the codes OPD2404, V2324HA and 2211133G. 2211133C, the Chinese Xiaomi 13, comes from [GSMArena](https://www.gsmarena.com/xiaomi_13-12013.php).

## Rules

- The ratio of width and height never changes. The picture is scaled to fit its place.
- A cut follows the measured outline of the device. Automatic background removal left holes in pale colors.
- A thin rim behind the picture separates a black device from the dark theme and a white one from the light theme. A soft shadow lies below it.
- The light behind the device has its own color per model and changes with the theme.

`tools/device_pictures/cut.py` holds the measured outlines.
