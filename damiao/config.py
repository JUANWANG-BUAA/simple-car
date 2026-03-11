"""
达妙电机配置
"""
from dataclasses import dataclass
from .enums import DM_Motor_Type, Control_Mode


# CAN总线配置
CAN_CHANNEL = 'can3'
BITRATE = 250000


# CAN ID定义
class CanId:
    """CAN ID定义"""
    MOTOR_YAW = 0x001
    MOTOR_PITCH = 0x002
    MOTOR_ROLL = 0x003
    MASTER_YAW = 0x701
    MASTER_PITCH = 0x702
    MASTER_ROLL = 0x703
    CMD_OFFSET = 0x100


# 电机限制参数 [最大位置rad, 最大速度rad/s, 最大力矩Nm]
LIMIT_PARAMS = [
    [12.566, 50, 5],      # DM3507
    [12.5, 30, 10],       # DM4310
    [12.5, 50, 10],       # DM4310_48V
    [12.5, 10, 28],       # DM4340
    [12.5, 20, 28],       # DM4340_48V
    [12.5, 45, 12],       # DM6006
    [12.566, 20, 120],    # DM6248
    [12.5, 45, 20],       # DM8006
    [12.5, 45, 54],       # DM8009
    [12.5, 25, 200],      # DM10010L
    [12.5, 20, 200],      # DM10010
    [12.5, 280, 1],       # DMH3510
    [12.5, 2000, 2],      # DMG6220
    [12.5, 45, 10],       # DMS3519
]


# 控制命令
class Commands:
    """控制命令字节"""
    ENABLE = 0xFC
    DISABLE = 0xFD


# 默认值
class Defaults:
    """默认参数"""
    VELOCITY = 0.5  # rad/s (~28.6 deg/s)


@dataclass
class DmActData:
    """电机配置数据"""
    motor_type: DM_Motor_Type
    mode: Control_Mode
    can_id: int
    mst_id: int
