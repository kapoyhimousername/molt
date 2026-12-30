# One file for a double-click: Molt-device-test.exe
import sys
from pathlib import Path

ROOT = Path(SPECPATH).parent
data = ROOT / "src/molt/data"
datas = [(str(data / n), "molt/data") for n in ("catalog.json", "protect_rules.json", "keyboards.json", "tweaks.json", "setup.json", "device_pictures.json", "uad_lists.json")] + [(str(data / "helper"), "molt/data/helper"), (str(data / "assistant"), "molt/data/assistant")]
a = Analysis([str(ROOT / "packaging/device_test.py")], pathex=[str(ROOT / "src")], datas=datas, hiddenimports=["molt.selftest", "molt.mock_adb", "molt.gui.demo"], excludes=["PySide6", "tkinter", "unittest", "pydoc"])
version = ROOT / "build/version_info.txt"
EXE(PYZ(a.pure), a.scripts, a.binaries, a.datas, [], name="Molt-device-test", console=True, icon=str(ROOT / "assets/icons/Molt-phone.ico"), version=str(version) if sys.platform == "win32" and version.exists() else None, upx=False)
