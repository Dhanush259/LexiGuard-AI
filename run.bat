@echo off
title LexiGuard AI - Legal Advisory System
setlocal enabledelayedexpansion

echo =======================================================
echo          Starting LexiGuard AI Advisory System
echo =======================================================
echo.

:: Detect Python executable
set "PY_CMD="

:: Check user-specific Python 3.14 directory
if exist "%LOCALAPPDATA%\Programs\Python\Python314\python.exe" (
    set "PY_CMD=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
)

:: Check standard py launcher
if "!PY_CMD!"=="" (
    where py >nul 2>nul && (
        py -3 -c "import sys" >nul 2>nul && set "PY_CMD=py -3"
    )
)

:: Check standard python in PATH
if "!PY_CMD!"=="" (
    where python >nul 2>nul && (
        python -c "import sys" >nul 2>nul && set "PY_CMD=python"
    )
)

if "!PY_CMD!"=="" (
    echo [ERROR] Python 3.10+ was not found or is not accessible.
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [*] Using Python: !PY_CMD!

:: Check dependencies
echo [*] Checking required dependencies...
"!PY_CMD!" -c "import fastapi, uvicorn" >nul 2>nul
if errorlevel 1 (
    echo [!] Installing required packages from requirements.txt...
    "!PY_CMD!" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install packages. Please check internet connection.
        pause
        exit /b 1
    )
)

echo [*] Launching application server...
"!PY_CMD!" run.py

pause
