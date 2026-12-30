"""Builds the helper that runs on the device: javac, then d8, then a jar with fixed timestamps.

    python3 helper/build.py --sdk /path/to/android-sdk          builds the jar and its record in src/molt/data/helper
    python3 helper/build.py --sdk /path/to/android-sdk --check  builds in a temporary folder and compares with the shipped jar
    python3 helper/build.py --sdk /path/to/android-sdk --test   also runs the tests of the parts that need no Android

The SDK needs a platform (android-36 or newer) and build-tools with d8. ANDROID_HOME replaces --sdk. A JDK must be installed.
The same source with the same SDK packages gives the same bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent / "src" / "molt" / "data" / "helper"
MIN_API = 26
NOTICE = """Molt helper. Part of Molt, GPL-3.0-or-later.

The removal of system apps on Android 17 follows https://github.com/CHerSun/android-17-uninstall:

"""


def run(args):
    print("+ " + " ".join(str(a) for a in args[:1]) + " ...")
    subprocess.run([str(a) for a in args], check=True)


def number(name):
    return [int(x) for x in re.findall(r"\d+", name)]


def newest(folder, needed):
    """The newest stable package of the SDK. Preview and extension packages have letters behind the number."""
    found = [d for d in Path(folder).glob("*") if re.fullmatch(r"(android-)?\d+(\.\d+)*", d.name) and (d / needed).is_file()]
    if not found:
        sys.exit("No package with %s in %s." % (needed, folder))
    return max(found, key=lambda d: number(d.name))


def sources(folder):
    return sorted((HERE / folder).rglob("*.java"))


def source_hash():
    """Hash of everything that decides the content of the jar. Line endings do not count."""
    h = hashlib.sha256()
    for f in sources("src") + sources("stubs") + [HERE / "LICENSE-android-17-uninstall"]:
        h.update(f.relative_to(HERE).as_posix().encode() + b"\0" + f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()


def write_jar(path, files):
    with zipfile.ZipFile(path, "w") as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system, info.external_attr, info.compress_type = 3, 0o644 << 16, zipfile.ZIP_STORED
            z.writestr(info, data)


def build(sdk, target, test):
    platform, tools = newest(sdk / "platforms", "android.jar"), newest(sdk / "build-tools", "lib/d8.jar")
    if number(platform.name)[0] < 36:
        sys.exit("The platform must be android-36 or newer.")
    android = platform / "android.jar"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for d in ("stubs", "classes", "dex", "test"):
            (tmp / d).mkdir()
        javac = ["javac", "-nowarn", "-Xlint:-options", "-encoding", "UTF-8", "-source", "8", "-target", "8", "-g:source,lines"]
        run(javac + ["-bootclasspath", android, "-d", tmp / "stubs"] + sources("stubs"))
        run(javac + ["-bootclasspath", os.pathsep.join([str(android), str(tmp / "stubs")]), "-d", tmp / "classes"] + sources("src"))
        if test:
            run(["javac", "-nowarn", "-encoding", "UTF-8", "-cp", tmp / "classes", "-d", tmp / "test"] + sources("test"))
            run(["java", "-cp", os.pathsep.join([str(tmp / "test"), str(tmp / "classes"), str(tmp / "stubs"), str(android)]), "molt.helper.HelperTest"])
        run(["java", "-cp", tools / "lib" / "d8.jar", "com.android.tools.r8.D8", "--release", "--min-api", MIN_API, "--lib", android,
             "--classpath", tmp / "stubs", "--output", tmp / "dex"] + sorted((tmp / "classes").rglob("*.class")))
        version = re.search(r'VERSION = "([^"]+)"', (HERE / "src/molt/helper/Main.java").read_text(encoding="utf-8")).group(1)
        jar = tmp / "molt-helper.jar"
        notice = NOTICE + (HERE / "LICENSE-android-17-uninstall").read_text(encoding="utf-8")
        write_jar(jar, {"classes.dex": (tmp / "dex" / "classes.dex").read_bytes(), "NOTICE.txt": notice.encode()})
        data = jar.read_bytes()
        record = {"schema": "molt-helper/1", "version": version, "file": jar.name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "min_api": MIN_API,
                  "main": "molt.helper.Main", "source_sha256": source_hash(), "built_with": {"platform": platform.name, "build_tools": tools.name}}
        target.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(jar, target / jar.name)
        (target / "helper.json").write_bytes((json.dumps(record, indent=2) + "\n").encode())
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sdk", default=os.environ.get("ANDROID_HOME"), help="folder of the Android SDK")
    p.add_argument("--check", action="store_true", help="compare a new build with the shipped jar")
    p.add_argument("--test", action="store_true", help="run the Java tests before the jar is written")
    a = p.parse_args()
    if not a.sdk:
        p.error("--sdk or ANDROID_HOME is needed")
    if not a.check:
        record = build(Path(a.sdk), TARGET, a.test)
        print("%s %s, %d bytes, SHA-256 %s" % (record["file"], record["version"], record["size"], record["sha256"]))
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        new = build(Path(a.sdk), Path(tmp), a.test)
    old = json.loads((TARGET / "helper.json").read_text(encoding="utf-8"))
    shipped = hashlib.sha256((TARGET / "molt-helper.jar").read_bytes()).hexdigest()
    same = new["sha256"] == old["sha256"] == shipped
    print("The shipped jar is the result of this source." if same else "The shipped jar differs from a new build of this source.")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
