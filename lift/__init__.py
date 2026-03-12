"""
升降控制模块 - 带全局单例

Usage:
    from lift import lift, mm_to_pulse, m_to_pulse
    
    # 直接使用单例
    lift.up(distance=10000)       # 相对上升 10000 脉冲 (10mm)
    lift.down(distance=5000)      # 相对下降 5000 脉冲 (5mm)
    
    # 使用单位转换函数
    lift.up(distance=mm_to_pulse(10))   # 上升 10mm
    lift.move_to(position=m_to_pulse(0.1))  # 移动到 0.1m (100mm)
    
    # 绝对模式
    lift.move_to(position=20000)  # 移动到绝对位置 (20mm)
    
    pos = lift.query()            # 查询当前位置 (脉冲)
    pos = lift.get_position()     # 获取缓存位置 (脉冲)
    
    # 或使用控制器类自定义实例
    from lift import LiftController, ControlMode
    with LiftController(mode=ControlMode.ABSOLUTE) as ctrl:
        ctrl.move_to(10000)       # 移动到 10000 脉冲 (10mm)

单位说明：
    - 1000 脉冲 = 1 mm
    - 1,000,000 脉冲 = 1 m
"""
import platform
from typing import Optional
from .enums import ControlMode
from .config import CanId, SDOCommands, ControlParams, Units, CAN_CHANNEL, BITRATE
from .controller import LiftController

__all__ = ['ControlMode', 'CanId', 'SDOCommands', 'ControlParams', 'Units', 
           'CAN_CHANNEL', 'BITRATE', 'LiftController', 'lift',
           # 脉冲/mm/m 换算辅助函数
           'mm_to_pulse', 'pulse_to_mm', 'm_to_pulse', 'pulse_to_m']


def mm_to_pulse(mm: float) -> int:
    """
    毫米转脉冲
    
    Args:
        mm: 毫米值
    
    Returns:
        脉冲数
    
    Example:
        >>> mm_to_pulse(10)    # 10mm
        10000
        >>> mm_to_pulse(5.5)   # 5.5mm
        5500
    """
    return int(mm * Units.PULSES_PER_MM)


def pulse_to_mm(pulse: int) -> float:
    """
    脉冲转毫米
    
    Args:
        pulse: 脉冲数
    
    Returns:
        毫米值
    
    Example:
        >>> pulse_to_mm(10000)  # 10000脉冲
        10.0
        >>> pulse_to_mm(5000)   # 5000脉冲
        5.0
    """
    return pulse * Units.MM_PER_PULSE


def m_to_pulse(m: float) -> int:
    """
    米转脉冲
    
    Args:
        m: 米值
    
    Returns:
        脉冲数
    
    Example:
        >>> m_to_pulse(1.0)     # 1m
        1000000
        >>> m_to_pulse(0.5)     # 0.5m
        500000
        >>> m_to_pulse(0.001)   # 1mm
        1000
    """
    return int(m * Units.PULSES_PER_M)


def pulse_to_m(pulse: int) -> float:
    """
    脉冲转米
    
    Args:
        pulse: 脉冲数
    
    Returns:
        米值
    
    Example:
        >>> pulse_to_m(1000000)  # 1000000脉冲
        1.0
        >>> pulse_to_m(500000)   # 500000脉冲
        0.5
    """
    return pulse / Units.PULSES_PER_M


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
    def home(cls, timeout: float = 5.0, wait: bool = True):
        """
        回零位(仅绝对模式有效)
        
        Args:
            timeout: 超时时间
            wait: 是否等待到位
        
        Returns:
            是否成功
        """
        if wait:
            return cls._get_instance().home(timeout)
        else:
            # 如果不等待，直接调用 move_to(0, wait=False)
            return cls._get_instance().move_to(0, timeout=timeout, wait=False)
    
    @classmethod
    def stop(cls):
        """停止当前运动"""
        cls._get_instance().stop()
    
    @classmethod
    def set_mode(cls, mode: ControlMode):
        """
        切换控制模式（会重新初始化驱动器）
        
        Args:
            mode: ControlMode.RELATIVE 或 ControlMode.ABSOLUTE
        
        Note:
            切换模式会关闭当前连接并重新初始化，所有状态归零
        """
        if cls._mode != mode:
            print(f'[Lift] Switching mode from {cls._mode.name} to {mode.name}')
            cls.close()
            cls._mode = mode
            # 下次 get() 会自动创建新实例
    
    @classmethod
    def get_mode(cls):
        """获取当前模式"""
        return cls._mode
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


"""
模式切换说明：
----------------
升降系统支持两种控制模式，但不能在运行中直接切换：

1. 相对模式 (RELATIVE, mode=0) - 默认
   - 适用场景：上升/下降固定距离
   - 示例：lift.up(distance=10000)  # 从当前位置上升10mm
   - 特点：不需要知道绝对零位，增量运动

2. 绝对模式 (ABSOLUTE, mode=1)
   - 适用场景：定位到特定高度、回零位
   - 示例：lift.move_to(20000)  # 移动到20mm位置
   - 特点：需要预先设定零位，定位精确

为什么不能直接切换？
- 两种模式需要不同的 CANopen SDO 初始化序列
- 驱动器状态机需要重新配置（涉及控制字 0x6040 的状态转换）
- 相对模式不需要零位参考，绝对模式必须知道零位

如何切换模式？
# 方法1：创建新实例（推荐）
from lift import LiftController, ControlMode
lift_abs = LiftController(mode=ControlMode.ABSOLUTE)

# 方法2：使用单例的 set_mode()（会自动重新初始化）
from lift import lift
lift.set_mode(ControlMode.ABSOLUTE)  # 会关闭并重新初始化驱动器

脉冲与毫米/米换算：
----------------
1000 脉冲 = 1 mm
1,000,000 脉冲 = 1 m

常用值：
- 1000    = 1 mm    (微调)
- 5000    = 5 mm    (小调整)
- 10000   = 10 mm   (默认步长)
- 50000   = 50 mm   (中等距离)
- 100000  = 100 mm  (长距离)
- 1000000 = 1 m     (超长距离)

辅助函数：
- mm_to_pulse(mm): 毫米转脉冲
- pulse_to_mm(pulse): 脉冲转毫米
- m_to_pulse(m): 米转脉冲
- pulse_to_m(pulse): 脉冲转米
"""

# 导出全局单例
lift = _LiftSingleton
