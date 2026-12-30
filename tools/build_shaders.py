"""Compiles the shaders of the window. Needs PySide6-Addons. Run it after every change of a .frag file and commit the .qsb files."""
import subprocess
import sys
from pathlib import Path

import PySide6

folder = Path(__file__).resolve().parent.parent / "src/molt/gui/qml/shaders"
base = Path(PySide6.__file__).parent
qsb = next(p for p in (base / "qsb.exe", base / "qsb", base / "Qt/libexec/qsb") if p.exists())
for frag in sorted(folder.glob("*.frag")):
    done = subprocess.run([str(qsb), "--glsl", "100 es,120,150", "--hlsl", "50", "--msl", "12", "-o", str(frag) + ".qsb", str(frag)], capture_output=True, text=True)
    print(frag.name, "ok" if done.returncode == 0 else done.stdout + done.stderr)
    if done.returncode:
        sys.exit(1)
