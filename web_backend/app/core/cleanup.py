"""
资源清理管理器

SIGINT (Ctrl+C)：不拦截，完全交给 uvicorn 原生处理。
uvicorn 会触发 lifespan shutdown → hardware.shutdown() → 日志输出 → 优雅退出。
timeout_graceful_shutdown=3 作为兜底防止卡死。

SIGBREAK（Windows 控制台关闭/X 按钮）：uvicorn 无法处理，强制 os._exit。
"""
import os
import sys
import signal
import threading

_cleanup_func = None
_registered = False
_shutdown_requested = threading.Event()


def register_cleanup(func):
    """注册非阻塞清理触发函数（供 lifespan startup 调用）。"""
    global _cleanup_func
    _cleanup_func = func


def shutdown_requested() -> bool:
    """查询是否已收到退出请求。"""
    return _shutdown_requested.is_set()


def _sigbreak_handler(signum, _frame):
    """SIGBREAK（Windows 控制台关闭）：uvicorn 无法自行退出，强制 os._exit。"""
    if _shutdown_requested.is_set():
        return

    sig_name = signal.Signals(signum).name
    print(f"\n[Cleanup] Received {sig_name}, forcing exit...")
    _shutdown_requested.set()

    global _cleanup_func
    if _cleanup_func:
        try:
            _cleanup_func()
        except Exception as e:
            print(f"[Cleanup] Error during cleanup: {e}")

    os._exit(0)


def setup():
    """仅注册 SIGBREAK（Windows 特有）。SIGINT 留给 uvicorn。"""
    global _registered
    if _registered:
        return

    _registered = True
    if sys.platform == 'win32':
        signal.signal(signal.SIGBREAK, _sigbreak_handler)


# 自动注册
setup()
