"""Writes src/molt/data/build.json, so that a program without a git folder knows its commit. The build server runs this before each build.

    python tools/stamp_build.py COMMIT

knowledge.commit() reads the file. It stays out of the repository (.gitignore), because a repository copy asks git.
"""
import datetime
import json
import sys
from pathlib import Path

out = Path(__file__).resolve().parent.parent / "src/molt/data/build.json"
out.write_text(json.dumps({"commit": sys.argv[1][:12], "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}) + "\n", encoding="utf-8")
print(out.read_text(encoding="utf-8").strip())
