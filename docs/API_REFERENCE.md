# SimpleCar API Reference

## HTTP API

### Base URL
```
http://localhost:8000
```

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/state` | 获取当前系统状态 |
| POST | `/api/emergency_stop` | 紧急停止所有子系统 |
| GET | `/api/logs` | 获取日志文件列表 |
| GET | `/api/logs/{path}` | 读取指定日志文件内容 |
| GET | `/api/sequences` | 获取可用序列文件列表 |

---

## WebSocket API

### Connection
```
ws://localhost:8000/ws
```

### Client → Server Messages

#### 云台控制
```json
{"type": "gimbal.set_multi", "data": {"positions": {"yaw": 10, "pitch": -5, "roll": 0}, "velocity": 5}}
{"type": "gimbal.home"}
{"type": "gimbal.stop"}
{"type": "gimbal.enable"}
{"type": "gimbal.disable"}
```

#### 升降控制
```json
{"type": "lift.move_to", "data": {"position_mm": 500, "speed": 500}}
{"type": "lift.home"}
{"type": "lift.stop"}
{"type": "lift.enable"}
{"type": "lift.disable"}
```

#### 底盘控制
```json
{"type": "chassis.move", "data": {"direction": "forward", "speed": 0.5, "steering": 0}}
{"type": "chassis.move", "data": {"direction": "backward", "speed": 0.3, "steering": 15}}
{"type": "chassis.stop"}
{"type": "chassis.reset_odometry"}
```

#### 序列执行
```json
{"type": "sequence.run", "data": {"file": "SequenceExample.json"}}
{"type": "sequence.stop"}
{"type": "sequence.status"}
```

#### 统一使能管理
```json
{"type": "enable_all"}
{"type": "disable_all"}
{"type": "get_enabled_status"}
```

### Server → Client Messages

#### 状态广播 (20Hz)
```json
{
  "type": "state.update",
  "data": {
    "gimbal": {"yaw": 10.5, "pitch": -5.2, "roll": 0.0, "enabled": true},
    "lift": {"position_mm": 250.0, "target_mm": 250.0, "speed": 0, "enabled": true},
    "chassis": {"speed": 0.0, "steering": 0.0, "gear": "P", "battery_voltage": 48.0, "battery_soc": 80},
    "timestamp": 1234567890.123
  }
}
```

#### 序列执行进度
```json
{"type": "sequence.update", "data": {"status": "progress", "progress": 50}}
{"type": "sequence.update", "data": {"status": "completed"}}
{"type": "sequence.update", "data": {"status": "error", "error": "File not found"}}
```

#### 紧急停止
```json
{"type": "emergency_stop", "data": {"reason": "User triggered"}}
```

---

## Python API

### Hardware Modules

#### chassis (底盘控制)
```python
from chassis import chassis, Gear

# 运动控制
chassis.forward(speed=0.5, duration=2.0)  # 前进
chassis.backward(speed=0.3, duration=1.0)    # 后退
chassis.stop()                                # 停止
chassis.turn_left(angle=15, duration=1.0)   # 左转
chassis.turn_right(angle=-15)                # 右转

# 状态查询
battery = chassis.get_battery()   # {'voltage': 48.0, 'current': 0.0, 'soc': 80, ...}
wheels = chassis.get_wheels()     # {'FL': {'speed': 0, 'pulse': 0}, ...}
state = chassis.get_state()       # {'gear': 'P', 'speed': 0.0, 'steering': 0.0}
odom = chassis.get_odometry()    # {'x': 0.0, 'y': 0.0, 'theta': 0.0, 'distance': 0.0}

# 里程计
chassis.reset_odometry()
```

#### damiao (云台控制)
```python
from damiao import motors

# 位置控制
motors.set_pos('yaw', 10.5)                    # 设置 yaw 角度
motors.set_pos('pitch', -5, velocity=10)     # 设置 pitch 角度 (带速度)
motors.set_multi({'yaw': 10, 'pitch': -5, 'roll': 0}, velocity=5)  # 批量设置

# 状态查询
pos = motors.get_pos('yaw')         # 获取缓存位置 (度)
pos = motors.query_pos('yaw')        # 主动查询位置 (度)
vel = motors.get_vel('yaw')          # 获取速度 (度/秒)
all_pos = motors.get_all_pos()       # 获取所有轴位置

# 控制
motors.home()    # 回零位
motors.stop()    # 停止
motors.enable()  # 使能
motors.disable() # 失能
enabled = motors.is_enabled()  # 查询使能状态
```

#### lift (升降控制)
```python
from lift import lift, mm_to_pulse, pulse_to_mm

# 运动控制
lift.up(distance=100000)           # 上升 (相对移动)
lift.down(distance=100000)          # 下降 (相对移动)
lift.move_to(500000)                # 移动到绝对位置 (脉冲)
lift.move_to(mm_to_pulse(500))      # 移动到绝对位置 (毫米)
lift.home()                          # 归零
lift.stop()                          # 停止

# 状态查询
position = lift.get_position()      # 获取缓存位置 (脉冲)
target = lift.get_target()          # 获取目标位置 (脉冲)
enabled = lift.is_enabled()         # 查询使能状态

# 单位转换
pulses = mm_to_pulse(500)          # 毫米转脉冲
mm = pulse_to_mm(pulses)            # 脉冲转毫米
```

---

## CAN ID Reference

| Subsystem | CAN ID | Description |
|-----------|--------|-------------|
| 底盘发送 | 0x98C4D2D0 | 底盘控制命令 |
| 电池信息 | 0x18C4E1EF | 电池电压/电流/容量 |
| 电池标志 | 0x18C4E2EF | 电池保护状态/SOC/温度 |
| 左前轮 | 0x18C4D6EF | 左前轮速反馈 |
| 左后轮 | 0x18C4D7EF | 左后轮速反馈 |
| 右后轮 | 0x18C4D8EF | 右后轮速反馈 |
| 右前轮 | 0x18C4D9EF | 右前轮速反馈 |
| 云台发送 | 0x101/0x102/0x103 | 云台电机控制 (yaw/pitch/roll) |
| 云台接收 | 0x701/0x702/0x703 | 云台电机反馈 |
| 升降 | 0x601 | 升降驱动器 SDO |

---

## 日志文件结构

```
log_file/
└── web/
    └── {session_name}/
        ├── meta.json                 # 会话元信息
        ├── chassis/
        │   ├── app.log              # 应用日志
        │   ├── can.log              # CAN 通信日志
        │   ├── state.log            # 状态变化日志
        │   └── sensor.log            # 传感器数据日志
        ├── damiao/
        │   ├── app.log
        │   ├── can.log
        │   ├── state.log
        │   └── sensor.log
        ├── lift/
        │   ├── app.log
        │   ├── can.log
        │   ├── state.log
        │   └── sensor.log
        └── hardware/
            ├── app.log
            ├── can.log
            ├── state.log
            └── sensor.log
```
