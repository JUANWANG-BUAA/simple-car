"""
底盘系统配置
"""

# CAN总线配置
CAN_CHANNEL = 'can2'
BITRATE = 500000

# CAN帧ID定义
class CanId:
    """CAN ID定义"""
    TX_CMD_ID = 0x98C4D2D0       # 控制命令发送ID
    RX_BATTERY_INFO = 0x18C4E1EF  # 电池基本信息
    RX_BATTERY_FLAG = 0x18C4E2EF  # 电池状态标志
    RX_WHEEL_FL = 0x18C4D6EF      # 左前轮
    RX_WHEEL_RL = 0x18C4D7EF      # 左后轮
    RX_WHEEL_RR = 0x18C4D8EF      # 右后轮
    RX_WHEEL_FR = 0x18C4D9EF      # 右前轮


# 控制参数
class ControlParams:
    """控制参数"""
    SPEED_PRECISION = 0.001       # 速度精度 (m/s)
    STEERING_PRECISION = 0.01     # 转向角精度 (度)
    STEERING_LIMIT = 32.0         # 转向角软限位 (度)
    MAX_SPEED_VALUE = 65535       # 最大速度值
    ALIVE_COUNTER_MAX = 15        # Alive计数器最大值


# 默认值
class Defaults:
    """默认参数"""
    SPEED = 0.5                   # 默认速度 (m/s)
    STEERING_ANGLE = 15.0         # 默认转向角 (度)
    DURATION = 1.0                # 默认持续时间 (秒)
    SEND_INTERVAL = 0.01          # 命令发送间隔 (秒)
