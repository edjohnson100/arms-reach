@echo off
rem SPDX-License-Identifier: MIT
rem Copyright (c) 2026 Ed Johnson
rem Arm's Reach: install CadQuery in a private Python environment (venv in the repo),
rem then start the page locally with STEP export. Windows. Double-click it, or run
rem   cad\setup.bat             install, then start
rem   cad\setup.bat --no-start  install only
rem If Python 3.9+ is missing, it offers to install Python 3.12 with winget (just for you, no admin).
setlocal EnableExtensions
cd /d "%~dp0.."
set "CHK=import sys; sys.exit(1 if sys.version_info < (3, 9) else 0)"

call :findpy
if defined PY goto havepy

echo Arm's Reach needs Python 3.9 or newer for CadQuery, and this computer doesn't have it yet.
where winget >nul 2>nul
if errorlevel 1 goto nowinget
choice /c YN /m "Install Python 3.12 now with winget"
if errorlevel 2 goto declined
winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
call :findpy
if defined PY goto havepy
echo Python is installed, but this window can't see it yet. Close it and run setup.bat again.
pause
exit /b 1

:nowinget
echo Get Python from https://www.python.org/downloads/ and tick "Add python.exe to PATH" when you install it.
echo Then run setup.bat again. Opening the download page...
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 1

:declined
echo OK. Install Python 3.9 or newer, then run setup.bat again.
pause
exit /b 1

:havepy
echo Using Python: %PY%
if not exist "venv\Scripts\python.exe" %PY% -m venv venv || goto fail
echo Installing CadQuery into venv (a few hundred MB, the first time only)...
"venv\Scripts\python.exe" -m pip install --upgrade pip || goto fail
"venv\Scripts\python.exe" -m pip install --upgrade cadquery || goto fail
"venv\Scripts\python.exe" -c "import cadquery; print('CadQuery', cadquery.__version__, 'is ready.')" || goto fail
echo Next time, start the app with:  venv\Scripts\python cad\serve.py
echo Or activate it first:  venv\Scripts\activate  then  python cad\serve.py
if exist ".venv\" echo The old .venv folder isn't used any more. To delete it:  rmdir /s /q .venv
if /i "%~1"=="--no-start" exit /b 0
"venv\Scripts\python.exe" cad\serve.py
exit /b 0

:fail
echo Setup stopped. See the messages above.
pause
exit /b 1

rem Sets PY to a Python 3.9+ that really runs (the Microsoft Store "python" stub doesn't count)
:findpy
set "PY="
py -3 -c "%CHK%" >nul 2>nul
if not errorlevel 1 (set "PY=py -3" & exit /b 0)
python -c "%CHK%" >nul 2>nul
if not errorlevel 1 (set "PY=python" & exit /b 0)
for %%V in (313 312 311 310 39) do (
  if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe" -c "%CHK%" >nul 2>nul
    if not errorlevel 1 set PY="%LOCALAPPDATA%\Programs\Python\Python%%V\python.exe"
  )
)
exit /b 0
