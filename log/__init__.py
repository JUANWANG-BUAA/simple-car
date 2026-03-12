"""
日志模块 - 分级存储，多实例隔离

Usage:
    from log import Logger, get_logger
    
    # 创建日志会话
    session = Logger("session_name", enable_can=True)
    
    # 获取模块接口
    damiao_log = session.module('damiao')
    lift_log = session.module('lift')
    
    # 使用
    damiao_log.info('Motor enabled')
    damiao_log.can_tx(0x101, b'...')
    damiao_log.state(yaw=15.2, pitch=-3.5)
    
    # 关闭
    session.close()
"""
from .core import Logger, ModuleInterface

# 全局默认会话（懒加载）
_default_logger = None

def get_logger(module: str = None):
    """获取默认会话的模块接口
    
    第一次调用时自动创建默认Logger
    """
    global _default_logger
    if _default_logger is None:
        _default_logger = Logger(name="default", enable_can=False)
    
    if module:
        return _default_logger.module(module)
    return _default_logger

def set_default_logger(logger: Logger):
    """设置全局默认日志会话"""
    global _default_logger
    _default_logger = logger

__all__ = ['Logger', 'ModuleInterface', 'get_logger', 'set_default_logger']
