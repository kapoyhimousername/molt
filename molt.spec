# Builds dist/Molt with PyInstaller: Molt.exe (the window) and molt-cli.exe (the command line).
#     python tools/make_version_file.py
#     pyinstaller --noconfirm --clean molt.spec
import sys
from pathlib import Path

ROOT = Path(SPECPATH)
WINDOWS = sys.platform == "win32"
datas = [(str(ROOT / "src/molt/data"), "molt/data"), (str(ROOT / "src/molt/gui/qml"), "molt/gui/qml"), (str(ROOT / "src/molt/gui/fonts"), "molt/gui/fonts"),
         (str(ROOT / "THIRD_PARTY_NOTICES.md"), "."), (str(ROOT / "LICENSE"), ".")]
hidden = ["molt.gui.app", "molt.gui.windowtest", "molt.gui.demo", "molt.selftest", "molt.mock_adb", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuickControls2", "PySide6.QtQuickEffects"]
leave = ["tkinter", "unittest", "pydoc", "PySide6.QtWebEngineCore", "PySide6.QtQuick3D", "PySide6.QtMultimedia", "PySide6.QtCharts", "PySide6.QtPdf", "PySide6.QtWidgets"]
a = Analysis([str(ROOT / "packaging/window.py")], pathex=[str(ROOT / "src")], datas=datas, hiddenimports=hidden, excludes=leave)
b = Analysis([str(ROOT / "packaging/command.py")], pathex=[str(ROOT / "src")], hiddenimports=["molt.selftest", "molt.mock_adb"], excludes=leave + ["PySide6"])


def wanted(entry):
    """Leaves out Qt parts that the window does not use. They would double the size."""
    name = entry[0].replace("\\", "/")
    parts = ("/qml/QtQuick/Controls/FluentWinUI3", "/qml/QtQuick/Controls/Material", "/qml/QtQuick/Controls/Imagine", "/qml/QtQuick/Controls/Universal", "/qml/QtQuick/Controls/Fusion",
             "/qml/QtQuick/Controls/Windows", "/qml/QtQuick/VirtualKeyboard", "/qml/QtQuick3D", "/qml/QtWebEngine", "/qml/QtMultimedia", "/qml/QtCharts", "/qml/QtTest", "/translations/")
    return not any(p in "/" + name for p in parts) and not any(x in name for x in ("Qt6WebEngine", "Qt6Quick3D", "Qt6Pdf", "Qt6Charts", "Qt6Designer", "Qt6VirtualKeyboard", "Qt6Multimedia", "FluentWinUI3", "Qt6Widgets", "libgtk", "QuickControls2Imagine", "QuickControls2Material", "QuickControls2Universal"))


a.binaries = [x for x in a.binaries if wanted(x)]
a.datas = [x for x in a.datas if wanted(x)]
icon = str(ROOT / "assets/icons/Molt.ico")
version = str(ROOT / "build/version_info.txt") if WINDOWS else None
window = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="Molt" if WINDOWS else "molt-window", console=False, icon=icon, version=version, upx=False)
command = EXE(PYZ(b.pure), b.scripts, [], exclude_binaries=True, name="molt-cli", console=True, icon=icon, version=version, upx=False)
COLLECT(window, a.binaries, a.datas, command, b.binaries, b.datas, name="Molt", upx=False)
