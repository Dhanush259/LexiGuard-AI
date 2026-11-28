#!/usr/bin/env bash
set -e

echo "======================================================="
echo "       Starting LexiGuard AI Legal Advisory System"
echo "======================================================="
echo ""

# Find python
if command -v python3 &>/dev/null; then
    PY_CMD="python3"
elif command -v python &>/dev/null; then
    PY_CMD="python"
else
    echo "[ERROR] Python 3 was not found on your system."
    echo "Please install Python 3.10+."
    exit 1
fi

# Check dependencies
if ! $PY_CMD -c "import fastapi, uvicorn" &>/dev/null; then
    echo "[!] Dependencies not found. Installing from requirements.txt..."
    $PY_CMD -m pip install -r requirements.txt
fi

echo "[*] Launching LexiGuard AI server..."
$PY_CMD run.py
