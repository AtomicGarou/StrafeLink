@echo off
setlocal
title StrafeLink - Minecraft Java
if not exist "%~dp0StrafeLink.py" (
    echo Extract the entire ZIP first. Keep StrafeLink.py next to this launcher.
    goto :failed
)

set "TD_OPTION="
if /I "%~1"=="--help" set "TD_OPTION=--help"
if /I "%~1"=="--usb" set "TD_OPTION=--usb"
if /I "%~1"=="--pick" set "TD_OPTION=--pick"
if /I "%~1"=="--demo" set "TD_OPTION=--demo"
py -3 -I -c "import sys;sys.exit(sys.version_info[:2] < (3,9))" >nul 2>&1
if not errorlevel 1 goto :py
python -I -c "import sys;sys.exit(sys.version_info[:2] < (3,9))" >nul 2>&1
if not errorlevel 1 goto :python

echo Python 3.9 or newer is needed. Install Python 3 from https://www.python.org/downloads/windows/
echo Then double-click Start-StrafeLink.bat again.
goto :failed

:py
py -3 -I "%~dp0StrafeLink.py" %TD_OPTION%
if errorlevel 1 goto :failed
exit /b 0

:python
python -I "%~dp0StrafeLink.py" %TD_OPTION%
if errorlevel 1 goto :failed
exit /b 0

:failed
if not defined CI pause
exit /b 1
