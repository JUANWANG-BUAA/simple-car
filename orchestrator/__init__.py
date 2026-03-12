"""
极简编排器模块 - 序列执行

Usage:
    from orchestrator import Orchestrator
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
    
    # 执行编排（使用 orchestrator 自己的日志）
    with Orchestrator('seq.json', logger=log.module('orchestrator')) as orch:
        orch.run()
"""
from .core import Orchestrator, Point, TrajectoryController

__all__ = ['Orchestrator', 'Point', 'TrajectoryController']
