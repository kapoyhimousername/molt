"""Cuts the device out of a maker's picture. Sources and rules: docs/device-pictures.md.

Usage: python cut.py FOLDER   (the pictures of the sources, named as below; results go to FOLDER/cut)
Needs: pillow, numpy, opencv-python-headless, rembg (for turned views only)
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter


def finish(im, mask, target, rot=0, height=900):
    """Apply the mask, turn, crop and scale. The ratio stays."""
    m = Image.fromarray(mask).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    out = im.convert("RGBA")
    out.putalpha(m)
    if rot:
        out = out.rotate(rot, expand=True, resample=Image.BICUBIC)
    out = out.crop(out.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
    scale = height / out.height
    a = np.asarray(out, float)
    a[..., :3] *= a[..., 3:] / 255  # scale with the alpha applied, so that no background color reaches the edge
    p = cv2.resize(a, (round(out.width * scale), height), interpolation=cv2.INTER_AREA)
    p[..., :3] = np.where(p[..., 3:] > 0, p[..., :3] / np.maximum(p[..., 3:] / 255, 1e-3), 0)
    target.parent.mkdir(exist_ok=True)
    Image.fromarray(p.clip(0, 255).astype("uint8"), "RGBA").save(target, optimize=True)


def hull(im):
    """The convex outline of the largest object. For turned views."""
    from rembg import new_session, remove
    m = np.asarray(remove(im, session=new_session("isnet-general-use"), only_mask=True).convert("L"))
    b = cv2.morphologyEx((m > 128).astype("uint8"), cv2.MORPH_OPEN, np.ones((9, 9)))
    found, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(b)
    cv2.fillConvexPoly(out, cv2.convexHull(max(found, key=cv2.contourArea)), 255)
    return out


def rounded(w, h, x0, y0, x1, y1, r, n=2.5):
    """A rectangle with continuous corners. For straight views."""
    y, x = np.mgrid[0:h * 2, 0:w * 2] / 2
    dx = np.maximum(np.maximum(x0 + r - x, x - (x1 - r)), 0) / r
    dy = np.maximum(np.maximum(y0 + r - y, y - (y1 - r)), 0) / r
    inside = (dx ** n + dy ** n <= 1) & (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    return (cv2.resize(inside.astype("float32"), (w, h), interpolation=cv2.INTER_AREA) * 255).astype("uint8")


def main():
    src = Path(sys.argv[1])
    cut = src / "cut"
    for n, color in ((1, "green"), (2, "black"), (3, "white")):
        im = Image.open(src / f"x300u_color{n}.png").convert("RGB").resize((3232, 1520), Image.LANCZOS).crop((600, 250, 2700, 1250))
        mask = rounded(im.width, im.height, 120, 115, 1913, 962, 125)
        finish(im.rotate(90, expand=True), np.rot90(mask).copy(), cut / f"vivo-x300-ultra-{color}.png")
    box = (960, 150, 1360, 1100)
    mask = hull(Image.open(src / "x100sp_1.png").convert("RGB").crop(box))
    for n, color in ((1, "titanium"), (2, "black"), (3, "white")):
        finish(Image.open(src / f"x100sp_{n}.png").convert("RGB").crop(box), mask, cut / f"vivo-x100s-pro-{color}.png")
    im = Image.open(src / "mi13.jpg").convert("RGB").crop((180, 120, 1500, 1330))
    finish(im, hull(im), cut / "xiaomi-13-green.png", rot=-35)


if __name__ == "__main__":
    main()
