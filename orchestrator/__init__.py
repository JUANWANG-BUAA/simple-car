"""
极简编排器模块 - 序列执行

Usage:
    from orchestrator import orchestrator, Point
    from simplelog import set_level
    
    # 设置日志级别
    set_level('DEBUG', 'orchestrator')  # 详细模式
    set_level('WARNING')                 # 静默模式
    
    # 执行序列
    with orchestrator.load("seq_landing.json") as orch:
        orch.run()
    
    # 或使用类
    from orchestrator import Orchestrator
    with Orchestrator("seq_landing.json") as orch:
        orch.run()
"""
import platform
from typing import Optional
from .core import Orchestrator, Point, TrajectoryController
from simplelog import get_logger, set_level, set_quiet, set_verbose

__all__ = ['Orchestrator', 'Point', 'TrajectoryController', 'orchestrator', 
           'get_logger', 'set_level', 'set_quiet', 'set_verbose']


# ==================== 全局单例 ====================

class _OrchestratorSingleton:
    """编排器单例包装器"""
    _instance: Optional[Orchestrator] = None
    
    @classmethod
    def _get_instance(cls):
        if cls._instance is None:
            cls._instance = Orchestrator()
        return cls._instance
    
    @classmethod
    def load(cls, sequence_file: str):
        """加载序列文件"""
        cls._get_instance().load(sequence_file)
        return cls._get_instance()
    
    @classmethod
    def run(cls):
        """执行序列"""
        return cls._get_instance().run()
    
    @classmethod
    def close(cls):
        """关闭"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


# 导出全局单例
orchestrator = _OrchestratorSingleton
