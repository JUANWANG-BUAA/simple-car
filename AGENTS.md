# SimpleCar - AI Agent Knowledge Base

**Project:** Data Collection Vehicle Control System (数据采集车控制系统)  
**Language:** Chinese (zh-CN)  
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows (Simulation Mode)

---

## 1. Project Overview

SimpleCar is a Python-based control system for an automated data collection vehicle platform. It manages three main subsystems via CAN bus communication:

- **Chassis (底盘/车辆控制)**: Vehicle movement, steering, speed control, battery monitoring, wheel speed feedback, and odometry tracking
- **Damiao (达妙/云台控制)**: 3-axis gimbal stabilization (Yaw/Pitch/Roll) using DM servo motors
- **Lift (升降控制)**: Vertical height adjustment for sensor platform with relative/absolute position modes

### Key Capabilities

- Real-time manual control via remote controller (CAN bus) - `integrate/remoteCtl.py`
- Automated sequence execution from JSON timeline files - `orchestrator/core.py`
- Web-based control interface (Vue.js + FastAPI) - `web_frontend/` and `web_backend/`
- PyQt6-based GUI for monitoring and configuration (`integrate/remoteCtl.py`)
- **Simulation mode** for testing without hardware (auto-detected on Windows)
- **Colorful logging system** with emoji icons and ANSI colors (`log/`)
- **Modular motor control packages** with thread-safe singletons (`chassis/`, `damiao/`, `lift/`)
- **Odometer functionality** for tracking vehicle position in real-time
- **Trajectory tracking controller** with EMA smoothing for coordinated multi-axis movement

---

## 2. Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Language | Python | 3.13+ |
| GUI Framework | PyQt6 | 6.7.1 |
| CAN Communication | python-can | 4.6.1 |
| Web Frontend | Vue.js | 3.4.0 |
| Web Backend | FastAPI | 0.109.0 |
| Web Server | Uvicorn | 0.27.0 |
| State Management | Pinia | 2.1.0 |
| Build Tool | Vite | 5.0.0 |
| Environment | Conda (miniconda3) | - |
| Platform | Linux (NVIDIA Jetson / ARM64) | - |

### Python Dependencies

Core dependencies are managed via Conda environment (`integrate/environment.yml`):

```yaml
- python=3.13
- pyqt=6.7.1
- pip dependencies:
  - python-can==4.6.1
  - numpy==2.3.4
  - fastapi==0.109.0
  - uvicorn[standard]==0.27.0
  - websockets==12.0
  - python-multipart==0.0.6
```

Web frontend dependencies (`web_frontend/package.json`):

```json
{
  "dependencies": {
    "vue": "^3.4.0",
    "pinia": "^2.1.0"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.0",
    "vite": "^5.0.0"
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
├── log/                        # Colorful logging system
│   ├── __init__.py            # Exports Logger, ModuleInterface
│   └── core.py                # Logger with ANSI colors and emoji icons
│
├── orchestrator/               # Sequence execution orchestrator
│   ├── __init__.py            # Exports Orchestrator, TrajectoryController
│   └── core.py                # Trajectory tracking controller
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
│       │   └── hardware.py    # HardwareManager singleton
│       └── services/
│           └── websocket.py   # WebSocket connection manager
│
├── web_frontend/              # Vue.js frontend for web control
│   ├── index.html             # HTML entry point
│   ├── package.json           # NPM dependencies
│   ├── vite.config.js         # Vite build configuration
│   └── src/
│       ├── App.vue            # Root component
│       ├── main.js            # JavaScript entry point
│       ├── router/            # Vue Router
│       ├── stores/            # Pinia state management
│       ├── views/             # Page components
│       └── components/        # Vue components
│
├── integrate/                 # Legacy GUI + utilities
│   ├── remoteCtl.py           # Main GUI application (PyQt6)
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
├── seq_landing.json           # Landing sequence configuration
├── test_chassis_simple.py     # Chassis simple test
├── test_complex_motion.py     # Complex motion test
├── test_damiao_lift.py        # Damiao + Lift integration test
└── AGENTS.md                  # This file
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
| Yaw (偏航角) | 0x001 | 0x701 | ±22.5° |
| Pitch (俯仰角) | 0x002 | 0x702 | ±15° |
| Roll (翻滚角) | 0x003 | 0x703 | ±15° |

**Lift System:**

- CAN ID: 0x601 (Command), 0x581 (Feedback)
- Position unit: pulses (10000 pulses = 1mm, 10,000,000 pulses = 1m)
- Speed range: 1-1200 (arbitrary units)
- Control modes: Relative position (mode=0), Absolute position (mode=1)

**Vehicle System:**

- CAN ID: 0x98C4D2D0 (Control Command TX)
- Feedback IDs: Battery, Wheel speeds (FL/RL/RR/FR)

---

## 5. Build and Run Commands

### Environment Setup

```bash
# Create conda environment
conda env create -f integrate/environment.yml
conda activate py313qt6

# Setup CAN interfaces (requires root, Linux only)
sudo bash integrate/setup_can.sh
```

### Running the Application

```bash
# Main GUI application (PyQt6)
python integrate/remoteCtl.py

# Web control interface
# 1. Build frontend
cd web_frontend
npm install
npm run build

# 2. Run backend
cd ../web_backend
pip install -r requirements.txt
python run.py

# 3. Open browser at http://localhost:8000
```

### Running Tests

```bash
# Module tests
python test_chassis_simple.py
python test_damiao_lift.py
python test_complex_motion.py
```

---

## 6. API Usage Guide

### Chassis (Vehicle Control)

```python
from chassis import chassis

# Basic movement
chassis.forward(speed=0.5, duration=2.0)
chassis.backward(speed=0.3)
chassis.turn_left(speed=0.3, angle=15.0)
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
from lift import lift, mm_to_pulse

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

---

## 7. Logging System

### Colorful Console Output

The logging system provides colorful console output with emoji icons:

```
============================================================
📁 Logger Session Created
   Path: log_file/20260316_143205
   CAN Logging: ✓
   Sensor Logging: ✓
============================================================

🎥 [damiao] INFO Simulation loop started (10ms cycle)
⬆️  [lift] INFO Initialized (mode=ABS)
🚗 [chassis] INFO Auto-switching to simulation mode

✅ Motor 0x001 arrived at target 15.00°
📊 [damiao] 0x001: pos=15.23° vel=0.00°/s
```

### Log Directory Structure

```
log_file/
└── 20260316_143205/          # Session directory
    ├── meta.json             # Session metadata
    ├── damiao/
    │   ├── app.log           # Application logs
    │   ├── state.log         # State variables
    │   ├── sensor.log        # Sensor data
    │   └── can.log           # CAN frames
    ├── lift/
    │   └── ...
    └── chassis/
        └── ...
```

### Using the Logger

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

---

## 8. Code Style Guidelines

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

---

## 9. Recent Changes

### 2026-03-16

- **Added colorful logging** with ANSI colors and emoji icons
- **Enhanced simulation logs** for damiao, lift, and chassis modules
- **Removed real-time log window** (simplified architecture)
- **Cleaned up project** by removing obsolete review documents

---

*Last Updated: 2026-03-16*  
*Status: Production Ready*
