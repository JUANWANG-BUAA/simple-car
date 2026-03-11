"""
达妙电机枚举类型
"""
from enum import IntEnum


class DM_Motor_Type(IntEnum):
    """电机类型"""
    DM3507 = 0
    DM4310 = 1
    DM4310_48V = 2
    DM4340 = 3
    DM4340_48V = 4
    DM6006 = 5
    DM6248 = 6
    DM8006 = 7
    DM8009 = 8
    DM10010L = 9
    DM10010 = 10
    DMH3510 = 11
    DMG6220 = 12
    DMS3519 = 13


class Control_Mode(IntEnum):
    """控制模式"""
    MIT_MODE = 0x000
    POS_VEL_MODE = 0x100
    VEL_MODE = 0x200
    POS_FORCE_MODE = 0x300
