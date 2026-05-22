<!-- From: F:\SimpleCar\AGENTS.md -->
# SimpleCar - AI Agent Knowledge Base

**Project:** Data Collection Vehicle Control System (数据采集车控制系统)  
**Language:** Chinese (zh-CN) / English  
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows/macOS (Simulation Mode)

> Mandatory handoff reading: `SIMPLECAR_DEVELOPMENT_SKILL.md`

---

## 1. Project Overview

SimpleCar is a Python-based control system for an automated data collection vehicle platform. It manages four main subsystems via CAN bus communication:

- **Chassis (底盘/车辆控制)**: Vehicle movement, steering, speed control, battery monitoring, wheel speed feedback, and odometry tracking
- **Damiao (达妙/云台控制)**: 3-axis gimbal stabilization (Yaw/Pitch/Roll) using DM10010L servo motors
- **Lift (升降控制)**: Vertical height adjustment for sensor platform with relative/absolute position modes
- **Sensors (传感器管理)**: ROS-based sensor node management with simulation mode support (GPS, Camera, ZED2, LiDAR)

### Key Capabilities

- Real-time manual control via web interface (Vue.js 3 + FastAPI) - `web_frontend/` and `web_backend/`
- Automated sequence execution from JSON timeline files - `orchestrator/core.py`
- **Sequence Editor** - Visual JSON timeline editor in web interface
- **Simulation mode** for testing without hardware (auto-detected on Windows/macOS)
- **Colorful logging system** with ANSI colors (`log/`)
  - Backend log aggregation in `backend/` module
  - HTTP/WebSocket request logging
  - Frontend colorful log display (module names purple, numbers cyan, status words colored)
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
  - Cross-platform support (Windows/macOS/Linux with or without ROS)
  - ROS graph visualization (Nodes/Topics/Processes tree views)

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

### Key Configuration Files

- **`requirements.txt`** - Root Python dependencies. Note: `pydantic` is used transitively via FastAPI but not explicitly listed.
- **`web_frontend/package.json`** - NPM dependencies and scripts
- **`web_frontend/vite.config.ts`** - Vite build configuration (builds to `web_backend/app/static`)
- **`web_frontend/tsconfig.json`** - TypeScript compiler configuration
- **`seq_landing.json`** / **`seq_test_progress.json`** - Sample sequence timeline files

> **Note:** There is no `pyproject.toml`, `setup.py`, `setup.cfg`, or `Cargo.toml` in this project.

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

PyQt6 is recommended to install via conda (optional, for legacy GUI):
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
    "@types/node": "^20.11.0",
    "@vitejs/plugin-vue": "^4.6.2",
    "vite": "^4.5.2",
    "typescript": "~5.3.0",
    "sass": "^1.71.0",
    "vue-tsc": "^1.8.0"
  }
}
```

---

## 3. Project Structure

```
SimpleCar/
├── main.py                      # Entry point (starts uvicorn web backend)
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
├── sensor/                     # ROS sensor management package
│   ├── __init__.py            # Exports get_sensor_service/get_sensor_manager
│   ├── core.py                # Active SensorManagerV2 implementation
│   ├── enums.py               # SensorStatus, RecordStatus enums
│   ├── file_browser.py        # Recording file browser
│   ├── factory.py             # Sensor service singleton factory
│   ├── interfaces.py          # SensorService abstraction
│   ├── models.py              # Dataclasses: ProcessInfo, SensorNodeInfo, etc.
│   ├── ros_query.py           # XML-RPC-first ROS node/topic query utilities
│   ├── system_monitor.py      # System resource monitoring
│   ├── utils.py               # Utility functions
│   └── providers/
│       ├── __init__.py        # Provider exports
│       └── xmlrpc_query.py    # ROS Master XML-RPC client
│
├── log/                        # Colorful logging system
│   ├── __init__.py            # Exports Logger, ModuleInterface
│   └── core.py                # Logger with ANSI colors
│
├── orchestrator/               # Sequence execution orchestrator
│   ├── __init__.py            # Exports Orchestrator, Point, logger setters
│   └── core.py                # Open-loop orchestrator with velocity preset
│
├── web_backend/               # FastAPI backend for web control
│   ├── run.py                 # Entry point for web backend
│   └── app/
│       ├── main.py            # FastAPI application with lifespan
│       ├── api/
│       │   ├── http.py        # HTTP API routes
│       │   └── websocket.py   # WebSocket command handlers + /ws/logs
│       ├── core/
│       │   ├── hardware.py    # HardwareManager singleton
│       │   ├── hardware_mode.py  # Hardware mode policy (sim/real)
│       │   ├── log_stream.py  # Log streaming for WebSocket
│       │   └── cleanup.py     # Resource cleanup manager (signals)
│       └── services/
│           ├── broadcast.py       # State broadcast service
│           ├── logs.py            # Log file browsing service
│           ├── sensor_broadcast.py # Sensor status broadcast
│           ├── sensor_control.py   # Sensor start/stop/record/replay
│           ├── sequence.py         # Sequence execution service
│           ├── sequence_validation.py # JSON sequence validation
│           ├── state.py            # System state aggregation
│           ├── websocket.py        # WebSocket connection manager
│           └── _broadcast_base.py  # Callback broadcast base class
│
├── web_frontend/              # Vue.js frontend for web control
│   ├── index.html             # HTML entry point
│   ├── package.json           # NPM dependencies
│   ├── vite.config.ts         # Vite build configuration
│   ├── tsconfig.json          # TypeScript config
│   └── src/
│       ├── App.vue            # Root component (Control Console layout)
│       ├── main.ts            # TypeScript entry point
│       ├── router/
│       │   └── index.ts       # Route definitions (8 routes)
│       ├── stores/            # Pinia state management
│       │   ├── hardware.ts    # Hardware state (gimbal/lift/chassis)
│       │   ├── sensors.ts     # Sensor management state + ROS graph
│       │   ├── logs.ts        # Log viewer state
│       │   ├── logStream.ts   # Real-time log stream state
│       │   ├── settings.ts    # User settings (persisted)
│       │   └── toast.ts       # Toast notification state
│       ├── views/             # Page components
│       │   ├── DashboardView.vue
│       │   ├── GimbalView.vue
│       │   ├── LiftView.vue
│       │   ├── ChassisView.vue
│       │   ├── SensorView.vue
│       │   ├── SequenceManageView.vue
│       │   ├── LogsView.vue
│       │   └── LogStreamView.vue
│       ├── types/
│       │   └── index.ts       # TypeScript interfaces
│       ├── utils/
│       │   └── websocket.ts   # WebSocket client singleton
│       ├── components/ui/     # Reusable UI components
│       │   ├── Badge.vue
│       │   ├── Button.vue
│       │   ├── Card.vue
│       │   ├── Icon.vue
│       │   ├── ToastContainer.vue
│       │   └── index.js
│       └── styles/            # SCSS stylesheets
│           ├── animations.scss
│           ├── design-system.scss
│           ├── global.scss
│           ├── mixins-v2.scss
│           ├── mixins.scss
│           └── variables.scss
│
├── tests/                     # Test files
│   ├── test_chassis_simple.py           # Basic vehicle movement (integration)
│   ├── test_complex_motion.py           # Complex motion test (integration)
│   ├── test_damiao.py                   # Damiao motor unit tests (pytest)
│   ├── test_damiao_lift.py              # Gimbal + Lift integration
│   ├── test_lift.py                     # Lift controller unit tests (pytest)
│   ├── test_openloop_orchestrator.py    # Open-loop orchestrator test
│   ├── test_p0_safety_hardening.py      # Safety hardening tests
│   ├── test_ros_query.py                # ROS query regression tests
│   ├── test_safe_stop_semantics.py      # Stop semantics tests
│   ├── test_sequence_service_lifecycle.py # Sequence service lifecycle
│   ├── test_sequence_validation.py      # Sequence validation tests
│   ├── test_runtime_loop_resilience.py  # Runtime loop resilience
│   ├── test_websocket_command_registry.py # WebSocket command tests
│   ├── test_sensor_start.py             # Sensor start tests
│   ├── test_sensor_state.py             # Sensor state tests
│   ├── test_sensor_cleanup.py           # Sensor cleanup tests
│   ├── test_sensor_close.py             # Sensor close tests
│   ├── test_sensor_cmd.py               # Sensor command tests
│   ├── test_sensor_factory.py           # Sensor factory tests
│   ├── test_sensor_graph_update.py      # Sensor graph update tests
│   ├── test_sensor_merge_cleanup.py     # Sensor merge cleanup tests
│   ├── test_sensor_runtime_warnings.py  # Sensor runtime warning tests
│   └── manual_verify_sensor_runtime.py  # Manual sensor runtime verification
│
├── docs/                      # Documentation (reports, guides)
│   ├── API_REFERENCE.md
│   ├── CODE_QUALITY_REPORT.md
│   ├── DEPLOYMENT_VERIFICATION.md
│   ├── MIGRATION_CHECKLIST.md
│   └── ... (various project reports)
│
├── analysis/                  # Code quality analysis scripts
│   ├── analyze_pylint.py      # Pylint runner and report generator
│   ├── analyze_quality.py     # AST-based type-hint and docstring analyzer
│   ├── analyze_radon.py       # Cyclomatic complexity and Halstead metrics
│   └── bandit_simplecar.json  # Bandit security scan results
│
├── tools/                     # Utility scripts
│   ├── query_sensor_graph.py
│   └── shutdown_sensor_node.py
│
├── ros_dummy/                 # ROS dummy sensor packages for simulation
│   └── simplecar_dummy_sensors/
│       └── CMakeLists.txt
│
├── log_file/                  # Log output directory
│   ├── test/                  # Test-run logs
│   └── web/                   # Web backend logs
│
├── seq_landing.json           # Landing sequence configuration
├── seq_test_progress.json     # Progress test sequence
├── requirements.txt           # Root Python dependencies
├── .gitignore                 # Git ignore rules
└── .coverage                  # pytest-coverage output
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
# Use venv (recommended)
python3.10 -m venv venv
source venv/bin/activate  # Linux
# or: venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Setup CAN interfaces (requires root, Linux only)
# Note: setup scripts must be created manually or sourced from project documentation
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
# Direct execution (integration tests)
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py
python tests/test_complex_motion.py
python tests/test_openloop_orchestrator.py

# pytest (unit tests and sensor tests)
pytest tests/test_damiao.py
pytest tests/test_lift.py
pytest tests/test_ros_query.py
pytest tests/test_sensor_start.py
# ... and other test_sensor_*.py files

# Main demo
python main.py
```

### Simulation Mode

All modules support simulation mode (auto-enabled on Windows/macOS):

```python
# Simulation is automatic on Windows/macOS
from chassis import chassis  # Will use simulation on Windows/macOS

# Or force simulation
from chassis import ChassisController
ctrl = ChassisController(simulation=True)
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
from sensor import get_sensor_manager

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
- Windows/macOS: Automatically uses simulation mode
- Linux without ROS: Uses simulation mode
- Linux with ROS: Uses real mode

### Sequence File Format

Sequence files are JSON with the following schema:

```json
{
  "name": "序列名称",
  "description": "序列描述",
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
        "pitch": 10,
        "roll": 0
      },
      "lift": {
        "height": 100
      }
    }
  ]
}
```

> **Note:** Some legacy or test sequence files may use slightly different nesting (e.g., `height` inside `gimbal` instead of a separate `lift` block). The orchestrator and validation service handle normalization.

**Web API Endpoints:**
- `GET /api/state` - Get full system state
- `POST /api/emergency_stop` - Emergency stop
- `GET /api/logs` - Get log file list
- `GET /api/log-stream` - Get paged recent realtime log history from the in-memory stream buffer
- `GET /api/logs/{path}` - Read log file content (supports tail pagination parameters)
- `GET /api/sequences` - List available sequence files
- `GET /api/sequence?file=...` - Get single sequence content
- `POST /api/sequences/save` - Save sequence file
- `GET /api/network` - Get network interface info
- `GET /api/sensors/status` - Get sensor status
- `POST /api/sensors/start` - Start sensors
- `POST /api/sensors/stop` - Stop sensors
- `POST /api/sensors/record` - Start recording
- `POST /api/sensors/stop_record` - Stop recording
- `POST /api/sensors/replay` - Start replay
- `POST /api/sensors/stop_replay` - Stop replay
- `POST /api/sensors/kill_all` - Force kill all
- `GET /api/recordings/folders` - List recording folders
- `GET /api/recordings/folder/{name}` - Get folder contents

**WebSocket Endpoints:**
- `/ws` - Main command WebSocket
- `/ws/logs` - Real-time log streaming (incremental by default; history should prefer `/api/log-stream`)

**WebSocket Commands:**
- `hardware.status` / `hardware.status.update` (broadcast)
- `gimbal.set_multi`, `gimbal.home`, `gimbal.stop`, `gimbal.enable`, `gimbal.disable`
- `lift.move_to`, `lift.home`, `lift.stop`, `lift.enable`, `lift.disable`
- `chassis.move`, `chassis.stop`, `chassis.reset_odometry`
- `sequence.run` / `sequence.run.result`
- `sequence.stop` / `sequence.stop.result`
- `enable_all`, `disable_all`, `get_enabled_status`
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

### Frontend Conventions

- All Vue components use `<script setup lang="ts">`
- Pinia stores use Composition API style (`defineStore` with refs/computed)
- WebSocket client in `utils/websocket.ts`
- Types centralized in `types/index.ts`
- SCSS styles in `styles/` directory, imported in `main.ts`
- UI components in `components/ui/` (Badge, Button, Card, Icon, ToastContainer)
- Path alias `@/` maps to `src/`

---

## 8. Testing Strategy

### Test Files

| File | Type | Description |
|------|------|-------------|
| `tests/test_chassis_simple.py` | Integration | Basic vehicle movement |
| `tests/test_complex_motion.py` | Integration | Multi-axis coordinated motion |
| `tests/test_damiao_lift.py` | Integration | Gimbal + Lift integration |
| `tests/test_openloop_orchestrator.py` | Integration | Open-loop sequence execution |
| `tests/test_damiao.py` | Unit (pytest) | Damiao motor controller unit tests |
| `tests/test_lift.py` | Unit (pytest) | Lift controller unit tests |
| `tests/test_ros_query.py` | Unit (pytest) | ROS query regression tests |
| `tests/test_sensor_*.py` | Unit (pytest) | Sensor module tests (start, state, cleanup, close, cmd, factory, graph, merge, runtime) |
| `tests/test_sequence_*.py` | Unit (pytest) | Sequence validation and service lifecycle |
| `tests/test_p0_safety_hardening.py` | Unit (pytest) | Safety hardening |
| `tests/test_safe_stop_semantics.py` | Unit (pytest) | Stop semantics |
| `tests/test_runtime_loop_resilience.py` | Unit (pytest) | Runtime loop resilience |
| `tests/test_websocket_command_registry.py` | Unit (pytest) | WebSocket command registry |
| `tests/manual_verify_sensor_runtime.py` | Manual | Manual sensor runtime verification |

### Running Tests

```bash
# Integration tests (direct execution)
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py
python tests/test_complex_motion.py
python tests/test_openloop_orchestrator.py

# Unit tests (pytest)
pytest tests/test_damiao.py
pytest tests/test_lift.py
pytest tests/test_ros_query.py
pytest tests/test_sensor_start.py
# ... etc
```

### Simulation Mode

All modules support simulation mode (auto-enabled on Windows/macOS):

```python
# Simulation is automatic on Windows/macOS
from chassis import chassis  # Will use simulation on Windows/macOS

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
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Configure CAN interfaces (manual or custom script)
sudo ip link set can1 type can bitrate 250000
sudo ip link set can1 up
sudo ip link set can2 type can bitrate 500000
sudo ip link set can2 up
sudo ip link set can3 type can bitrate 250000
sudo ip link set can3 up

# 3. Build frontend
cd web_frontend
npm install
npm run build

# 4. Run backend
cd ../web_backend
python run.py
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

- Default binds to all interfaces (`0.0.0.0`)
- Use firewall rules to restrict access in production
- Token auth is controlled by `SIMPLECAR_AUTH_TOKEN`
- In `real-strict` mode, `SIMPLECAR_AUTH_TOKEN` is mandatory and startup fails fast when it is missing
- When token auth is enabled, `/api/*`, `/ws`, and `/ws/logs` all require Bearer authentication
- CORS allowlist is configured via `SIMPLECAR_ALLOWED_ORIGINS` and defaults to local development origins instead of `["*"]`
- See `docs/RUNTIME_CONFIGURATION.md` for the current deployment boundary and environment-variable contract

### Log File Access

- Log files may contain sensitive operational data
- Restrict log directory permissions: `chmod 750 log_file/`
- Web backend validates log paths to prevent directory traversal
- Sequence file API validates paths against project root directory

### Current Security Notes

- `0.0.0.0` binding is still intentional and should be paired with firewall or reverse-proxy restrictions in production
- ROS/CAN management still includes subprocess-heavy code paths; keep deployment review focused on command inputs and environment ownership
- The historical Bandit snapshot in `analysis/bandit_simplecar.json` remains useful as a baseline, but the current auth/CORS boundary should be judged against `web_backend/app/core/auth.py`, `web_backend/app/main.py`, and `docs/RUNTIME_CONFIGURATION.md`

---

## 11. Code Quality Status

`docs/CODE_QUALITY_REPORT.md` is a historical baseline, not the authoritative current-state verdict.

Current verification snapshot (`2026-05-07`):

- `python -m pytest tests -q` -> `265 passed`
- `npm.cmd run type-check` -> passed
- `npm.cmd run build` -> passed

Items already closed relative to the older report:

1. HTTP / WebSocket token auth is implemented
2. CORS is allowlist-based instead of `["*"]`
3. Frontend key control flows now surface WebSocket send failures to the operator
4. Sequence-service tests now match the current `running -> completed` callback contract

High-ROI follow-up items still worth tracking:

1. Gear debug-log mapping drift between `chassis/enums.py` and `chassis/controller.py`
2. `requirements.txt` still does not make all effectively required runtime/test dependencies explicit
3. Frontend command lifecycle feedback is better, but not yet fully unified across every `*.result/error/timeout/busy` path

### Analysis Scripts

| Script | Purpose |
|--------|---------|
| `analysis/analyze_pylint.py` | Runs pylint, categorizes issues by severity, outputs JSON |
| `analysis/analyze_quality.py` | AST-based analyzer for type-hint coverage, docstring coverage, SLOC |
| `analysis/analyze_radon.py` | Cyclomatic complexity (radon cc) and Halstead metrics (radon hal) |

---

## 12. Troubleshooting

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

## 13. Sub-AGENTS.md References

This project contains additional `AGENTS.md` files in subdirectories with more specific guidance:

- **`sensor/AGENTS.md`** - Sensor manager conventions, simulation mode detection, command execution locks, auto-update thread patterns, ROS query patterns, and anti-patterns
- **`web_frontend/src/views/AGENTS.md`** - Vue view component conventions, state management patterns, UI patterns (top action bar, cards, real-time indicators), and unique features per view

When working in those directories, their local `AGENTS.md` instructions take precedence over this root file.

---

## 14. Recent Changes

### 2026-04-27

- **AGENTS.md updated** to reflect actual project structure:
  - Added `analysis/`, `tools/`, `ros_dummy/`, `common/` directories
  - Added all 24 test files with type distinctions (integration vs pytest unit tests)
  - Documented all backend services (`broadcast.py`, `logs.py`, `sensor_broadcast.py`, `sensor_control.py`, `sequence.py`, `sequence_validation.py`, `state.py`, `websocket.py`, `_broadcast_base.py`)
  - Documented backend core modules (`hardware_mode.py`, `log_stream.py`, `cleanup.py`)
  - Documented frontend components accurately (added `Icon.vue`, `index.js`)
  - Added complete API endpoint list including sensor and recording endpoints
  - Added WebSocket command list with gimbal/lift/chassis/sequence/sensor commands
  - Added code quality report summary and security scan results
  - Added sequence file format note about legacy variations
  - Added sub-AGENTS.md references section
  - Updated build instructions and troubleshooting

### 2026-04-20

- **Sensor manager architecture simplified**:
  - Removed abandoned `sensor_bridge_py2/` and bridge provider path
  - Removed duplicate `sensor_manager_v2.py` file; `sensor/core.py` is now the sole active implementation
  - Switched ROS graph queries to Python 3 XML-RPC first with shell fallback in `sensor/ros_query.py`
  - Added regression coverage in `tests/test_ros_query.py` to preserve `ros_nodes` / `ros_topics` compatibility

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

- **Sensor Management Integration**: Added complete ROS sensor management to web interface
  - New sensor manager with automatic simulation mode detection
  - Backend integration in `hardware.py` with async sensor control methods
  - HTTP API endpoints (`/api/sensors/*`) and WebSocket commands
  - Frontend `SensorView.vue` with ROS graph tree visualization
  - Real-time log streaming via `/ws/logs`

- **资源清理管理器**: Added `web_backend/app/core/cleanup.py`
  - Signal handling: SIGINT, SIGTERM, SIGBREAK
  - Cleanup registry, non-blocking shutdown request pattern
  - Custom signal handler that raises KeyboardInterrupt after requesting shutdown

---

*Last Updated: 2026-04-27*  
*Status: Production Ready*
