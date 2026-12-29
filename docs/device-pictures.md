# Device pictures

The window shows a picture of the connected device. The makers own these pictures, so the repository holds their addresses and the recipe, and no picture.

## How Molt gets a picture (task G8)

1. The model code selects the entry below.
2. Molt downloads the picture from the maker once, cuts it out and keeps it in the user folder.
3. Without a network or an entry, Molt draws a plain device with the right proportions. The screen size comes from `wm size`.
4. The user can choose the color. ADB does not report it reliably.

## Sources, checked on 2026-12-30

| Device | Source | Note |
| --- | --- | --- |
| vivo X300 Ultra, green, black and white | `https://cn-exstatic-vivofs.iqoo.com/Br81IMbjh1IEtVmx/product/1782820279212/images/pc/color1.png` to `color3.png` | Straight view, lying on its side. Outline measured at 0.472, the device is 76.81 x 162.98 mm (0.471) |
| vivo X100s Pro, titanium, black and white | `https://wwwstatic.vivo.com.cn/vivoportal/files/resource/product/1736854732621/images/pc/color1.png` to `color3.png` | Turned view |
| OnePlus Pad Pro | `https://oasis.opstatics.com/content/dam/oasis/page/2024/global/product/rainbow/specgrey.png` | Published for the OnePlus Pad 2, the global version of the same tablet. Transparent already |
| Xiaomi 13, green | the product page of Xiaomi 13 on `mi.com`, folder `mi-com-product/fly-birds/xiaomi-13/pc` | Turned view with water drops |

Pictures of review sites carry watermarks and are not used.

## Rules

- The ratio of width and height never changes. The picture is scaled to fit its place.
- A cut follows the measured outline of the device. Automatic background removal left holes in pale colors.
- A thin rim behind the picture separates a black device from the dark theme and a white one from the light theme. A soft shadow lies below it.
- The light behind the device has its own color per model and changes with the theme.

`tools/device_pictures/cut.py` holds the measured outlines.
