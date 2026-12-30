"""Makes the pictures of the installer from the logo. Inno Setup takes the size that fits the scaling of the screen."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/installer"
BACK, LIGHT = (28, 33, 32), (96, 140, 104)
phone = Image.open(ROOT / "src/molt/data/brand/phone-detailed.png").convert("RGBA")
phone = phone.crop(phone.getbbox())
icon = Image.open(ROOT / "assets/icons/png/square-1024.png").convert("RGBA")
OUT.mkdir(parents=True, exist_ok=True)
for w, h in ((202, 386), (269, 515), (336, 643), (403, 772), (430, 824), (498, 953), (534, 1022)):
    img = Image.new("RGB", (w, h), BACK)
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((-w * 0.3, h * 0.12, w * 1.3, h * 0.78), fill=110)
    img.paste(Image.new("RGB", (w, h), LIGHT), (0, 0), glow.filter(ImageFilter.GaussianBlur(w * 0.24)))
    pic = phone.resize((round(w * 0.62), round(w * 0.62 * phone.height / phone.width)), Image.LANCZOS)
    at = ((w - pic.width) // 2, round(h * 0.45 - pic.height / 2))
    shade = Image.new("L", (w, h), 0)
    shade.paste(pic.getchannel("A").point(lambda v: v * 0.6), (at[0], at[1] + round(h * 0.02)))
    img.paste((0, 0, 0), (0, 0), shade.filter(ImageFilter.GaussianBlur(w * 0.05)))
    img.paste(pic, at, pic)
    img.save(OUT / ("wizard-%dx%d.png" % (w, h)), optimize=True)
for s in (58, 77, 97, 116, 124, 143, 159):
    icon.resize((s, s), Image.LANCZOS).save(OUT / ("wizard-small-%d.png" % s), optimize=True)
