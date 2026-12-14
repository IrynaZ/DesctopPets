@echo off
rem Builds dist\Tor.exe (one file, no console window). Rebuild after cutting new art: the sprites are packed inside.
cd /d "%~dp0"
if not exist .venv-build (
  python -m venv .venv-build || exit /b 1
  .venv-build\Scripts\pip install --quiet pillow pyinstaller || exit /b 1
)
.venv-build\Scripts\pyinstaller --noconfirm --onefile --windowed --name Tor ^
  --add-data "assets\sprites;assets\sprites" tor.py || exit /b 1
echo Done: dist\Tor.exe
