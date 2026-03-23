"""
日志模块 - 分级存储，多实例隔离

目录结构:
    log_file/
    ├── 20250113_143205/          # 时间戳目录（会话）
    │   ├── damiao/               # 模块目录
    │   │   ├── app.log
    │   │   ├── state.log
    │   │   ├── sensor.log
    │   │   └── can/
    │   ├── lift/
    │   ├── chassis/
    │   └── meta.json
    └── latest -> 20250113_143205

Usage:
    from log import Logger
    
    # 创建会话（自动使用时间戳命名）
    session = Logger(enable_can=True)
    
    # 获取模块接口
    damiao_log = session.module('damiao')
    
    # 使用
    damiao_log.info('Motor enabled')
    damiao_log.state(yaw=15.2, pitch=-3.5)
    
    session.close()
"""
from .core import Logger, ModuleInterface
from .dummy import DummyLog, ChassisDummyLog, DamiaoDummyLog, LiftDummyLog, OrchestratorDummyLog

__all__ = ['Logger', 'ModuleInterface', 'DummyLog', 'ChassisDummyLog', 'DamiaoDummyLog', 'LiftDummyLog', 'OrchestratorDummyLog']
