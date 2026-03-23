# SimpleCar - AI Agent Knowledge Base

**Project:** Data Collection Vehicle Control System (数据采集车控制系统)  
**Language:** Chinese (zh-CN) / English  
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows (Simulation Mode)

---

## 1. Project Overview

SimpleCar is a Python-based control system for an automated data collection vehicle platform. It manages four main subsystems via CAN bus communication:

- **Chassis (底盘/车辆控制)**: Vehicle movement, steering, speed control, battery monitoring, wheel speed feedback, and odometry tracking
- **Damiao (达妙/云台控制)**: 3-axis gimbal stabilization (Yaw/Pitch/Roll) using DM10010L servo motors
- **Lift (升降控制)**: Vertical height adjustment for sensor platform with relative/absolute position modes
- **Sensors (传感器管理)**: ROS-based sensor node management with simulation mode support (GPS, Camera, ZED2, LiDAR)

### Key Capabilities

- Real-time manual control via web interface (Vue.js + FastAPI) - `web_frontend/` and `web_backend/`
- Automated sequence execution from JSON timeline files - `orchestrator/core.py`
- **Sequence Editor** - Visual JSON timeline editor in web interface
- **Simulation mode** for testing without hardware (auto-detected on Windows)
- **Colorful logging system** with ANSI colors (`log/`)
  - Backend log aggregation in `backend/` module
  - HTTP/WebSocket request logging
  - Frontend colorful log display (module names, numbers, status words)
  - Reverse log order (newest first)
  - Flush button for manual refresh
  - Real-time log streaming via WebSocket (`/ws/logs`)
- **Modular motor control packages** with thread-safe singletons (`chassis/`, `damiao/`, `lift/`)
- **Odometer functionality** for tracking vehicle position in real-time
- **Open-loop sequence orchestrator** with velocity preset for coordinated multi-axis movement
- **Optimized UI** - Top action bar for quick access (no scrolling needed)
- **Sensor Management** - ROS sensor node control with automatic simulation mode
  - Start/stop sensor nodes (GPS, Camera, ZED2, LiDAR)
  - Record/replay sensor data (rosbag/kitti format)
  - Real-time PID/PGID process monitoring
  - Cross-platform support (Windows/Linux with or without ROS)

---

## 2. Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Language | Python | 3.10+ |
| CAN Communication | python-can | 4.6.1 |
| Web Frontend | Vue.js | 3.4.0 |
| Web Backend | FastAPI | 0.109.0 |
| Web Server | Uvicorn | 0.27.0 |
| State Management | Pinia | 2.1.0 |
| Build Tool | Vite | 4.5.2 |
| Environment | Conda / venv | - |
| Platform | Linux (NVIDIA Jetson / ARM64) | Ubuntu 18.04+ |

### Python Dependencies

Core dependencies (from `requirements.txt`):

```
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6
websockets==12.0
python-can==4.6.1
numpy
psutil>=5.9.0
```

PyQt6 is recommended to install via conda:
```bash
conda install pyqt=6.7.1
```

Web frontend dependencies (from `web_frontend/package.json`):
```json
{
  "dependencies": {
    "pinia": "^2.1.0",
    "pinia-plugin-persistedstate": "^3.2.3",
    "vue": "^3.4.0",
    "vue-router": "^4.6.4"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^4.6.2",
    "vite": "^4.5.2",
    "typescript": "~5.3.0",
    "sass": "^1.71.0"
  }
}
```

---

## 3. Project Structure

```
SimpleCar/
├── main.py                      # Entry point (demo with logging system)
│
├── chassis/                    # Vehicle movement control package
│   ├── __init__.py            # Exports chassis singleton + ChassisController
│   ├── controller.py          # ChassisController class with odometry
│   ├── config.py              # CAN IDs, control params, defaults
│   └── enums.py               # Gear enum (P/R/N/D)
│
├── damiao/                     # Gimbal motor control package
│   ├── __init__.py            # Exports motors singleton + MotorController
│   ├── controller.py          # MotorController class with colorful logging
│   ├── config.py              # CAN IDs, limits, DmActData dataclass
│   └── enums.py               # DM_Motor_Type, Control_Mode enums
│
├── lift/                       # Lift system control package
│   ├── __init__.py            # Exports lift singleton + LiftController
│   ├── controller.py          # LiftController class with colorful logging
│   ├── config.py              # CAN IDs, SDO commands, units
│   └── enums.py               # ControlMode enum (RELATIVE/ABSOLUTE)
│
├── sensor_manager_module/      # ROS sensor management package
│   ├── __init__.py            # Exports manager singleton
│   ├── sensor_manager_v2.py   # SensorManagerV2 with simulation mode
│   ├── core.py                # Core sensor management logic
│   ├── models.py              # Data models (ProcessInfo, SensorNodeInfo, etc.)
│   ├── enums.py               # SensorStatus, RecordStatus enums
│   ├── ros_query.py           # ROS node/topic query functionality
│   ├── file_browser.py        # Recording file browser
│   ├── system_monitor.py      # System resource monitoring
│   └── utils.py               # Utility functions
│
├── log/                        # Colorful logging system
│   ├── __init__.py            # Exports Logger, ModuleInterface
│   └── core.py                # Logger with ANSI colors
│
├── orchestrator/               # Sequence execution orchestrator
│   ├── __init__.py            # Exports Orchestrator, Point, set_orchestrator_logger
│   └── core.py                # Open-loop orchestrator with velocity preset
│
├── web_backend/               # FastAPI backend for web control
│   ├── run.py                 # Entry point for web backend
│   ├── requirements.txt       # Python dependencies
│   └── app/
│       ├── main.py            # FastAPI application
│       ├── api/
│       │   ├── http.py        # HTTP API routes
│       │   └── websocket.py   # WebSocket command handlers
│       ├── core/
│       │   ├── hardware.py    # HardwareManager singleton
│       │   ├── log_stream.py  # Log streaming for WebSocket
│       │   └── cleanup.py     # Resource cleanup manager
│       └── services/
│           └── websocket.py   # WebSocket connection manager
│
├── web_frontend/              # Vue.js frontend for web control
│   ├── index.html             # HTML entry point
│   ├── package.json           # NPM dependencies
│   ├── vite.config.ts         # Vite build configuration
│   ├── tsconfig.json          # TypeScript configuration
│   └── src/
│       ├── App.vue            # Root component
│       ├── main.ts            # TypeScript entry point
│       ├── router/            # Vue Router
│       │   └── index.ts       # Route definitions
│       ├── stores/            # Pinia state management
│       │   ├── hardware.ts    # Hardware state (gimbal/lift/chassis)
│       │   ├── sensors.ts     # Sensor management state
│       │   ├── logs.ts        # Log viewer state
│       │   ├── logStream.ts   # Real-time log stream state
│       │   ├── settings.ts    # User settings
│       │   └── toast.ts       # Toast notifications
│       ├── views/             # Page components
│       │   ├── DashboardView.vue
│       │   ├── GimbalView.vue
│       │   ├── LiftView.vue
│       │   ├── ChassisView.vue
│       │   ├── SensorView.vue     # Sensor management page
│       │   ├── SequenceManageView.vue
│       │   ├── LogsView.vue
│       │   └── LogStreamView.vue  # Real-time log streaming
│       ├── types/             # TypeScript type definitions
│       │   └── index.ts
│       └── utils/             # Utility functions
│           └── websocket.ts   # WebSocket client
│
├── integrate/                 # Legacy GUI + utilities
│   ├── remoteCtl.py           # Main GUI application (PyQt6) - DEPRECATED
│   ├── sequence_executor.py   # Sequence execution engine
│   ├── sequence_executor_ui.py # Sequence executor GUI
│   ├── motor_speed_coordinator.py # Speed coordination
│   ├── motor_presets.json     # Preset position configurations
│   ├── motor_control_params.json # Motor velocity/angle limits
│   ├── environment.yml        # Conda environment specification
│   ├── setup_can.sh           # CAN interface setup script
│   ├── SequenceExample.json   # Example sequence timeline
│   └── README_sequence.md     # Sequence format documentation
│
├── tests/                     # Test files
│   ├── test_chassis_simple.py    # Chassis simple test
│   ├── test_complex_motion.py    # Complex motion test
│   ├── test_damiao_lift.py       # Damiao + Lift integration test
│   └── test_openloop_orchestrator.py # Open-loop orchestrator test
│
├── docs/                      # Documentation
│   ├── API_REFERENCE.md       # Complete API documentation
│   ├── DEPLOYMENT_VERIFICATION.md  # Deployment verification guide
│   ├── MIGRATION_CHECKLIST.md      # Migration checklist
│   ├── PROJECT_STRUCTURE.md        # Detailed project structure
│   └── UBUNTU_1804_SETUP.md        # Ubuntu 18.04 setup guide
│
├── seq_landing.json           # Landing sequence configuration
├── seq_test_progress.json     # Progress test sequence
└── requirements.txt           # Root Python dependencies
```

---

## 4. Hardware Architecture

### CAN Bus Configuration

| Interface | Subsystem | Baud Rate | Purpose |
|-----------|-----------|-----------|---------|
| `can1` | Lift System | 250,000 | Vertical actuator control (SDO protocol) |
| `can2` | Vehicle Control | 500,000 | Vehicle movement commands |
| `can3` | Gimbal Motors | 250,000 | Yaw/Pitch/Roll servo control |

### Motor Configuration

**Gimbal Motors (DM10010L servo motors):**

| Axis | CAN ID | Master ID | Range |
|------|--------|-----------|-------|
| Yaw (偏航角) | 0x001 | 0x701 | ±30° |
| Pitch (俯仰角) | 0x002 | 0x702 | ±30° |
| Roll (翻滚角) | 0x003 | 0x703 | ±30° |

**Lift System:**

- CAN ID: 0x601 (Command), 0x581 (Feedback)
- Position unit: pulses (10000 pulses = 1mm, 10,000,000 pulses = 1m)
- Speed range: 1-1200 (arbitrary units)
- Control modes: Relative position (mode=0), Absolute position (mode=1)
- Position range: -500mm to 1000mm (supports negative positions below zero)

**Vehicle System:**

- CAN ID: 0x98C4D2D0 (Control Command TX)
- Feedback IDs: Battery, Wheel speeds (FL/RL/RR/FR)
- Max speed: 2.0 m/s
- Gear: P (Park), R (Reverse), N (Neutral), D (Drive)

---

## 5. Build and Run Commands

### Environment Setup

```bash
# Create conda environment (recommended)
conda env create -f integrate/environment.yml
conda activate car

# Or use venv
python3.10 -m venv venv
source venv/bin/activate  # Linux
# or: venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Setup CAN interfaces (requires root, Linux only)
sudo bash integrate/setup_can.sh
```

### Running the Application

**Option 1: Manual start (Development)**

```bash
# Terminal 1 - Backend
cd web_backend
python run.py

# Terminal 2 - Frontend
cd web_frontend
npm install  # First time only
npm run dev

# Open browser at http://localhost:8000
```

**Option 2: Production build**

```bash
cd web_frontend
npm run build  # Builds to web_backend/app/static

# Then run backend only
cd ../web_backend
python run.py
```

### Running Tests

```bash
# Module tests
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py
python tests/test_complex_motion.py
python tests/test_openloop_orchestrator.py

# Main demo
python main.py
```

---

## 6. API Usage Guide

### Chassis (Vehicle Control)

```python
from chassis import chassis

# Basic movement
chassis.forward(speed=0.5, duration=2.0)
chassis.backward(speed=0.3)
chassis.stop()

# Get status
battery = chassis.get_battery()
wheels = chassis.get_wheels()
odom = chassis.get_odometry()

# Cleanup
chassis.close()
```

### Damiao (Gimbal Motors)

```python
from damiao import motors

# Set single axis
motors.set_pos('yaw', 15)  # 15 degrees
motors.set_pos('pitch', -10, velocity=5)

# Batch control
motors.set_multi({'yaw': 15, 'pitch': -10, 'roll': 5})

# Query position
yaw_pos = motors.get_pos('yaw')

# Home position
motors.home()

# Cleanup
motors.close()
```

### Lift (升降系统)

```python
from lift import lift, mm_to_pulse, ControlMode

# Set mode
lift.set_mode(ControlMode.ABSOLUTE)

# Relative mode
lift.up(distance=100000)   # Move up 100000 pulses (~10mm)
lift.down(distance=50000)

# Absolute mode
lift.move_to(position=200000)
lift.home()

# Query
pos = lift.query()

# Cleanup
lift.close()
```

### Logging System

```python
from log import Logger

# Create logging session
log = Logger(enable_can=True)

# Get module loggers
damiao_log = log.module('damiao')
lift_log = log.module('lift')

# Log messages
damiao_log.info('Motor initialized')
damiao_log.warning('Position limit reached')
damiao_log.error('Communication timeout')

# Log state variables
damiao_log.state(position=15.5, velocity=0.5)

# Log CAN frames
damiao_log.can_tx(0x101, b'\x01\x02\x03\x04')
damiao_log.can_rx(0x701, b'\x05\x06\x07\x08')

# Close session
log.close()
```

### Sensor Management (传感器管理)

```python
from sensor_manager_module import get_sensor_manager, set_sensor_logger

# Get singleton instance (auto-detects simulation mode)
sensors = get_sensor_manager()

# Check mode
print(f"Mode: {sensors.mode}")  # 'real' or 'simulation'
print(f"Available: {sensors.available}")

# Start all sensor nodes
sensors.start()  # Returns True/False

# Check status
status = sensors.status()  # Returns SensorManagerState
print(f"roscore PID: {status.roscore.pid}")
for name, node in status.nodes.items():
    print(f"{name}: {node.status} (PID: {node.process.pid})")

# Start recording
sensors.record()

# Stop recording
sensors.stop_record()

# Replay latest bag file
sensors.replay()

# Stop all sensors
sensors.stop()

# Force kill all
sensors.kill_all()

# Status broadcast (for web interface)
def on_status_update(status_dict):
    print(f"Status update: {status_dict}")

sensors.register_callback(on_status_update)
sensors.start_status_broadcast(interval=1.0)  # 1Hz
# ... later ...
sensors.stop_status_broadcast()
```

**Simulation Mode Behavior:**
- Windows: Automatically uses simulation mode
- Linux without ROS: Uses simulation mode
- Linux with ROS: Uses real mode

**Web API Endpoints:**
- `GET /api/sensors/status` - Get sensor status
- `POST /api/sensors/start` - Start sensors
- `POST /api/sensors/stop` - Stop sensors
- `POST /api/sensors/record` - Start recording
- `POST /api/sensors/stop_record` - Stop recording
- `POST /api/sensors/replay` - Start replay
- `POST /api/sensors/stop_replay` - Stop replay
- `POST /api/sensors/kill_all` - Force kill all
- `GET /api/recordings/folders` - Get recording folders
- `GET /api/recordings/folder/{name}` - Get folder contents

**WebSocket Commands:**
- `sensor.start` / `sensor.start.result`
- `sensor.stop` / `sensor.stop.result`
- `sensor.record` / `sensor.record.result`
- `sensor.stop_record` / `sensor.stop_record.result`
- `sensor.replay` / `sensor.replay.result`
- `sensor.stop_replay` / `sensor.stop_replay.result`
- `sensor.kill_all` / `sensor.kill_all.result`
- `sensor.status` / `sensor.status`
- `sensor.subscribe` / `sensor.status.update` (broadcast)

---

## 7. Code Style Guidelines

### Naming Conventions

- **Classes**: PascalCase (e.g., `MotorController`, `LiftController`)
- **Functions/Methods**: snake_case (e.g., `send_control`, `move_up`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `GEAR_D`, `CAN_CHANNEL`)
- **Private methods**: leading underscore (e.g., `_setup_can_interface`)

### Code Organization

- Use type hints for function parameters and return values
- Include docstrings for classes and public methods
- Keep hardware initialization in dedicated methods
- Use context managers (`with` statements) for resource cleanup

### Module Structure Pattern

Each hardware module follows this pattern:

```python
# module/__init__.py
"""
Module docstring with usage examples
"""
from .enums import SomeEnum
from .config import SomeConfig
from .controller import SomeController

# Thread-safe singleton wrapper
class _ModuleSingleton:
    _instance = None
    _lock = threading.Lock()
    
    @classmethod
    def _get_instance(cls):
        # Double-checked locking
        ...
    
    @classmethod
    def some_method(cls, ...):
        return cls._get_instance().some_method(...)

# Export singleton
module = _ModuleSingleton
```

---

## 8. Testing Strategy

### Unit Tests

Each subsystem has dedicated test files:

- `tests/test_chassis_simple.py` - Basic vehicle movement
- `tests/test_damiao_lift.py` - Gimbal + Lift integration
- `tests/test_complex_motion.py` - Multi-axis coordinated motion
- `tests/test_openloop_orchestrator.py` - Open-loop sequence execution

### Simulation Mode

All modules support simulation mode (auto-enabled on Windows):

```python
# Simulation is automatic on Windows
from chassis import chassis  # Will use simulation on Windows

# Or force simulation
from chassis import ChassisController
ctrl = ChassisController(simulation=True)
```

### Test Best Practices

1. Always use `try/finally` or context managers for cleanup
2. Handle `KeyboardInterrupt` for graceful shutdown
3. Log all test activities
4. Verify final state matches expected

---

## 9. Deployment Process

### Ubuntu 18.04+ Deployment

```bash
# 1. Run setup script
bash scripts/setup_ubuntu1804.sh

# 2. Configure CAN interfaces
sudo bash integrate/setup_can.sh

# 3. Start services
bash scripts/start_all.sh
```

### Systemd Service (Production)

Create `/etc/systemd/system/simplecar-backend.service`:

```ini
[Unit]
Description=SimpleCar Backend
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/home/youruser/SimpleCar/web_backend
Environment=PYTHONPATH=/home/youruser/SimpleCar
ExecStart=/home/youruser/SimpleCar/venv/bin/python run.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable service:
```bash
sudo systemctl enable simplecar-backend
sudo systemctl start simplecar-backend
```

---

## 10. Security Considerations

### CAN Bus Access

- CAN interfaces require root or `can` group membership
- Add user to can group: `sudo usermod -aG can $USER`
- Re-login for group changes to take effect

### Web Interface

- Default binds to all interfaces (0.0.0.0)
- Use firewall rules to restrict access in production
- No authentication by default - add reverse proxy (nginx) with auth if needed

### Log File Access

- Log files may contain sensitive operational data
- Restrict log directory permissions: `chmod 750 log_file/`
- Web backend validates log paths to prevent directory traversal

---

## 11. Troubleshooting

### Common Issues

**Q: CAN interface not found**
```bash
# Check interface status
ip link show can1

# Bring up manually
sudo ip link set can1 type can bitrate 250000
sudo ip link set can1 up
```

**Q: Module import errors**
```bash
# Ensure project root in PYTHONPATH
export PYTHONPATH=/path/to/SimpleCar:$PYTHONPATH

# Or run from project root
cd /path/to/SimpleCar
python -m web_backend.run
```

**Q: WebSocket connection failed**
- Check firewall rules for ports 8000 and 5173
- Verify backend is running: `curl http://localhost:8000/api/state`
- Check browser console for CORS errors

**Q: High control latency**
- Adjust broadcast frequency in `hardware.py` (default 20Hz)
- Check network connection stability
- Reduce log verbosity if CPU-bound

---

## 12. Recent Changes

### 2026-03-22

- **Open-loop Orchestrator**: Rewrote sequence execution logic
  - **Removed closed-loop TrajectoryController**: Eliminated EMA smoothing and position feedback-based velocity adjustment
  - **Open-loop velocity preset**: Calculate velocity = distance / duration
    - Gimbal: Set target position with velocity (deg/s converted to rad/s)
    - Lift: Calculate speed_param (1-1200) based on distance and duration
  - **Unit conversion**:
    - Gimbal velocity: deg/s → rad/s (using `math.radians()`)
    - Lift position: mm → pulses (using `mm_to_pulse()`)
    - Lift speed: pulses/s → speed_param (distance / (duration * 100))
  - **Preserved time0 initial positioning**: Initial move to first point (t=0) still uses closed-loop positioning with timeout
  - **Simplified architecture**: Removed ~100 lines of complex trajectory tracking code
  - **Updated exports**: `orchestrator/__init__.py` no longer exports `TrajectoryController`

### 2026-03-22

- **Sensor Management Integration**: Added complete ROS sensor management to web interface
  - New `sensor_manager_v2.py` with automatic simulation mode detection
    - Windows: Auto simulation mode (no ROS required)
    - Linux without ROS: Auto simulation mode
    - Linux with ROS: Real mode with full functionality
    - Command execution locks to prevent duplicate commands (anti-spam)
  - Backend integration in `hardware.py`:
    - Async sensor control methods (start/stop/record/replay/kill)
    - 2Hz sensor status broadcast via WebSocket
    - Colorful logging integration (yellow 'SENSOR' module)
  - HTTP API endpoints (`/api/sensors/*`):
    - `GET /status`, `POST /start`, `POST /stop`
    - `POST /record`, `POST /stop_record`
    - `POST /replay`, `POST /stop_replay`, `POST /kill_all`
    - `GET /recordings/folders`, `GET /recordings/folder/{name}`
  - WebSocket commands:
    - `sensor.start`, `sensor.stop`, `sensor.record`, `sensor.stop_record`
    - `sensor.replay`, `sensor.stop_replay`, `sensor.kill_all`
    - `sensor.status`, `sensor.subscribe` (for real-time updates)
  - Frontend `SensorView.vue` page:
    - Real-time display of all sensor nodes with PID/PGID
    - Recording/replay controls with visual status indicators
    - Bag file list display
    - Mode indicator (simulation/real) with visual distinction
    - Responsive design with action bar
    - Tree view for ROS nodes and topics
  - New Pinia store `sensors.js` for state management
  - Updated router with `/sensors` route
  - Updated AGENTS.md documentation with sensor API usage
  - **Colorful logging** for sensor operations:
    - `set_sensor_logger()` to set logger instance
    - Logs to `sensor/app.log` with yellow module name
    - Console output with timestamps and colors
    - Logs include PID/PGID information for all processes
  - **Real-time log streaming** to frontend:
    - WebSocket endpoint `/ws/logs` for live log streaming
    - New `LogStreamView.vue` page with ANSI color support
    - Broadcasts all backend logs with colors preserved
    - Features: pause/resume, auto-scroll, clear, reconnect
    - Dark terminal-style UI with ANSI color rendering

### 2026-03-22

- **资源清理管理器**: 新增 `web_backend/app/core/cleanup.py` 确保程序退出时所有资源被正确释放
  - **信号处理**: 处理 SIGINT (Ctrl+C)、SIGTERM (kill)、SIGBREAK (Windows)
  - **清理注册表**: `register_cleanup_handler()` / `perform_cleanup()` 管理清理函数
  - **子进程跟踪**: 自动终止残留子进程
  - **子线程管理**: 等待线程完成或超时
  - **异常处理**: 自定义 `excepthook` 确保异常时执行清理
  - **atexit 注册**: 正常退出时自动执行清理
  - **改进的关闭流程**: 
    - `run.py`: 首先导入 cleanup 模块，设置处理程序
    - `main.py`: 注册 `_sync_cleanup()` 处理函数
    - `hardware.py`: `shutdown()` 增加超时处理，取消广播任务
    - `sensor_manager_v2.py`: 改进线程停止逻辑，3秒超时

### 2026-03-22

- **传感器界面优化与ROS计算图显示**:
  - **后端自动状态更新**: `sensor_manager_v2.py` 在 `start()` 后自动启动后台线程，每1秒查询一次ROS节点和Topic状态
    - `_start_auto_update()` / `_stop_auto_update()`: 控制自动更新线程
    - `_auto_update_loop()`: 主循环，1秒间隔
    - `_query_ros_nodes()`: 使用 `rosnode` 和 `rosnode info` 命令查询
    - `_query_ros_topics()`: 使用 `rostopic` 和 `rostopic info` 命令查询
    - `_sim_update_ros_info()`: 模拟模式下生成模拟数据
    - `get_ros_graph()`: 获取完整的ROS图信息
  - **前端树形结构显示**: `SensorView.vue` 重新设计，使用标签页切换三种视图
    - **ROS节点标签页**: 树形结构显示所有节点，可展开查看发布/订阅/服务
    - **Topics标签页**: 树形结构显示所有Topics，可展开查看发布者和订阅者
    - **进程标签页**: 保留原有的PID/PGID进程列表
    - 新增顶部统计栏显示ROS节点数和Topic数
    - 节点和Topic支持展开/折叠的交互式树形结构
  - **类型定义更新**: `types/index.ts` 添加 `RosNodeInfo` 和 `RosTopicInfo` 接口
  - **Store更新**: `sensors.ts` 添加ROS图相关状态和操作
    - `rosNodes`, `rosTopics`: 存储ROS图数据
    - `expandedNodes`, `expandedTopics`: 管理展开状态
    - `toggleNodeExpand()`, `toggleTopicExpand()`: 展开/折叠操作
  - **模拟模式增强**: 
    - 模拟模式现在也会启动自动更新线程
    - 生成完整的模拟ROS节点和Topic数据（6个节点，11+个topics）
    - 支持录制和回放状态的模拟节点显示
    - 模拟数据包含正确的消息类型和发布/订阅关系

### 2026-03-18

- **Code cleanup**: Removed ~300 lines of dead/deprecated code:
  - Removed unused methods from chassis (`turn_left/right/left_backward/right_backward`)
  - Removed unused SDO query methods from damiao (`query_position`, `_query_sdo`)
  - Removed unused attributes (`_odom_last_time`, `_sim_wheel_speeds`, `_stop_event`)
  - Fixed unit documentation in lift (1000 → 10000 pulses/mm)
- **Log system enhancement**:
  - Backend logs aggregated in `backend/` module
  - HTTP/WebSocket request logging
  - Frontend colorful log display (module names purple, numbers cyan, status words colored)
  - Reverse log order (newest first)
  - Flush button for manual refresh
- **UI optimization**: 
  - Gimbal/Lift pages: Action buttons moved to top action bar
  - No scrolling needed for common operations
- **Documentation update**: Updated README.md, API_REFERENCE.md, PROJECT_STRUCTURE.md, CLAUDE.md

### 2026-03-17

- **Web interface**: Added sequence editor for visual JSON timeline editing
- **Bug fixes**: Fixed unit errors, enable/disable control issues

### 2026-03-16

- **Code optimization**: Reduced ~130 lines of duplicate code:
  - `web_backend/app/core/hardware.py`: Added `_exec_async()` helper, simplified 14 async wrapper methods
  - `chassis/controller.py`: Added `_drive_with_duration()` helper, unified forward/backward/stop
  - `damiao/__init__.py`: Added `_get_motor_id()` helper, unified axis lookups
- **Frontend UI improvements**: Compact log file browser in LogsView.vue
- **CAN logs verified**: All three subsystems (chassis/damiao/lift) CAN communication confirmed working

### 2026-03-16

- **Added colorful logging** with ANSI colors
- **Enhanced simulation logs** for damiao, lift, and chassis modules
- **Removed real-time log window** (simplified architecture)
- **Cleaned up project** by removing obsolete review documents

---

*Last Updated: 2026-03-23*  
*Status: Production Ready*
