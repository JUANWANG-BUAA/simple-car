"""
升降系统枚举类型
"""
from enum import IntEnum


class ControlMode(IntEnum):
    """控制模式"""
    RELATIVE = 0  # 相对位置模式
    ABSOLUTE = 1  # 绝对位置模式
