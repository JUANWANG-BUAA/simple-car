"""
达妙电机控制模块 - 带全局单例

Usage:
    from damiao import motors
    
    # 直接使用单例
    motors.set_pos('yaw', 15)           # 15度
    motors.set_pos('pitch', -10, vel=5)  # -10度，速度5度/秒
    motors.set_multi({'yaw': 15, 'pitch': -10})
    
    pos = motors.get_pos('yaw')         # 获取当前角度
    all_pos = motors.get_all_pos()      # 获取所有轴角度
    
    # 或使用控制器类自定义实例
    from damiao import MotorController, DmActData, DM_Motor_Type, Control_Mode
    configs = [DmActData(...)]
    with MotorController(configs) as ctrl:
        ctrl.set_pos_vel(0x001, 0.5, 0.2)
"""
import platform
import math
import threading
from typing import Dict, Optional, ClassVar
from .enums import DM_Motor_Type, Control_Mode
from .config import CanId, Commands, Defaults, LIMIT_PARAMS, CAN_CHANNEL, BITRATE, DmActData
from .controller import MotorController

__all__ = ['DM_Motor_Type', 'Control_Mode', 'CanId', 'Commands', 'Defaults', 
           'LIMIT_PARAMS', 'CAN_CHANNEL', 'BITRATE', 'DmActData', 
           'MotorController', 'motors']


# ==================== 全局单例 ====================

class _MotorsSingleton:
    """电机控制单例包装器（线程安全）"""
    _instance: Optional[MotorController] = None
    _lock = threading.Lock()  # 单例创建锁
    _axis_map = {'yaw': 0x001, 'pitch': 0x002, 'roll': 0x003}
    _vel_default = 0.5  # rad/s
    
    @classmethod
    def _get_instance(cls):
        if cls._instance is None:
            with cls._lock:
                # 双重检查锁定
                if cls._instance is None:
                    configs = [
                        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701),
                        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x002, 0x702),
                        DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x003, 0x703),
                    ]
                    sim = platform.system() == 'Windows'
                    cls._instance = MotorController(configs, simulation=sim)
        return cls._instance
    
    @classmethod
    def set_pos(cls, axis: str, degrees: float, velocity: Optional[float] = None) -> bool:
        """
        设置电机位置
        
        Args:
            axis: 'yaw', 'pitch', 或 'roll'
            degrees: 目标角度(度), 范围由电机限制决定(通常±45°)
            velocity: 速度(度/秒)，None使用默认值
        
        Returns:
            是否设置成功
        
        Example:
            >>> motors.set_pos('yaw', 15)           # 转到15度
            >>> motors.set_pos('pitch', -10, vel=5)  # -10度，速度5度/秒
        """
        can_id = cls._axis_map.get(axis)
        if not can_id:
            print(f'[Motors ERR] Unknown axis: {axis}')
            return False
        
        
        
        pos_rad = math.radians(degrees)
        vel_rad = math.radians(velocity) if velocity else cls._vel_default
        
        return cls._get_instance().set_pos_vel(can_id, pos_rad, vel_rad)
    
    @classmethod
    def set_multi(cls, positions: Dict[str, float], velocity: Optional[float] = None):
        """
        批量设置多个轴位置
        
        Args:
            positions: {'yaw': 15, 'pitch': -10, ...}
            velocity: 统一速度
        """
        for axis, deg in positions.items():
            cls.set_pos(axis, deg, velocity)
    
    @classmethod
    def get_pos(cls, axis: str) -> Optional[float]:
        """
        获取当前角度(度)
        
        Args:
            axis: 'yaw', 'pitch', 或 'roll'
        
        Returns:
            当前角度(度)，失败返回None
        """
        can_id = cls._axis_map.get(axis)
        if not can_id:
            print(f'[Motors ERR] Unknown axis: {axis}')
            return None
        
        status = cls._get_instance().get_status(can_id)
        if status:
            return math.degrees(status['position'])
        return None
    
    @classmethod
    def get_vel(cls, axis: str) -> Optional[float]:
        """获取当前速度(度/秒)"""
        can_id = cls._axis_map.get(axis)
        if not can_id:
            return None
        
        status = cls._get_instance().get_status(can_id)
        if status:
            return math.degrees(status['velocity'])
        return None
    
    @classmethod
    def get_all_pos(cls) -> Dict[str, Optional[float]]:
        """获取所有轴位置"""
        return {axis: cls.get_pos(axis) for axis in cls._axis_map}
    
    @classmethod
    def home(cls, axes=None):
        """回零位"""
        axes = axes or ['yaw', 'pitch', 'roll']
        for axis in axes:
            cls.set_pos(axis, degrees=0, velocity=20)
    
    @classmethod
    def stop(cls):
        """停止所有电机"""
        cls._get_instance().stop()
    
    @classmethod
    def close(cls):
        """关闭控制器（线程安全）"""
        with cls._lock:
            if cls._instance:
                cls._instance.close()
                cls._instance = None


# 导出全局单例
motors = _MotorsSingleton
