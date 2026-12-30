"""Makes the launcher icon of the Android app from the phone logo."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "android/app/src/main/res/drawable-nodpi"
OUT.mkdir(parents=True, exist_ok=True)
logo = Image.open(ROOT / "assets/icons/png/phone-1024.png").convert("RGBA")
logo = logo.crop(logo.getbbox())
size, tall = 432, round(432 * 0.56)
logo = logo.resize((round(tall * logo.width / logo.height), tall), Image.LANCZOS)
front = Image.new("RGBA", (size, size))
front.alpha_composite(logo, ((size - logo.width) // 2, (size - logo.height) // 2))
front.save(OUT / "icon_front.png", optimize=True)
