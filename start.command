#!/bin/bash
# Mac: double-click in Finder (first time: run "chmod +x start.command" in Terminal, or "bash start.command").
# Needs Python 3 from python.org (it ships with Tk 8.6). Homebrew Python also needs: brew install python-tk
cd "$(dirname "$0")"
if [ ! -d .venv-mac ]; then
  python3 -m venv .venv-mac || exit 1
  .venv-mac/bin/pip install --quiet pillow pyobjc-framework-Cocoa || exit 1
fi
exec .venv-mac/bin/python tor.py "$@"
