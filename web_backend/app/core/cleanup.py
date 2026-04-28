"""
资源清理管理器

仅负责提供 shutdown_requested 查询接口和 SIGBREAK 处理（Windows 控制台关闭）。
SIGINT/SIGTERM 由 uvicorn 原生处理——我们不覆盖，避免干扰其优雅关闭流程。
"""
import sys
import signal
import threading

_cleanup_func = None
_registered = False
_shutdown_requested = threading.Event()


def register_cleanup(func):
    """注册非阻塞清理触发函数。"""
    global _cleanup_func
    _cleanup_func = func


def shutdown_requested() -> bool:
    """查询是否已收到退出请求。"""
    return _shutdown_requested.is_set()


def _signal_handler(signum, _frame):
    """仅处理 SIGBREAK（Windows 控制台关闭事件）。SIGINT/SIGTERM 不在此处理。"""
    if _shutdown_requested.is_set():
        return

    sig_name = signal.Signals(signum).name
    print(f"\n[Cleanup] Received {sig_name}, requesting shutdown...")
    _shutdown_requested.set()

    global _cleanup_func
    if _cleanup_func:
        try:
            _cleanup_func()
        except Exception as e:
            print(f"[Cleanup] Error while requesting shutdown: {e}")

    # SIGBREAK 下 uvicorn 可能无法自行退出，主动 sys.exit
    sys.exit(0)


def setup():
    """仅注册 SIGBREAK（Windows 特有）。SIGINT/SIGTERM 留给 uvicorn。"""
    global _registered
    if _registered:
        return

    _registered = True
    if sys.platform == 'win32':
        signal.signal(signal.SIGBREAK, _signal_handler)


# 自动注册（仅 SIGBREAK）
setup()
