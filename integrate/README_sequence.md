# 数据采集车序列执行器 (Data Collection Vehicle Sequence Executor)


步骤1：创建udev规则

创建文件 /etc/udev/rules.d/99-pcan.rules，内容如下：
bash

# 根据USB端口固定PCAN-USB设备的CAN接口名称
SUBSYSTEM=="net", ACTION=="add", DRIVERS=="peak_usb", KERNELS=="1-3.2.1", NAME="can3"
SUBSYSTEM=="net", ACTION=="add", DRIVERS=="peak_usb", KERNELS=="1-3.2.2", NAME="can2"

这个序列执行器可以根据JSON时序文件自动控制数据采集车的所有运动系统，包括：
- 🚗 车辆移动控制 (Vehicle Movement Control)
- 🎭 云台角度控制 (Gimbal Angle Control) 
- ⬆️ 升降高度控制 (Lift Height Control)

## 功能特性 (Features)

- ✅ **时序控制**: 根据JSON文件中的时间点精确控制各个系统
- ✅ **并行执行**: 车辆、云台、升降系统可以同时运动
- ✅ **模块化设计**: 支持单独测试各个子系统
- ✅ **错误处理**: 具备完整的异常处理和恢复机制
- ✅ **模拟模式**: 在硬件不可用时提供模拟执行

## 系统依赖 (Dependencies)

### 硬件模块
- `upDown.py` - 升降系统控制 (CANController)
- `damiao.py` - 云台电机控制 (MotorController) 
- `vehicleCtl.py` - 车辆运动控制 (Vehicle functions)

### CAN总线配置
- **can1**: 升降系统 (波特率: 250000)
- **can3**: 云台电机 (波特率: 250000) 
- **can2**: 车辆控制 (波特率: 500000)

## JSON序列文件格式 (JSON Sequence Format)

```json
{
  "timeline": [
    {
      "time": 0,
      "car": {
        "speed": 0.1,
        "direction": "forward",
        "steering": 0
      },
      "gimbal": {
        "yaw": 0,
        "pitch": 0,
        "roll": 0,
        "height": -2.5
      }
    },
    {
      "time": 10,
      "car": {
        "speed": 0.1,
        "direction": "backward",
        "steering": 0
      },
      "gimbal": {
        "yaw": 15,
        "pitch": -15,
        "roll": 15,
        "height": 0.7
      }
    },
    {
      "time": 20,
      "car": {
        "speed": 0.2,
        "direction": "forward",
        "steering": 25
      },
      "gimbal": {
        "yaw": -15,
        "pitch": 15,
        "roll": -15,
        "height": -1.0
      }
    }
      ,
      {
        "time": 30,
        "car": {
          "speed": 0.15,
          "direction": "forward",
          "steering": -20
        },
        "gimbal": {
          "yaw": 20,
          "pitch": 0,
          "roll": 10,
          "height": 1.2
        }
      },
      {
        "time": 40,
        "car": {
          "speed": 0.05,
          "direction": "backward",
          "steering": 10
        },
        "gimbal": {
          "yaw": 0,
          "pitch": -25,
          "roll": 0,
          "height": -2.0
        }
      }
  ]
}

```

### 参数说明
- **time**: 时间点 (秒)
- **"car": {
          "speed": 0.05, 米/秒
          "direction": "backward", 方向
          "steering": 10 角度
        },
- **gimbal.yaw/pitch/roll**: 云台角度 (度) 
roll range is -20~20 degrees
others -30 ~30 degrees
- **gimbal.height**: 升降高度 (分米)

## 使用方法 (Usage)

### 1. 基本使用
```bash
python3 sequence_executor.py SequenceExample.json --log-all-off 
```

### 2. 使用测试脚本
```bash
python3 test_sequence.py
```

### 3. 代码中使用
```python
from sequence_executor import SequenceExecutor

with SequenceExecutor("your_sequence.json") as executor:
    executor.run_sequence()
```

## 各子系统测试 (Subsystem Testing)

### 升降系统测试
```bash
python3 test_lift.py
```
- 测试相对位置模式和绝对位置模式
- 支持正负距离移动
- 自动分步执行大距离移动

### 云台系统测试  
```bash
python3 damiao.py
```
- 测试偏航、俯仰、翻滚角度控制
- 支持位置-速度控制模式

### 车辆系统测试
```bash
python3 vehicleCtl.py
```
- 测试前进、后退、转弯功能
- 监控CAN总线反馈信息

## 系统配置 (Configuration)

### 云台电机ID配置
- **偏航角(Yaw)**: CAN ID = 0x001, MST ID = 0x701
- **俯仰角(Pitch)**: CAN ID = 0x002, MST ID = 0x702  
- **翻滚角(Roll)**: CAN ID = 0x003, MST ID = 0x703

### 升降系统配置
- **模式**: 绝对位置模式 (mode=1)
- **转换比例**: 1米 = 10000脉冲 (可调整)

### 车辆控制配置
- **默认速度**: 1.0 m/s
- **转向角度限制**: ±30度
- **最小移动距离**: 0.1米

## 安全特性 (Safety Features)

- **紧急停止**: 按Ctrl+C可立即停止所有运动
- **角度限制**: 云台角度自动限制在安全范围内
- **速度限制**: 车辆速度限制在安全范围内
- **容错机制**: 硬件故障时自动切换到模拟模式

## 故障排除 (Troubleshooting)

### 常见问题

1. **CAN总线连接失败**
   ```
   解决方案: 检查CAN接口配置，确保硬件连接正常
   sudo ifconfig can1 down
   sudo ip link set can1 type can bitrate 250000
   sudo ifconfig can1 up
   
   sudo ifconfig can2 down
   sudo ip link set can2 type can bitrate 500000
   sudo ifconfig can2 up
   
   sudo ifconfig can3 down
   sudo ip link set can3 type can bitrate 250000
   sudo ifconfig can3 up
   ```

2. **模块导入失败**
   ```
   解决方案: 确保所有依赖模块在同一目录中
   检查python路径和模块权限
   ```

3. **序列执行中断**
   ```
   解决方案: 检查JSON格式是否正确
   确认时间点按升序排列
   ```

## 日志和调试 (Logging & Debugging)

- 详细的执行日志显示每个步骤的状态
- 错误信息包含具体的故障原因
- 支持模拟模式进行功能验证

## 扩展功能 (Extensions)

可以通过修改以下文件添加新功能：
- `sequence_executor.py` - 主要控制逻辑
- `SequenceExample.json` - 序列模板
- 各个硬件控制模块

## 版本信息 (Version Info)

- **创建日期**: 2025-10-24
- **版本**: 1.0.0
- **兼容性**: Python 3.6+

