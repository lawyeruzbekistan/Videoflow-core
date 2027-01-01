@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python -m venv .venv || goto fail
) else (
  py -3 -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
".venv\Scripts\python.exe" -m vidioflow --version || goto fail
echo Installation complete. Python 3.10 or later and internet are required.
echo Example: .venv\Scripts\python.exe -m vidioflow --list-voices
echo For online voice generation, explicitly pass --allow-online.
pause
exit /b 0
:fail
echo Installation failed. Check Python 3.10+, internet and the error above.
pause
exit /b 1
