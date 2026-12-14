#!/bin/bash
# Builds dist/Tor.app on a Mac (PyInstaller cannot cross-build from Windows).
# Run in Terminal from this folder:  bash build_mac.sh
# Then drag dist/Tor.app to Applications. First launch: right-click > Open (the app is not signed).
set -e
cd "$(dirname "$0")"
python3 -m venv .venv-build
.venv-build/bin/pip install --quiet pillow pyobjc-framework-Cocoa pyinstaller
rm -rf build dist
.venv-build/bin/pyinstaller --noconfirm --windowed --name Tor \
  --add-data "assets/sprites:assets/sprites" \
  --osx-bundle-identifier com.desktophelper.tor \
  tor.py
# a desktop pet should not show a Dock icon or menu bar
/usr/libexec/PlistBuddy -c "Add :LSUIElement bool true" dist/Tor.app/Contents/Info.plist 2>/dev/null \
  || /usr/libexec/PlistBuddy -c "Set :LSUIElement true" dist/Tor.app/Contents/Info.plist
echo "Done: dist/Tor.app"
