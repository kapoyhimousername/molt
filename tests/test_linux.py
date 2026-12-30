"""What the window takes from a Linux desktop. The tools of the desktop are stand-ins here."""
import pytest

from molt.gui import linuxfx


@pytest.fixture
def desk(monkeypatch):
    said = {}
    monkeypatch.setattr(linuxfx, "HERE", True)
    monkeypatch.setattr(linuxfx.shutil, "which", lambda name: "/usr/bin/" + name if name in {k[0] for k in said} else None)

    class Done:
        def __init__(self, text):
            self.stdout = text
    monkeypatch.setattr(linuxfx.subprocess, "run", lambda c, **_k: Done(next((v for k, v in said.items() if k[0] == c[0] and k[1] in c), "")))
    return said


def test_gnome(desk):
    assert linuxfx.animations_on() and linuxfx.text_scale() == 1.0          # no desktop tool at all
    desk[("gsettings", "enable-animations")] = "true\n"
    desk[("gsettings", "text-scaling-factor")] = "1.25\n"
    assert linuxfx.animations_on() and linuxfx.text_scale() == 1.25
    desk[("gsettings", "enable-animations")] = "false\n"
    desk[("gsettings", "text-scaling-factor")] = "9.0"
    assert not linuxfx.animations_on() and linuxfx.text_scale() == 2.25


def test_kde(desk):
    desk[("kreadconfig6", "AnimationDurationFactor")] = "0\n"
    assert not linuxfx.animations_on()
