"""
底盘系统枚举类型
"""
from enum import IntEnum


class Gear(IntEnum):
    """档位枚举"""
    P = 0x01  # 驻车档
    R = 0x02  # 后退档
    N = 0x03  # 空档
    D = 0x04  # 前进档
