@echo off
rem Builds a standalone HEICViewer.exe in the dist folder.
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller || exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name HEICViewer ^
  --icon assets\icon.ico ^
  --add-data "assets\icon.ico;assets" ^
  --collect-all pillow_heif ^
  heic_viewer.py
echo.
echo Done: dist\HEICViewer.exe
