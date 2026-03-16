"""
达妙电机配置
"""
import math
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


# 云台角度限制（与老代码integrate/remoteCtl.py保持一致）
# Yaw: ±22.5°, Pitch: ±15°, Roll: ±15°
class GimbalLimits:
    """云台角度限制"""
    # 角度限制（度数）
    YAW_MAX_DEG = 22.5              # 偏航角最大 22.5°
    YAW_MIN_DEG = -22.5             # 偏航角最小 -22.5°
    PITCH_MAX_DEG = 15.0            # 俯仰角最大 15°
    PITCH_MIN_DEG = -15.0           # 俯仰角最小 -15°
    ROLL_MAX_DEG = 15.0             # 翻滚角最大 15°
    ROLL_MIN_DEG = -15.0            # 翻滚角最小 -15°
    # 角度限制（弧度）
    YAW_MAX = math.radians(YAW_MAX_DEG)
    YAW_MIN = math.radians(YAW_MIN_DEG)
    PITCH_MAX = math.radians(PITCH_MAX_DEG)
    PITCH_MIN = math.radians(PITCH_MIN_DEG)
    ROLL_MAX = math.radians(ROLL_MAX_DEG)
    ROLL_MIN = math.radians(ROLL_MIN_DEG)


# 电机限制参数 [最大位置rad, 最大速度rad/s, 最大力矩Nm]
# 注意：实际角度限制由GimbalLimits控制，这里保持较大值以兼容硬件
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
