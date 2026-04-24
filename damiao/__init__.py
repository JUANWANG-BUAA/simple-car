"""
达妙电机控制模块 - 带全局单例

Usage:
    from damiao import motors
    
    # 直接使用单例（无日志，使用print）
    motors.set_pos('yaw', 15)
    
    # 使用外部日志
    from logger import Logger
    log = Logger()
    motors.set_logger(log.module('damiao'))
    
    # 或使用控制器类自定义实例
    from damiao import MotorController
    from logger import Logger
    log = Logger()
    with MotorController(configs, logger=log.module('damiao')) as ctrl:
        ctrl.set_pos_vel(0x001, 0.5, 0.2)
"""
import platform
import math
import threading
from typing import Dict, Optional, Any
from .enums import DM_Motor_Type, Control_Mode
from .config import CanId, Commands, Defaults, LIMIT_PARAMS, CAN_CHANNEL, BITRATE, DmActData, GimbalLimits
from .controller import MotorController

__all__ = ['DM_Motor_Type', 'Control_Mode', 'CanId', 'Commands', 'Defaults', 
           'LIMIT_PARAMS', 'CAN_CHANNEL', 'BITRATE', 'DmActData', 
           'MotorController', 'motors', 'set_damiao_logger', 'configure_damiao_runtime']


# ==================== 全局单例 ====================

class _MotorsSingleton:
    """电机控制单例包装器（线程安全）"""
    _instance: Optional[MotorController] = None
    _lock = threading.Lock()  # 单例创建锁
    _axis_map = {'yaw': 0x001, 'pitch': 0x002, 'roll': 0x003}
    _vel_default = 0.5  # rad/s
    _logger: Optional[Any] = None  # 外部日志接口
    _force_simulation: Optional[bool] = None
    _auto_sim_fallback: bool = True
    
    @classmethod
    def set_logger(cls, logger):
        """设置日志接口"""
        cls._logger = logger
        # 如果实例已存在，更新其日志
        if cls._instance:
            cls._instance.log = logger
    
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
                    sim = (
                        cls._force_simulation
                        if cls._force_simulation is not None
                        else platform.system() == 'Windows'
                    )
                    cls._instance = MotorController(
                        configs,
                        simulation=sim,
                        auto_sim_fallback=cls._auto_sim_fallback,
                        logger=cls._logger,
                    )
        return cls._instance

    @classmethod
    def configure_runtime(
        cls,
        *,
        force_simulation: Optional[bool],
        auto_sim_fallback: bool,
    ):
        with cls._lock:
            if cls._instance is not None:
                raise RuntimeError("Cannot configure damiao runtime after initialization")
            cls._force_simulation = force_simulation
            cls._auto_sim_fallback = auto_sim_fallback

    @classmethod
    def _get_motor_id(cls, axis: str):
        """获取电机 CAN ID，失败返回 None"""
        can_id = cls._axis_map.get(axis)
        if not can_id:
            cls._get_instance().log.error(f'Unknown axis: {axis}')
        return can_id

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
            >>> motors.set_pos('yaw', 15)                # 转到15度
            >>> motors.set_pos('pitch', -10, velocity=5)  # -10度，速度5度/秒
        """
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return False
        
        # 根据轴类型应用角度限制（与老代码integrate/remoteCtl.py保持一致）
        if axis == 'yaw':
            degrees = max(GimbalLimits.YAW_MIN_DEG, min(GimbalLimits.YAW_MAX_DEG, degrees))
        elif axis in ('pitch', 'roll'):
            degrees = max(GimbalLimits.PITCH_MIN_DEG, min(GimbalLimits.PITCH_MAX_DEG, degrees))
        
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
        """获取当前角度(度) - 返回缓存值"""
        can_id = cls._get_motor_id(axis)
        if not can_id:
            return None
        status = cls._get_instance().get_status(can_id)
        if status:
            return math.degrees(status['position'])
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
    def enable(cls):
        """使能所有电机（不关闭CAN连接，用于手动重启）"""
        cls._get_instance().enable()
    
    @classmethod
    def disable(cls):
        """禁用所有电机（不关闭CAN连接，用于手动停止）"""
        cls._get_instance().disable()
    
    @classmethod
    def is_enabled(cls):
        """获取电机使能状态"""
        return cls._get_instance().is_enabled()
    
    @classmethod
    def close(cls):
        """关闭控制器（线程安全）"""
        with cls._lock:
            if cls._instance:
                cls._instance.close()
                cls._instance = None


# 导出全局单例
motors = _MotorsSingleton

def set_damiao_logger(logger):
    """设置damiao模块的日志接口
    
    Args:
        logger: 日志接口，需有 info/debug/warning/error/state/sensor/can_tx/can_rx 方法
        
    Example:
        from log import Logger
        from damiao import set_damiao_logger
        
        session = Logger("test")
        set_damiao_logger(session.module('damiao'))
    """
    _MotorsSingleton.set_logger(logger)


def configure_damiao_runtime(*, force_simulation: Optional[bool], auto_sim_fallback: bool):
    """Configure singleton runtime mode before first initialization."""
    _MotorsSingleton.configure_runtime(
        force_simulation=force_simulation,
        auto_sim_fallback=auto_sim_fallback,
    )
