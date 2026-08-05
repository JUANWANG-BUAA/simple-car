#!/usr/bin/env python3
"""
SimpleCar Web Control System - Backend
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import uvicorn  # noqa: E402

from app.core.auth import install_token_log_redaction  # noqa: E402

if __name__ == "__main__":
    # 防止 uvicorn 访问日志把 ?token= 明文写入 stdout/journald
    install_token_log_redaction()

    print("=" * 60)
    print("SimpleCar Control System - Backend")
    print("=" * 60)
    print("Open browser: http://localhost:8000")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
        timeout_graceful_shutdown=3,
    )
