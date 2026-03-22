"""
升降系统配置
"""

# CAN总线配置
CAN_CHANNEL = 'can1'
BITRATE = 250000


# CAN ID定义
class CanId:
    """CAN ID定义"""
    TX_SDO_ID = 0x601    # 发送SDO命令
    RX_SDO_ID = 0x581    # 接收SDO反馈
    IGNORE_ID = 0x701    # 忽略的反馈ID


# SDO命令定义
class SDOCommands:
    """SDO命令字节"""
    # 初始化帧 - 相对模式
    INIT_RELATIVE = [
        [0x2F, 0x60, 0x60, 0x00, 0x08, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x20, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x46, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x47, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x4F, 0x00, 0x00, 0x00],
    ]
    
    # 初始化帧 - 绝对模式
    INIT_ABSOLUTE = [
        [0x2F, 0x60, 0x60, 0x00, 0x08, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x20, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x06, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x07, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x0F, 0x00, 0x00, 0x00],
    ]
    
    # 查询帧
    QUERY = [0x40, 0x64, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00]


# 控制参数
class ControlParams:
    """控制参数"""
    SPEED_MIN = 1
    SPEED_MAX = 1200
    SPEED_DEFAULT = 1000
    DISTANCE_MIN = 10000  # 最小1mm (10000脉冲)
    TOLERANCE_DEFAULT = 50
    QUERY_TIMEOUT = 1.0
    MOVE_TIMEOUT = 60.0    # 增加到60秒，支持长距离移动
    CONTROL_INTERVAL = 0.2
    INIT_FRAME_DELAY = 0.1


# 单位换算
class Units:
    """
    单位换算
    
    升降系统使用脉冲作为位置单位：
    - 10000 脉冲 = 1 mm
    - 10,000,000 脉冲 = 1 m
    
    注意：此标准与 integrate/upDown.py 旧代码保持一致
    (upDown.py 中使用 10000 脉冲 = 1mm)
    
    常用值参考：
    - 10000   (1mm)    - 微调
    - 50000   (5mm)    - 小幅度调整
    - 100000  (10mm)   - 默认步长
    - 500000  (50mm)   - 中等距离
    - 1000000 (100mm)  - 长距离
    - 10000000 (1m)    - 超长距离
    """
    PULSES_PER_MM = 10000   # 10000脉冲 = 1mm
    MM_PER_PULSE = 0.0001   # 1脉冲 = 0.0001mm = 0.1微米
    PULSES_PER_M = 10000000 # 10,000,000脉冲 = 1m


# 位置限制
class PositionLimits:
    """
    位置限制（支持负位置）
    
    负位置允许升降平台下降到零位以下：
    - MIN_POSITION_MM = -500 mm (-0.5m)
    - MAX_POSITION_MM = 1000 mm (1m)
    - HOME_POSITION = 0 mm (零位)
    
    脉冲换算：
    - -500 mm = -5,000,000 脉冲
    - 0 mm = 0 脉冲
    - 1000 mm = 10,000,000 脉冲
    """
    MIN_POSITION_MM = -500      # 最小位置 -500mm (-0.5m)
    MAX_POSITION_MM = 1000      # 最大位置 1000mm (1m)
    HOME_POSITION_MM = 0        # 零位位置 0mm
    
    MIN_POSITION_PULSE = -5000000   # -500mm 对应的脉冲
    MAX_POSITION_PULSE = 10000000   # 1000mm 对应的脉冲
    
    NEGATIVE_RANGE_MM = 500     # 负位置范围 500mm
    TOTAL_RANGE_MM = 1500       # 总范围 1500mm (从-500到1000)
