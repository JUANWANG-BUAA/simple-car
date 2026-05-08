#!/usr/bin/env python3
"""
SimpleCar Web Control System - 主入口

启动 Web 后端服务器，提供 HTTP API 和 WebSocket 服务
"""
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

def main():
    import uvicorn
    
    print("=" * 60)
    print("SimpleCar Control System - Web Backend")
    print("=" * 60)
    print("Open browser: http://localhost:8000")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    uvicorn.run(
        "web_backend.app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
        timeout_graceful_shutdown=3,
    )


if __name__ == "__main__":
    main()
