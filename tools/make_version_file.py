"""Writes build/version_info.txt, the version data that Windows shows for Molt.exe."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from molt import __version__  # noqa: E402

numbers = tuple(int(x) for x in re.findall(r"\d+", __version__))[:3] + (0,)
text = {"CompanyName": "Vince Retutal", "FileDescription": "Molt", "FileVersion": ".".join(map(str, numbers)), "InternalName": "Molt", "LegalCopyright": "© 2026 Vince Retutal, GPL-3.0-or-later",
        "OriginalFilename": "Molt.exe", "ProductName": "Molt", "ProductVersion": __version__}
rows = ", ".join("StringStruct(%r, %r)" % x for x in text.items())
out = ROOT / "build/version_info.txt"
out.parent.mkdir(exist_ok=True)
out.write_text("# UTF-8\nVSVersionInfo(ffi=FixedFileInfo(filevers=%r, prodvers=%r, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),\n"
               "  kids=[StringFileInfo([StringTable('040904B0', [%s])]), VarFileInfo([VarStruct('Translation', [1033, 1200])])])\n" % (numbers, numbers, rows), encoding="utf-8")
print(__version__)
