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
    """信号处理函数"""
    sig_name = signal.Signals(signum).name
    print(f"\n[Cleanup] Received {sig_name}, shutting down...")
    
    # 调用注册的清理函数
    if _cleanup_func:
        try:
            _cleanup_func()
        except Exception as e:
            print(f"[Cleanup] Error: {e}")
    
    # 恢复默认信号处理并重新发送信号
    signal.signal(signum, signal.SIG_DFL)
    os.kill(os.getpid(), signum)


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
