"""
Builds every Molt icon from the four logo files in assets/brand/source.

    python tools/make_icons.py

Input (each a transparent square PNG, 2048 x 2048):
    Molt_square_simple.png, Molt_square_detailed.png, Molt_simple.png, Molt_detailed.png

Output:
    assets/icons/Molt.ico              app, taskbar, Start menu, installer: the square logo
    assets/icons/Molt-phone.ico        the phone-shaped logo, for places that have room for a tall mark
    assets/icons/png/square-256.png    README
    assets/icons/png/square-1024.png   source of tools/make_installer_images.py
    assets/icons/png/phone-1024.png    source of tools/make_android_icons.py
    assets/brand/icon-preview.png      every size on light and dark backgrounds, for a visual check
    src/molt/data/brand/app/molt-<N>.png   the icon of the window and of the Linux menu
    src/molt/data/brand/square-simple.png, phone-detailed.png   the logos inside the window and the review page

Sizes up to 48 px use the simple logo and larger ones the detailed logo, because grooves, screws and the
speaker mesh blur below 60 px. Sizes up to 64 px also get a light sharpening. Sizes up to 96 px get a thin grey
rim, so the dark body stays visible on a dark taskbar. docs/icons.md has the reasons. The code comes from
make_resolvent_ico.py of Resolvent, by the same owner.

Needs: python -m pip install pillow numpy
"""

import io
import struct
import sys
from collections import deque
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
except ImportError:
    sys.exit("Missing packages. Run:  py -m pip install --upgrade pillow numpy")

# Every size that Windows 11 asks for at 100 to 400% scaling, so it never has to scale the taskbar icon itself.
ICO_SIZES = [16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96, 256]
EXTRA_PNG_SIZES = [512, 1024]
# Only these are written as PNG. Every other size is inside the .ico files, and a copy that nothing reads would be a dead file.
KEPT_PNG = {"square": (256, 1024), "phone": (1024,)}
WINDOW_SIZES = [16, 20, 24, 32, 40, 48, 64, 96, 256, 512]     # gui/app.py loads the folder, and the Fedora package names most of them
SIMPLE_UP_TO = 48
ROOT = Path(__file__).resolve().parent.parent
ALPHA_VISIBLE = 10          # alpha above this counts as visible artwork when trimming

# Per-size tuning: (trim margin in px, unsharp radius, unsharp percent, contrast, saturation, alpha floor, alpha ceiling)
TUNING = {
    16:  (0, 0.50, 120, 1.10, 1.10, 28, 228),
    20:  (0, 0.55, 110, 1.08, 1.08, 26, 230),
    24:  (0, 0.60, 100, 1.08, 1.08, 24, 232),
    30:  (0, 0.68,  85, 1.06, 1.06, 21, 235),
    32:  (0, 0.70,  80, 1.06, 1.06, 20, 236),
    36:  (1, 0.75,  70, 1.05, 1.05, 17, 240),
    40:  (1, 0.80,  60, 1.04, 1.04, 14, 245),
    48:  (1, 0.80,  50, 1.03, 1.03, 12, 248),
    60:  (1, 0.88,  42, 1.02, 1.02, 10, 250),
    64:  (1, 0.90,  40, 1.02, 1.02, 10, 250),
}
LARGE = (None, 0.0, 0, 1.0, 1.0, 0, 255)   # 96 px and up: plain high-quality downscale, 2% margin


def fail(msg):
    sys.exit("ERROR: " + msg)


def load_master(path: Path) -> Image.Image:
    if not path.is_file():
        fail(f"file not found: {path}")
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:
        fail(f"cannot open {path.name} as an image ({e})")
    if im.format != "PNG":
        print(f"WARNING: {path.name} is {im.format}, not PNG. Continuing.")
    w, h = im.size
    if w != h:
        fail(f"the master must be square, but it is {w} x {h}")
    if w < 256:
        fail(f"the master is {w} x {h}. It must be at least 256 x 256 (2048 x 2048 recommended)")
    if w != 2048:
        print(f"NOTE: the master is {w} x {h}. 2048 x 2048 is recommended, continuing anyway.")
    im = im.convert("RGBA")
    a = np.asarray(im)[:, :, 3]
    if a.min() == 255:
        print("WARNING: the master has no transparent pixels. The corners will show its background color.")
    return im


def content_box(im: Image.Image):
    """Square box around the visible artwork, centred, inside the image."""
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.where(a > ALPHA_VISIBLE)
    if len(xs) == 0:
        fail("the master is fully transparent")
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    W = im.size[0]
    side = min(side, W)
    left = int(round(min(max(cx - side / 2, 0), W - side)))
    top = int(round(min(max(cy - side / 2, 0), W - side)))
    return left, top, left + side, top + side


def remove_specks(im: Image.Image) -> Image.Image:
    """Clear everything that is not connected to the artwork, such as stray export pixels in a corner."""
    arr = np.asarray(im).copy()
    small = arr[::8, ::8, 3] > ALPHA_VISIBLE
    h, w = small.shape
    keep = np.zeros_like(small)
    start = (h // 2, w // 2)
    if not small[start]:
        fail("the center of the master is transparent")
    keep[start] = True
    todo = deque([start])
    while todo:
        y, x = todo.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < h and 0 <= nx < w and small[ny, nx] and not keep[ny, nx]:
                keep[ny, nx] = True
                todo.append((ny, nx))
    ys, xs = np.where(keep)
    box = np.zeros(arr.shape[:2], bool)
    box[max(ys.min() * 8 - 16, 0):ys.max() * 8 + 24, max(xs.min() * 8 - 16, 0):xs.max() * 8 + 24] = True
    arr[~box] = 0
    return Image.fromarray(arr, "RGBA")


def bleed_color(im: Image.Image) -> Image.Image:
    """Fill fully transparent pixels with nearby color so sharpening never pulls dark fringes in."""
    arr = np.asarray(im).astype(np.float32)
    rgb, a = arr[:, :, :3], arr[:, :, 3:4] / 255.0
    pm = Image.fromarray(np.clip(rgb * a, 0, 255).astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(2))
    aa = Image.fromarray((a[:, :, 0] * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(2))
    pm_a = np.asarray(pm).astype(np.float32)
    aa_a = np.asarray(aa).astype(np.float32)[:, :, None] / 255.0
    bled = np.where(aa_a > 0.001, pm_a / np.maximum(aa_a, 0.001), 0)
    out_rgb = np.where(a > 0, rgb, bled)
    return Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), arr[:, :, 3]]).astype(np.uint8), "RGBA")


def render_size(master: Image.Image, box, size: int) -> Image.Image:
    margin, radius, percent, contrast, saturation, a_floor, a_ceil = TUNING.get(size, LARGE)
    if margin is None:
        margin = round(size * 0.02)
    inner = size - 2 * margin
    art = master.crop(box)
    # Pillow premultiplies alpha internally for RGBA resizes, so edges stay clean.
    art = art.resize((inner, inner), Image.LANCZOS, reducing_gap=3.0)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(art, (margin, margin))
    im = canvas

    if radius > 0 or contrast != 1.0 or saturation != 1.0:
        im = bleed_color(im)
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b))
        if contrast != 1.0:
            rgb = ImageEnhance.Contrast(rgb).enhance(contrast)
        if saturation != 1.0:
            rgb = ImageEnhance.Color(rgb).enhance(saturation)
        if radius > 0:
            rgb = rgb.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=0))
        im = Image.merge("RGBA", (*rgb.split(), a))

    if a_floor > 0 or a_ceil < 255:
        arr = np.asarray(im).copy()
        alpha = arr[:, :, 3].astype(np.float32)
        alpha = np.where(alpha <= a_floor, 0, alpha)
        alpha = np.where(alpha >= a_ceil, 255, alpha)
        arr[:, :, 3] = alpha.astype(np.uint8)
        arr[arr[:, :, 3] == 0, :3] = 0
        im = Image.fromarray(arr, "RGBA")
    return im


def luminance(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def contrast(a, b):
    return (np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05)


# The rim keeps the dark body visible on a dark taskbar. Both greys reach 3:1 against the dark (#202020) and
# the light (#F3F3F3) taskbar, so one icon works in both themes. Lighter greys fail on the light one.
RIM_TOP, RIM_BOTTOM = (0x8A, 0x90, 0x96), (0x74, 0x7A, 0x80)
RIM_UP_TO = 96


def add_rim(im: Image.Image) -> Image.Image:
    """One thin line inside the silhouette, lit from the top. The cream corner needs none and gets none."""
    n, k, pad = im.size[0], 8, 16
    width = 1.0 if n < 60 else 1.5
    big = Image.new("RGBA", (n * k + 2 * pad, n * k + 2 * pad), (0, 0, 0, 0))
    big.paste(im.resize((n * k, n * k), Image.NEAREST if n <= 48 else Image.LANCZOS), (pad, pad))
    arr = np.asarray(big).astype(float)
    solid = Image.fromarray(np.where(arr[:, :, 3] > 127, 255, 0).astype(np.uint8), "L")
    inner = solid
    for _ in range(round(width * k)):
        inner = inner.filter(ImageFilter.MinFilter(3))
    ring = (np.asarray(solid, float) - np.asarray(inner, float)) / 255
    dark = np.clip((0.16 - luminance(arr[:, :, :3])) / 0.06, 0, 1)
    weight = (ring * dark)[:, :, None]
    t = np.linspace(0, 1, big.size[1])[:, None, None]
    color = np.array(RIM_TOP, float) * (1 - t) + np.array(RIM_BOTTOM, float) * t
    rgb = arr[:, :, :3] * (1 - weight) + color * weight
    # Half-transparent edge pixels under the rim become solid enough to carry the line.
    out = Image.fromarray(np.dstack([rgb, arr[:, :, 3]]).clip(0, 255).astype(np.uint8), "RGBA")
    return out.crop((pad, pad, pad + n * k, pad + n * k)).resize((n, n), Image.BOX)


def edge_share(im: Image.Image, background) -> float:
    """Share of the outline pixels that reach 3:1 against the background."""
    arr = np.pad(np.asarray(im).astype(float), ((1, 1), (1, 1), (0, 0)))
    a = arr[:, :, 3:4] / 255
    shown = luminance(arr[:, :, :3] * a + np.array(background, float) * (1 - a))
    solid = a[:, :, 0] > 0.75
    inside = np.zeros_like(solid)
    inside[1:-1, 1:-1] = solid[:-2, 1:-1] & solid[2:, 1:-1] & solid[1:-1, :-2] & solid[1:-1, 2:]
    edge = solid & ~inside
    return float((contrast(shown, luminance(background)) >= 3)[edge].mean())


def bmp_entry(im: Image.Image) -> bytes:
    """32-bit BGRA DIB with AND mask, the classic format every Windows version reads for small sizes."""
    w, h = im.size
    arr = np.asarray(im)
    bgra = arr[:, :, [2, 1, 0, 3]][::-1]            # bottom-up rows, BGRA
    xor = bgra.tobytes()
    row_bytes = ((w + 31) // 32) * 4
    mask_rows = []
    for y in range(h - 1, -1, -1):                   # bottom-up, 1 = transparent
        row = bytearray(row_bytes)
        for x in range(w):
            if arr[y, x, 3] == 0:
                row[x // 8] |= 0x80 >> (x % 8)
        mask_rows.append(bytes(row))
    and_mask = b"".join(mask_rows)
    header = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor) + len(and_mask), 0, 0, 0, 0)
    return header + xor + and_mask


def png_bytes(im: Image.Image) -> bytes:
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def write_ico(path: Path, images: dict):
    sizes = sorted(images)
    blobs = [png_bytes(images[s]) if s >= 256 else bmp_entry(images[s]) for s in sizes]
    offset = 6 + 16 * len(sizes)
    out = bytearray(struct.pack("<HHH", 0, 1, len(sizes)))
    for s, blob in zip(sizes, blobs):
        dim = 0 if s >= 256 else s
        out += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
    for blob in blobs:
        out += blob
    path.write_bytes(bytes(out))


def preview_sheet(images: dict, path: Path):
    sizes = sorted(images)
    pad = 16
    zooms = {s: max(1, min(4, 256 // s)) for s in sizes}          # 4x for small sizes, capped at 256 px
    col_w = [max(s * zooms[s], 64) + pad for s in sizes]
    width = sum(col_w) + pad
    band = 20 + max(sizes) + pad + max(s * zooms[s] for s in sizes) + pad
    sheet = Image.new("RGBA", (width, band * 2), (0, 0, 0, 255))
    draw = ImageDraw.Draw(sheet)
    for i, bg in enumerate([(243, 243, 243, 255), (32, 32, 32, 255)]):
        y0 = i * band
        draw.rectangle([0, y0, width, y0 + band], fill=bg)
        ink = (40, 40, 40, 255) if i == 0 else (220, 220, 220, 255)
        x = pad
        for s, cw in zip(sizes, col_w):
            im = images[s]
            draw.text((x, y0 + 4), f"{s}px  (x{zooms[s]} below)", fill=ink)
            sheet.alpha_composite(im, (x, y0 + 20))
            big = im.resize((s * zooms[s], s * zooms[s]), Image.NEAREST)
            sheet.alpha_composite(big, (x, y0 + 20 + max(sizes) + pad))
            x += cw
    sheet.convert("RGB").save(path)


def verify_ico(path: Path, expected):
    data = path.read_bytes()
    _, kind, count = struct.unpack_from("<HHH", data, 0)
    if kind != 1 or count != len(expected):
        fail(f"verification failed: header says type {kind}, {count} images")
    found = []
    for i in range(count):
        w, h, _, _, planes, bpp, size, off = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
        w = w or 256
        if off + size > len(data) or bpp != 32 or planes != 1:
            fail(f"verification failed on entry {i}")
        found.append(w)
    if sorted(found) != sorted(expected):
        fail(f"verification failed: sizes {found}")
    with Image.open(path) as im:                     # Pillow must be able to read it back too
        im.load()
    return found, len(data)


def build(shape, ico_name):
    source = ROOT / "assets" / "brand" / "source"
    simple = remove_specks(load_master(source / f"Molt_{shape}simple.png"))
    detailed = remove_specks(load_master(source / f"Molt_{shape}detailed.png"))
    out = ROOT / "assets" / "icons"
    (out / "png").mkdir(parents=True, exist_ok=True)
    name = "square" if shape else "phone"
    images = {}
    for size in ICO_SIZES + EXTRA_PNG_SIZES:
        master = simple if size <= SIMPLE_UP_TO else detailed
        im = render_size(master, content_box(master), size)
        if size <= RIM_UP_TO:
            im = add_rim(im)
            print(f"  {name} {size:>3} px: outline at 3:1 or better: {edge_share(im, (32, 32, 32)):4.0%} on dark, {edge_share(im, (243, 243, 243)):4.0%} on light")
        if size in KEPT_PNG[name]:
            im.save(out / "png" / f"{name}-{size}.png", optimize=True)
        images[size] = im
    write_ico(out / ico_name, {n: images[n] for n in ICO_SIZES})
    found, count = verify_ico(out / ico_name, ICO_SIZES)
    print(f"{ico_name}: {', '.join(str(x) for x in sorted(found))} px, {count / 1024:.0f} KB")
    return images


def main():
    sheets, made = [], []
    for shape, ico in (("square_", "Molt.ico"), ("", "Molt-phone.ico")):
        path = ROOT / "build" / f"preview-{ico}.png"
        path.parent.mkdir(exist_ok=True)
        made.append(build(shape, ico))
        preview_sheet({n: made[-1][n] for n in ICO_SIZES}, path)
        sheets.append(Image.open(path).convert("RGB"))
    sheet = Image.new("RGB", (max(x.width for x in sheets), sum(x.height for x in sheets)))
    y = 0
    for x in sheets:
        sheet.paste(x, (0, y))
        y += x.height
    sheet.save(ROOT / "assets" / "brand" / "icon-preview.png", optimize=True)
    # Pictures for the window and the review page. They ship with the program, which has no assets folder.
    data = ROOT / "src" / "molt" / "data" / "brand"
    (data / "app").mkdir(parents=True, exist_ok=True)
    square, phone = made[0], made[1][256]
    for size in WINDOW_SIZES:
        square[size].save(data / "app" / f"molt-{size}.png", optimize=True)
    square[32].save(data / "square-simple.png", optimize=True)
    phone.crop(phone.getchannel("A").point(lambda v: 255 if v > ALPHA_VISIBLE else 0).getbbox()).save(data / "phone-detailed.png", optimize=True)


if __name__ == "__main__":
    main()
