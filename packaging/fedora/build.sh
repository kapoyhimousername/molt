#!/bin/sh
# Builds the Fedora package into dist/. Needs: sudo dnf install rpm-build rpmdevtools python3-devel python3-setuptools python3-pip pyproject-rpm-macros desktop-file-utils
set -e
cd "$(dirname "$0")/../.."
version=$(python3 -c 'import re; print(re.search(r"__version__ = \"(.+?)\"", open("src/molt/__init__.py").read()).group(1).replace(".dev", "~dev"))')
top=$(mktemp -d)
mkdir -p "$top/SOURCES" dist
git archive --prefix=molt/ -o "$top/SOURCES/molt.tar.gz" HEAD
rpmbuild -bb --define "_topdir $top" --define "molt_version $version" packaging/fedora/molt-android.spec
cp "$top"/RPMS/noarch/*.rpm dist/
rm -rf "$top"
ls dist/*.rpm
