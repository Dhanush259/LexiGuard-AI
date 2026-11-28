#!/usr/bin/env python3
"""
LexiGuard AI - Universal Application Runner
Starts the FastAPI application with auto-reload.
"""

import sys
import os
from pathlib import Path

def print_banner():
    banner = r"""
  _                 _  ____                     _      _    ___ 
 | |    _____  __  (_)/ ___|_   _  __ _ _ __ __| |    / \  |_ _|
 | |   / _ \ \/ /  | | |  _| | | |/ _` | '__/ _` |   / _ \  | | 
 | |__|  __/>  <   | | |_| | |_| | (_| | | | (_| |  / ___ \ | | 
 |_____\___/_/\_\  |_|\____|\__,_|\__,_|_|  \__,_| /_/   \_\___|
                                                                
     >> AI-Powered Legal Advisory & Contract Intelligence <<
    """
    print(banner)
    print("=" * 65)

def main():
    print_banner()

    # Ensure parent dir is in sys.path
    root_dir = Path(__file__).resolve().parent
    if str(root_dir) not in sys.path:
        sys.path.insert(0, str(root_dir))

    try:
        import fastapi
        import uvicorn
        import pydantic
    except ImportError as e:
        print(f"[!] Missing required dependency: {e.name}")
        print("\nPlease install the required dependencies first by running:")
        print("    pip install -r requirements.txt\n")
        sys.exit(1)

    from app.config import settings

    print(f"[*] Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"[*] LLM Provider: {settings.LLM_PROVIDER.upper()}")
    print(f"[*] Access Web UI at:       http://localhost:{settings.PORT}")
    print(f"[*] Interactive API Docs:   http://localhost:{settings.PORT}/docs")
    print(f"[*] ReDoc Documentation:    http://localhost:{settings.PORT}/redoc")
    print("=" * 65)
    print("[*] Press CTRL+C to terminate the server.\n")

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

if __name__ == "__main__":
    main()
