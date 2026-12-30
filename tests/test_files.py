"""docs/files.md against the repository: every file and folder has a row with its purpose, and no row names something that is gone.

The page is for people and LLMs that check the project. A file that nobody can explain is either dead or badly documented, and
both have to show up before a commit.
"""
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs" / "files.md"


def tracked():
    """The files that git knows, and new ones that are not ignored. A ZIP of the repository has no git folder, so the test is skipped there."""
    if not (ROOT / ".git").exists():
        pytest.skip("not a git copy")
    out = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        pytest.skip("git does not answer: " + out.stderr.strip())
    return {n for n in out.stdout.splitlines() if (ROOT / n).is_file()}


def listed():
    """{path: purpose} from the tables. A heading names the folder, and the first column names the files in it."""
    found, folders, folder = {}, set(), None
    for line in PAGE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            m = re.fullmatch(r"## `(.+/|/)`", line)
            folder = m.group(1).lstrip("/") if m else None
            if m:
                assert folder not in folders, "two sections for " + folder
                folders.add(folder)
        elif folder is not None and line.startswith("| `"):
            names, purpose = [c.strip() for c in line.strip("|").split("|", 1)]
            for name in re.findall(r"`([^`]+)`", names):
                assert "/" not in name and folder + name not in found, folder + name
                found[folder + name] = purpose
    return found, folders


def test_every_file_has_a_row():
    files, (found, _) = tracked(), listed()
    assert not sorted(files - set(found)), "add these files to docs/files.md"
    assert not sorted(set(found) - files), "docs/files.md names files that do not exist"
    assert all(len(purpose) > 4 for purpose in found.values())


def test_every_folder_has_a_section():
    parents = {n.rsplit("/", 1)[0] + "/" if "/" in n else "" for n in tracked()}
    assert parents == listed()[1]


def test_the_map_is_linked_where_people_start():
    for name in ("README.md", "AGENTS.md", "docs/continue.md", "docs/architecture.md"):
        assert "files.md" in (ROOT / name).read_text(encoding="utf-8"), name
