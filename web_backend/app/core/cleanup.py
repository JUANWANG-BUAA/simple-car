"""
资源清理管理器 - 简化版

仅作为信号处理的入口，实际清理由各个模块自己处理
"""
import os
import sys
import signal
import atexit

# 全局清理函数
_cleanup_func = None
_registered = False


def register_cleanup(func):
    """注册清理函数（只能注册一个）"""
    global _cleanup_func
    _cleanup_func = func


def _signal_handler(signum, frame):
    """信号处理函数 - 仅设置标志，让 lifespan 处理实际关闭"""
    sig_name = signal.Signals(signum).name
    print(f"\n[Cleanup] Received {sig_name}, shutting down gracefully...")
    
    # 实际清理由 FastAPI lifespan 处理
    # 这里只需要让信号正常传播给 Uvicorn
    signal.signal(signum, signal.SIG_DFL)


def setup():
    """设置信号处理"""
    global _registered
    if _registered:
        return
    
    _registered = True
    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)
    if sys.platform == 'win32':
        signal.signal(signal.SIGBREAK, _signal_handler)


# 自动设置
setup()
