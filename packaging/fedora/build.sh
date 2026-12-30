#!/bin/sh
# Builds the Fedora package into dist/. Needs: sudo dnf install rpm-build rpmdevtools python3-devel python3-setuptools python3-pip pyproject-rpm-macros desktop-file-utils
set -e
cd "$(dirname "$0")/../.."
version=$(python3 -c 'import re; print(re.search(r"__version__ = \"(.+?)\"", open("src/molt/__init__.py").read()).group(1).replace(".dev", "~dev"))')
top=$(mktemp -d)
mkdir -p "$top/SOURCES" dist
# The package has no git folder, so its commit goes in as a file. A signed Molt-android.apk in dist/ goes in too.
work=$(mktemp -d)
git archive --prefix=molt/ HEAD | tar -x -C "$work"
python3 "$work/molt/tools/stamp_build.py" "$(git rev-parse HEAD)"
if [ -f dist/Molt-android.apk ]; then mkdir -p "$work/molt/src/molt/data/android" && cp dist/Molt-android.apk "$work/molt/src/molt/data/android/"; fi
tar -C "$work" -czf "$top/SOURCES/molt.tar.gz" molt
rm -rf "$work"
rpmbuild -bb --define "_topdir $top" --define "molt_version $version" packaging/fedora/molt-android.spec
cp "$top"/RPMS/noarch/*.rpm dist/
rm -rf "$top"
ls dist/*.rpm
