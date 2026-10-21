# 运行配置说明

这份文档给出答辩和部署时最容易被问到的三类信息：

1. 运行模式如何决定
2. 认证怎样开启
3. 一台新机器最少需要准备哪些环境变量

ROS bridge / KITTI 录制链的完整说明见：

- [../ROS_BRIDGE_DEPLOYMENT.md](../ROS_BRIDGE_DEPLOYMENT.md)
- [ROS_BRIDGE_MIN_DEPLOYMENT.md](./ROS_BRIDGE_MIN_DEPLOYMENT.md)

## 环境变量

项目根目录提供了示例文件：[.env.example](../.env.example)。

`main.py` 不自动读取 `.env`；请在 shell 导出变量，或使用 systemd `EnvironmentFile`。Windows 学习演示直接使用 [快速启动](WINDOWS_QUICKSTART.md) 的 `start.bat`，脚本强制 simulation、关闭 ROS bridge、仅监听本机；保留已有认证 token。

`python main.py --host 127.0.0.1 --port 8001` 可修改监听地址和端口；不传参数时保持 `0.0.0.0:8000`。前端热更新访问 5173，前端构建后的单进程页面访问后端端口。

当前实际使用到的变量如下：

| 变量 | 作用 | 默认值 |
|------|------|--------|
| `SIMPLECAR_HARDWARE_MODE` | 控制硬件运行策略 | Windows / macOS 默认 `simulation`，Linux 默认 `auto` |
| `SIMPLECAR_AUTH_TOKEN` | HTTP / WebSocket Bearer Token | 未设置时关闭认证；`real-strict` 下必填 |
| `SIMPLECAR_ALLOWED_ORIGINS` | 逗号分隔的 CORS 白名单 | 内置本机开发地址 |
| `SIMPLECAR_SENSOR_PROFILE` | 传感器配置档位 | `real` |
| `SIMPLECAR_SENSOR_WORKSPACE` | 传感器工作区 | `/home/nvidia/Documents/camera/src` |
| `SIMPLECAR_SENSOR_BAG_PATH` | rosbag / kitti 数据目录 | `/home/nvidia/Documents/camera/kitti_data` |
| `SIMPLECAR_SENSOR_ROS_PATH` | ROS setup 脚本路径 | `/opt/ros/melodic/setup.bash` |
| `SIMPLECAR_RECORD_BRIDGE_ENABLED` | 是否启用 gimbal/lift ROS bridge | 关闭 |
| `SIMPLECAR_PY2_EXECUTABLE` | sidecar 使用的 Python 2 可执行名 | `python2.7` |

常用但不是每台机器都要改的 bridge 参数：

| 变量 | 作用 | 默认值 |
|------|------|--------|
| `SIMPLECAR_RECORD_BRIDGE_HZ` | bridge 采样频率 | `50` |
| `SIMPLECAR_RECORD_GIMBAL_TOPIC` | 姿态话题名 | `/simplecar/gimbal_attitude` |
| `SIMPLECAR_RECORD_LIFT_TOPIC` | 升降话题名 | `/simplecar/lift_height` |
| `SIMPLECAR_RECORD_BRIDGE_SOCKET` | Unix domain socket 路径 | `/tmp/simplecar_gimbal_lift_bridge.sock` |

## 硬件模式

`SIMPLECAR_HARDWARE_MODE` 支持三个值：

- `simulation`
  CAN 设备与传感器均明确运行软件仿真；Linux 即使已安装 ROS 也不探测/启动 ROS。
- `auto`
  Windows / macOS 上自动走仿真；Linux 上优先真实硬件，必要时允许回退。
- `real-strict`
  禁止仿真兜底，要求真实硬件链路可用，并且必须配置 `SIMPLECAR_AUTH_TOKEN`。

上述 strict 由 CAN 硬件策略与认证边界执行；传感器仍独立探测 ROS 可用性，不能仅凭 strict 或 `degraded=false` 推断真实传感器均在线。传感器需要单独核对其 mode、ROS 图和数据发布。

答辩场景建议：

- 演示 PPT、本地开发和 macOS 开发机：`simulation`
- Jetson 联调：`auto`
- 实车或正式答辩现场：`real-strict`

## 认证策略

当前认证策略已经与运行模式绑定：

- 未设置 `SIMPLECAR_AUTH_TOKEN` 时：
  - `simulation` / `auto` 可以运行
  - `real-strict` 会在后端启动阶段直接失败
- 设置 `SIMPLECAR_AUTH_TOKEN` 后：
  - HTTP 请求需要 `Authorization: Bearer <token>`
  - `/ws` 需要在握手后完成 token 鉴权
  - `/ws/logs` 也受 token 保护

建议：

- 只要连接真实车辆，就配置 token
- token 不要写入代码仓库
- 前端部署时统一通过环境注入，不要手填到源码里

## 常用启动方式

### 1. 本地仿真

```bash
export SIMPLECAR_HARDWARE_MODE=simulation
cd web_backend
python run.py
```

### 2. Linux 自动模式

```bash
export SIMPLECAR_HARDWARE_MODE=auto
export SIMPLECAR_SENSOR_PROFILE=real
cd web_backend
python run.py
```

### 3. 实车严格模式

```bash
export SIMPLECAR_HARDWARE_MODE=real-strict
export SIMPLECAR_AUTH_TOKEN='replace-with-a-long-random-token'
export SIMPLECAR_ALLOWED_ORIGINS='http://127.0.0.1:5173,http://192.168.1.10:5173'
cd web_backend
python run.py
```

### 4. Linux ROS bridge / KITTI 调试

```bash
export SIMPLECAR_HARDWARE_MODE=simulation
export SIMPLECAR_SENSOR_PROFILE=dummy
export SIMPLECAR_SENSOR_WORKSPACE=/path/to/ros_ws/src
export SIMPLECAR_SENSOR_BAG_PATH=/path/to/ros_ws/kitti_data
export SIMPLECAR_RECORD_BRIDGE_ENABLED=1
export SIMPLECAR_PY2_EXECUTABLE=python2.7

./start.sh
```

说明：

- `sensor.start()` 会尝试启动 bridge
- `sensor.record()` 只负责启动 `kitti_recorder`
- 非 Linux、bridge 关闭、或 ROS workspace setup 缺失时，bridge 会被自动跳过

## 启动前检查

进入答辩或现场联调前，至少确认下面几项：

1. `SIMPLECAR_HARDWARE_MODE` 与当前机器用途一致
2. `real-strict` 下已经配置 `SIMPLECAR_AUTH_TOKEN`
3. Linux 机器的 `can1/can2/can3` 已经拉起
4. `SIMPLECAR_ALLOWED_ORIGINS` 已包含实际前端来源
5. 传感器工作区、数据目录、ROS setup 路径存在
6. 如需录制姿态/升降，`SIMPLECAR_RECORD_BRIDGE_ENABLED=1`
7. 如需 ROS sidecar，确认 `SIMPLECAR_PY2_EXECUTABLE` 在目标机器可用

## 推荐的 systemd 环境注入方式

```ini
[Service]
WorkingDirectory=/home/nvidia/SimpleCar/web_backend
Environment=PYTHONPATH=/home/nvidia/SimpleCar
Environment=SIMPLECAR_HARDWARE_MODE=real-strict
Environment=SIMPLECAR_AUTH_TOKEN=replace-with-a-long-random-token
Environment=SIMPLECAR_ALLOWED_ORIGINS=http://127.0.0.1:5173,http://192.168.1.10:5173
ExecStart=/home/nvidia/SimpleCar/venv/bin/python run.py
Restart=always
```

## 为什么这样配置

这套配置的目的不是“功能更多”，而是把三个边界说清楚：

- 仿真和实车是两种不同运行策略
- 实车控制必须能明确启用认证
- 一台新机器的关键运行参数必须可复现
