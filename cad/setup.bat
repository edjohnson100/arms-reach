@echo off
rem SPDX-License-Identifier: MIT
rem Copyright (c) 2026 Ed Johnson
rem Arm's Reach: install CadQuery in a private Python environment (.venv in the repo),
rem then start the page locally with STEP export. Windows. Double-click it, or run
rem   cad\setup.bat             install, then start
rem   cad\setup.bat --no-start  install only
setlocal
cd /d "%~dp0.."
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>nul
if errorlevel 1 (
  echo Python 3.9 or newer is needed. Get it from https://www.python.org/downloads/ and run this again.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" %PY% -m venv .venv || goto fail
echo Installing CadQuery into .venv (a few hundred MB, the first time only)...
".venv\Scripts\python.exe" -m pip install --upgrade pip || goto fail
".venv\Scripts\python.exe" -m pip install --upgrade cadquery || goto fail
".venv\Scripts\python.exe" -c "import cadquery; print('CadQuery', cadquery.__version__, 'is ready.')" || goto fail
echo Next time, start the app with:  .venv\Scripts\python cad\serve.py
if /i "%~1"=="--no-start" exit /b 0
".venv\Scripts\python.exe" cad\serve.py
exit /b 0
:fail
echo Setup stopped. See the messages above.
pause
exit /b 1
