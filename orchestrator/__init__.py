"""
开环编排器模块 - 序列执行

基于速度预设的开环控制逻辑：
- 计算速度 = 距离 / 时间
- 云台：直接设置目标位置和速度（deg/s 转 rad/s）
- 升降：计算 speed_param，使用绝对位置模式
- 保留 time0 先到位的逻辑

Usage:
    from orchestrator import Orchestrator, set_orchestrator_logger
    from log import Logger
    
    # 创建日志会话
    log = Logger(enable_can=True)
    
    # 设置各模块日志
    from damiao import set_damiao_logger
    from lift import set_lift_logger
    from chassis import set_chassis_logger
    
    set_damiao_logger(log.module('damiao'))
    set_lift_logger(log.module('lift'))
    set_chassis_logger(log.module('chassis'))
    set_orchestrator_logger(log.module('orchestrator'))
    
    # 执行编排
    with Orchestrator('seq.json') as orch:
        orch.start()
        orch.run()
"""
from typing import Optional, Any
from .core import Orchestrator, Point

# 模块级日志接口
_orchestrator_logger: Optional[Any] = None

def set_orchestrator_logger(logger):
    """设置编排器模块的日志接口
    
    Args:
        logger: 日志接口，需有 info/debug/warning/error/state/sensor/can_tx/can_rx 方法
        
    Example:
        from log import Logger
        from orchestrator import set_orchestrator_logger
        
        session = Logger("test")
        set_orchestrator_logger(session.module('orchestrator'))
    """
    global _orchestrator_logger
    _orchestrator_logger = logger

def get_orchestrator_logger():
    """获取当前日志接口"""
    return _orchestrator_logger

__all__ = ['Orchestrator', 'Point', 'set_orchestrator_logger', 'get_orchestrator_logger']
