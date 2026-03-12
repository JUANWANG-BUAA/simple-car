std_msgs/Header header

# GPS数据
float64 lon          # 经度
float64 lat          # 纬度
float64 alt          # 高度
uint8 roadtype       # 道路属性
uint8 lanetype       # 当前车道|总车道(4|4)
float64 heading      # 航向角
float64 pitch        # 俯仰角
float64 roll         # 横滚角
float64 pitchrate    # 俯仰角速率
float64 rollrate     # 横滚角速率
float64 yawrate      # 偏航角速率
float64 accx         # X加速度
float64 accy         # Y加速度
float64 accz         # Z加速度
float64 vnspeed      # 北向速度
float64 vespeed      # 东向速度
float64 velocity     # 速度
uint8 status         # 导航状态
uint8 rawstatus      # 原始状态
uint8 satenum        # 卫星个数
int64 gpstime        # GPS时间
uint8 isvalid        # 有效位
int64 timestamp      # 时间戳

# IMU数据
float64 angular_velocity_x    # X轴角速度
float64 angular_velocity_y    # Y轴角速度
float64 angular_velocity_z    # Z轴角速度
float64 linear_acceleration_x # X轴线性加速度
float64 linear_acceleration_y # Y轴线性加速度
float64 linear_acceleration_z # Z轴线性加速度