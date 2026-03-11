"""
升降控制模块 - 带全局单例

Usage:
    from lift import lift
    
    # 直接使用单例
    lift.up(distance=100000)      # 相对上升 100000 脉冲
    lift.down(distance=50000)     # 相对下降 50000 脉冲
    
    # 绝对模式
    lift.move_to(position=200000) # 移动到绝对位置
    
    pos = lift.query()            # 查询当前位置
    pos = lift.get_position()     # 获取缓存位置
    
    # 或使用控制器类自定义实例
    from lift import LiftController, ControlMode
    with LiftController(mode=ControlMode.ABSOLUTE) as ctrl:
        ctrl.move_to(100000)
"""
import platform
from typing import Optional
from .enums import ControlMode
from .config import CanId, SDOCommands, ControlParams, Units, CAN_CHANNEL, BITRATE
from .controller import LiftController

__all__ = ['ControlMode', 'CanId', 'SDOCommands', 'ControlParams', 'Units', 
           'CAN_CHANNEL', 'BITRATE', 'LiftController', 'lift']


# ==================== 全局单例 ====================

class _LiftSingleton:
    """升降控制单例包装器"""
    _instance: Optional[LiftController] = None
    _mode = ControlMode.RELATIVE
    _default_speed = 1000
    
    @classmethod
    def _get_instance(cls):
        if cls._instance is None:
            sim = platform.system() == 'Windows'
            cls._instance = LiftController(
                mode=cls._mode,
                default_speed=cls._default_speed,
                simulation=sim
            )
        return cls._instance
    
    @classmethod
    def up(cls, distance: int = 100000, speed: Optional[int] = None, 
           timeout: float = 5.0, wait: bool = True):
        """
        上升
        
        Args:
            distance: 上升距离(脉冲)，默认 100000 (约10mm)
            speed: 速度(1-1200)，None使用默认值
            timeout: 超时时间(秒)
            wait: 是否等待到位
        
        Returns:
            是否成功到位
        """
        return cls._get_instance().up(distance, speed, timeout, wait)
    
    @classmethod
    def down(cls, distance: int = 100000, speed: Optional[int] = None,
             timeout: float = 5.0, wait: bool = True):
        """
        下降
        
        Args:
            distance: 下降距离(脉冲)
            speed: 速度(1-1200)
            timeout: 超时时间(秒)
            wait: 是否等待到位
        
        Returns:
            是否成功到位
        """
        return cls._get_instance().down(distance, speed, timeout, wait)
    
    @classmethod
    def move_to(cls, position: int, speed: Optional[int] = None,
                timeout: float = 5.0, wait: bool = True):
        """
        移动到绝对位置(仅绝对模式)
        
        Args:
            position: 目标位置(脉冲)
            speed: 速度
            timeout: 超时时间
            wait: 是否等待到位
        
        Returns:
            是否成功到位
        """
        return cls._get_instance().move_to(position, speed, timeout, wait)
    
    @classmethod
    def query(cls) -> Optional[int]:
        """
        查询当前位置
        
        Returns:
            当前位置(脉冲)，失败返回None
        """
        return cls._get_instance().query()
    
    @classmethod
    def get_position(cls) -> int:
        """获取缓存的当前位置"""
        return cls._get_instance().get_position()
    
    @classmethod
    def get_target(cls) -> int:
        """获取目标位置"""
        return cls._get_instance().get_target()
    
    @classmethod
    def is_moving(cls) -> bool:
        """是否正在运动"""
        return cls._get_instance().is_moving()
    
    @classmethod
    def home(cls, timeout: float = 5.0):
        """
        回零位(仅绝对模式有效)
        
        Args:
            timeout: 超时时间
        
        Returns:
            是否成功
        """
        return cls._get_instance().home(timeout)
    
    @classmethod
    def stop(cls):
        """停止当前运动"""
        cls._get_instance().stop()
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


# 导出全局单例
lift = _LiftSingleton
