#!/usr/bin/env python3
"""SimpleCar web backend entry point."""

from __future__ import annotations

import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', default=8000, type=int)
    args = parser.parse_args()
    import uvicorn

    from web_backend.app.core.auth import install_token_log_redaction

    # 防止 uvicorn 访问日志把 ?token= 明文写入 stdout/journald
    install_token_log_redaction()

    print("=" * 60)
    print("SimpleCar Control System - Web Backend")
    print("=" * 60)
    print(f"Open browser: http://localhost:{args.port}")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    uvicorn.run(
        "web_backend.app.main:app",
        host=args.host,
        port=args.port,
        reload=False,
        log_level="info",
        timeout_graceful_shutdown=3,
    )


if __name__ == "__main__":
    main()
