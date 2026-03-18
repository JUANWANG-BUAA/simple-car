#!/usr/bin/env python3
"""
SimpleCar Web Control System - Backend (Port 8001)
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import uvicorn

if __name__ == "__main__":
    print("Starting SimpleCar Control System...")
    print("Open browser: http://localhost:8001")
    print("Press Ctrl+C to stop")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=False,
        log_level="info"
    )
