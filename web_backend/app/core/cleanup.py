"""
资源清理管理器 - 简化版

仅负责将系统切换到“请求退出”状态，实际阻塞清理由应用生命周期完成。
"""
import sys
import signal
import threading

# 全局清理触发函数
_cleanup_func = None
_registered = False
_shutdown_requested = threading.Event()


def register_cleanup(func):
    """注册非阻塞清理触发函数（只能注册一个）"""
    global _cleanup_func
    _cleanup_func = func


def shutdown_requested() -> bool:
    """查询是否已经收到退出请求。"""
    return _shutdown_requested.is_set()


def _signal_handler(signum, frame):
    """信号处理函数 - 仅请求退出，不执行阻塞清理。"""
    sig_name = signal.Signals(signum).name
    if _shutdown_requested.is_set():
        return

    print(f"\n[Cleanup] Received {sig_name}, requesting graceful shutdown...")
    _shutdown_requested.set()

    # 仅设置 event 和调用清理回调，由主事件循环处理实际退出。
    # 注意：不在信号处理器内 raise KeyboardInterrupt（Python 官方禁止），
    # 也不执行阻塞清理操作。
    global _cleanup_func
    if _cleanup_func:
        try:
            _cleanup_func()
        except Exception as e:
            print(f"[Cleanup] Error while requesting shutdown: {e}")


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
