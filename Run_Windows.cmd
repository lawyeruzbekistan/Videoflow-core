@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run Install_Windows.cmd first.
  exit /b 1
)
".venv\Scripts\python.exe" -m vidioflow %*
exit /b %errorlevel%
