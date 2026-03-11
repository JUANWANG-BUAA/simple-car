"""
SimpleCar 极简统一 API
功能完整版 - 提供三个系统的全局单例访问
"""
import platform
import math
from typing import Dict, Optional


class _ChassisAPI:
    """底盘控制API"""
    _instance = None
    
    @classmethod
    def get(cls):
        if cls._instance is None:
            from chassis import ChassisController
            sim = platform.system() == 'Windows'
            cls._instance = ChassisController(simulation=sim)
        return cls._instance
    
    @classmethod
    def move(cls, gear, speed, steering_angle=0.0, brake=0):
        """通用移动控制"""
        return cls.get().move(gear, speed, steering_angle, brake)
    
    @classmethod
    def forward(cls, speed=0.5, duration=None):
        """前进"""
        cls.get().forward(speed, duration)
    
    @classmethod
    def backward(cls, speed=0.5, duration=None):
        """后退"""
        cls.get().backward(speed, duration)
    
    @classmethod
    def turn_left(cls, speed=0.3, angle=15.0, duration=None):
        """左转"""
        cls.get().turn_left(speed, angle, duration)
    
    @classmethod
    def turn_right(cls, speed=0.3, angle=-15.0, duration=None):
        """右转"""
        cls.get().turn_right(speed, angle, duration)
    
    @classmethod
    def turn_left_backward(cls, speed=0.3, angle=15.0, duration=None):
        """左后转"""
        cls.get().turn_left_backward(speed, angle, duration)
    
    @classmethod
    def turn_right_backward(cls, speed=0.3, angle=-15.0, duration=None):
        """右后转"""
        cls.get().turn_right_backward(speed, angle, duration)
    
    @classmethod
    def stop(cls, duration=None):
        """停止"""
        cls.get().stop(duration)
    
    @classmethod
    def get_battery(cls):
        """获取电池状态"""
        return cls.get().get_battery()
    
    @classmethod
    def get_wheels(cls):
        """获取轮速状态"""
        return cls.get().get_wheels()
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


class _DamiaoAPI:
    """云台电机API"""
    _instance = None
    _axis_map = {'yaw': 0x001, 'pitch': 0x002, 'roll': 0x003}
    _vel_default = 0.5
    
    @classmethod
    def get(cls):
        if cls._instance is None:
            from damiao import MotorController, DmActData, DM_Motor_Type, Control_Mode
            
            configs = [
                DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701),
                DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x002, 0x702),
                DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x003, 0x703),
            ]
            
            sim = platform.system() == 'Windows'
            cls._instance = MotorController(configs, simulation=sim)
        return cls._instance
    
    @classmethod
    def set_pos(cls, axis: str, degrees: float, velocity: Optional[float] = None):
        """设置电机位置"""
        can_id = cls._axis_map.get(axis)
        if not can_id:
            print(f'[Damiao ERR] Unknown axis: {axis}')
            return False
        
        pos_rad = math.radians(degrees)
        vel_rad = math.radians(velocity) if velocity else cls._vel_default
        
        return cls.get().set_pos_vel(can_id, pos_rad, vel_rad)
    
    @classmethod
    def set_multi(cls, positions: Dict[str, float], velocity: Optional[float] = None):
        """批量设置多个轴位置"""
        for axis, deg in positions.items():
            cls.set_pos(axis, deg, velocity)
    
    @classmethod
    def get_pos(cls, axis: str) -> Optional[float]:
        """获取当前角度(度)"""
        can_id = cls._axis_map.get(axis)
        if not can_id:
            return None
        
        status = cls.get().get_status(can_id)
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
            cls.set_pos(axis, 0)
    
    @classmethod
    def stop(cls):
        """停止所有电机"""
        cls.get().stop()
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


class _LiftAPI:
    """升降系统API"""
    _instance = None
    _mode = 0
    
    @classmethod
    def get(cls):
        if cls._instance is None:
            from lift import LiftController, ControlMode
            
            sim = platform.system() == 'Windows'
            cls._instance = LiftController(
                mode=cls._mode,
                default_speed=1000,
                simulation=sim
            )
        return cls._instance
    
    @classmethod
    def up(cls, distance=100000, speed=None, timeout=5.0, wait=True):
        """上升"""
        return cls.get().up(distance, speed, timeout, wait)
    
    @classmethod
    def down(cls, distance=100000, speed=None, timeout=5.0, wait=True):
        """下降"""
        return cls.get().down(distance, speed, timeout, wait)
    
    @classmethod
    def move_to(cls, position, speed=None, timeout=5.0, wait=True):
        """移动到绝对位置"""
        return cls.get().move_to(position, speed, timeout, wait)
    
    @classmethod
    def query(cls):
        """查询当前位置"""
        return cls.get().query()
    
    @classmethod
    def get_position(cls):
        """获取缓存的位置"""
        return cls.get().get_position()
    
    @classmethod
    def home(cls, timeout=5.0):
        """回零位"""
        return cls.get().home(timeout)
    
    @classmethod
    def stop(cls):
        """停止"""
        cls.get().stop()
    
    @classmethod
    def close(cls):
        """关闭控制器"""
        if cls._instance:
            cls._instance.close()
            cls._instance = None


class chassis:
    """底盘控制"""
    move = _ChassisAPI.move
    forward = _ChassisAPI.forward
    backward = _ChassisAPI.backward
    turn_left = _ChassisAPI.turn_left
    turn_right = _ChassisAPI.turn_right
    turn_left_backward = _ChassisAPI.turn_left_backward
    turn_right_backward = _ChassisAPI.turn_right_backward
    stop = _ChassisAPI.stop
    get_battery = _ChassisAPI.get_battery
    get_wheels = _ChassisAPI.get_wheels
    close = _ChassisAPI.close


class motors:
    """云台电机控制"""
    set_pos = _DamiaoAPI.set_pos
    set_multi = _DamiaoAPI.set_multi
    get_pos = _DamiaoAPI.get_pos
    get_all_pos = _DamiaoAPI.get_all_pos
    home = _DamiaoAPI.home
    stop = _DamiaoAPI.stop
    close = _DamiaoAPI.close


class lift:
    """升降系统控制"""
    up = _LiftAPI.up
    down = _LiftAPI.down
    move_to = _LiftAPI.move_to
    query = _LiftAPI.query
    get_position = _LiftAPI.get_position
    home = _LiftAPI.home
    stop = _LiftAPI.stop
    close = _LiftAPI.close


def close_all():
    """关闭所有控制器"""
    chassis.close()
    motors.close()
    lift.close()
    print('[SimpleCar] All controllers closed')


def get_all_status():
    """获取所有系统状态"""
    return {
        'chassis': {
            'battery': chassis.get_battery(),
            'wheels': chassis.get_wheels(),
        },
        'motors': motors.get_all_pos(),
        'lift': {
            'position': lift.get_position(),
        }
    }
