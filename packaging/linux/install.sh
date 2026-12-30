#!/bin/sh
# Adds Molt to the menu of this user, without root. The program stays in this folder, so move the folder first to where it should stay.
#   ./install.sh            adds the menu entry and the commands molt and molt-window
#   ./install.sh --remove   takes them away. Your data in ~/.local/share/molt stays
set -e
here=$(cd "$(dirname "$0")" && pwd)
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"; icons="${XDG_DATA_HOME:-$HOME/.local/share}/icons/hicolor/256x256/apps"; bin="$HOME/.local/bin"
if [ "$1" = "--remove" ]; then
  rm -f "$apps/molt.desktop" "$icons/molt.png" "$bin/molt" "$bin/molt-window"
  echo "Molt is out of the menu. Delete this folder to remove the program."; exit 0
fi
mkdir -p "$apps" "$icons" "$bin"
sed "s#^Exec=.*#Exec=\"$here/molt-window\"#" "$here/molt.desktop" > "$apps/molt.desktop"
cp "$here/_internal/molt/data/brand/app/molt-256.png" "$icons/molt.png"
ln -sf "$here/molt-cli" "$bin/molt"; ln -sf "$here/molt-window" "$bin/molt-window"
command -v update-desktop-database > /dev/null && update-desktop-database "$apps" || true
echo "Molt is in the menu now."
if [ ! -e /usr/lib/udev/rules.d/70-uaccess.rules ] || ! grep -q adb /usr/lib/udev/rules.d/70-uaccess.rules /usr/lib/udev/rules.d/*android* 2>/dev/null; then
  echo "If Molt does not see your device on the cable, install the USB rules for adb. Ubuntu and Debian: sudo apt install android-sdk-platform-tools-common"
fi
