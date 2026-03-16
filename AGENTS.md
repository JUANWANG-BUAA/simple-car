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
- **Unified logging system** with configurable verbosity and hierarchical directory structure (`log/`)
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
├── main.py                      # Entry point (demo with new logging system)
│
├── chassis/                    # Vehicle movement control package
│   ├── __init__.py            # Exports chassis singleton + ChassisController + set_chassis_logger
│   ├── controller.py          # ChassisController class with odometry
│   ├── config.py              # CAN IDs, control params, defaults
│   └── enums.py               # Gear enum (P/R/N/D)
│
├── damiao/                     # Gimbal motor control package (DM servo motors)
│   ├── __init__.py            # Exports motors singleton + MotorController + set_damiao_logger
│   ├── controller.py          # MotorController class
│   ├── config.py              # CAN IDs, limits, DmActData dataclass
│   └── enums.py               # DM_Motor_Type, Control_Mode enums
│
├── lift/                       # Lift system control package
│   ├── __init__.py            # Exports lift singleton + LiftController + set_lift_logger
│   ├── controller.py          # LiftController class
│   ├── config.py              # CAN IDs, SDO commands, units
│   └── enums.py               # ControlMode enum (RELATIVE/ABSOLUTE)
│
├── log/                        # Hierarchical logging system
│   ├── __init__.py            # Exports Logger, ModuleInterface
│   └── core.py                # Logger implementation with CAN logging
│
├── orchestrator/               # Sequence execution orchestrator
│   ├── __init__.py            # Exports Orchestrator, Point, TrajectoryController
│   └── core.py                # Trajectory tracking controller with EMA smoothing
│
├── web_backend/               # FastAPI backend for web control
│   ├── run.py                 # Entry point for web backend
│   ├── requirements.txt       # Python dependencies for web backend
│   └── app/
│       ├── main.py            # FastAPI application factory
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
│       ├── stores/            # Pinia state management
│       ├── components/        # Vue components
│       │   ├── HeaderBar.vue
│       │   ├── GimbalPanel.vue
│       │   ├── LiftPanel.vue
│       │   ├── ChassisPanel.vue
│       │   ├── SequencePanel.vue
│       │   └── LogPanel.vue
│       └── utils/             # Utility functions
│
├── integrate/                  # Legacy code + GUI + utilities
│   ├── remoteCtl.py           # Main GUI application (PyQt6)
│   ├── sequence_executor.py   # Automated sequence execution engine (legacy)
│   ├── sequence_executor_ui.py # Sequence executor GUI
│   ├── logging_system.py      # Unified logging with category control (legacy)
│   ├── motor_speed_coordinator.py # Speed coordination for sync movement
│   ├── motor_presets.json     # Preset position configurations
│   ├── motor_control_params.json # Motor velocity/angle limits
│   ├── environment.yml        # Conda environment specification
│   ├── setup_can.sh           # CAN interface setup script
│   │
│   ├── SequenceExample.json   # Example sequence timeline
│   ├── seq_takeoff.json       # Takeoff sequence preset
│   │
│   ├── vehicleCtl.py          # Legacy vehicle control (deprecated)
│   ├── upDown.py              # Legacy lift control (deprecated)
│   ├── damiao.py              # Legacy gimbal control (deprecated)
│   └── test_*.py              # Various test files
│
├── seq_landing.json           # Landing sequence configuration
├── test_chassis_simple.py     # Chassis simple test
├── test_complex_motion.py     # Complex motion test (damiao + lift)
├── test_damiao_lift.py        # Damiao + Lift integration test
├── AGENTS.md                  # This file (project knowledge base)
├── FUNCTION_AUDIT.md          # Function audit report (Chinese)
└── SimpleCar_COMPARISON.md    # Module comparison analysis (Chinese)
```

---

## 4. Hardware Architecture

### CAN Bus Configuration

The system uses three CAN interfaces with different baud rates:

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

- Protocol: Custom DM servo protocol (float32 position/velocity commands)
- Default velocity: 0.5 rad/s (~28.6°/s)
- Control mode: POS_VEL_MODE (0x100)

**Lift System:**

- CAN ID: 0x601 (Command), 0x581 (Feedback)
- Position unit: pulses (10000 pulses = 1mm, 10,000,000 pulses = 1m)
- Speed range: 1-1200 (arbitrary units)
- Control modes: Relative position (mode=0), Absolute position (mode=1)
- Protocol: Standard CANopen SDO

**Vehicle System:**

- CAN ID: 0x98C4D2D0 (Control Command TX)
- Feedback IDs: 0x18C4E1EF (Battery), 0x18C4E2EF (Battery flags), 0x18C4D6EF-0x18C4D9EF (Wheels FL/RL/RR/FR)
- Protocol: Custom vehicle control protocol with alive counter and checksum

---

## 5. Build and Run Commands

### Ubuntu 18.04 Deployment

Ubuntu 18.04 默认 Node.js 版本过低，需要手动安装 Node.js 16+：

```bash
# 1. 使用 NodeSource 安装 Node.js 16
curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -
sudo apt-get install -y nodejs

# 2. 安装 Python 3.10
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3.10-dev
curl -sS https://bootstrap.pypa.io/get-pip.py | python3.10

# 3. 或使用自动部署脚本
bash scripts/setup_ubuntu1804.sh
```

详细说明见 `docs/UBUNTU_1804_SETUP.md`

### Environment Setup

```bash
# Create conda environment
conda env create -f integrate/environment.yml
conda activate py313qt6

# Setup CAN interfaces (requires root, Linux only)
sudo bash integrate/setup_can.sh

# Or manually configure:
sudo ifconfig can1 down && sudo ip link set can1 type can bitrate 250000 && sudo ifconfig can1 up
sudo ifconfig can2 down && sudo ip link set can2 type can bitrate 500000 && sudo ifconfig can2 up
sudo ifconfig can3 down && sudo ip link set can3 type can bitrate 250000 && sudo ifconfig can3 up
```

### Running the Application

```bash
# Main GUI application (PyQt6)
python integrate/remoteCtl.py

# Run sequence execution (legacy CLI mode)
python integrate/sequence_executor.py integrate/SequenceExample.json

# Run with minimal logging
python integrate/sequence_executor.py integrate/SequenceExample.json --log-all-off

# Demo entry point (uses new modular packages)
python main.py

# Run tests
python test_chassis_simple.py
python test_damiao_lift.py
python test_complex_motion.py
```

### Web Control Interface

```bash
# 1. Build frontend (requires Node.js)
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
# New modular package tests
python test_chassis_simple.py
python test_damiao_lift.py
python test_complex_motion.py

# Legacy tests
python integrate/test_lift.py
python integrate/test_vehicle_movement.py
python integrate/test_sequence.py
python integrate/test_logging_system.py
```

---

## 6. API Usage Guide

### Chassis (Vehicle Control)

**Simple API (Recommended - Singleton Pattern):**

```python
from chassis import chassis

# Basic movement
chassis.forward(speed=0.5, duration=2.0)
chassis.backward(speed=0.3)
chassis.turn_left(speed=0.3, angle=15.0, duration=1.0)
chassis.turn_right(speed=0.3, angle=-15.0)
chassis.turn_left_backward(speed=0.3, angle=15.0)
chassis.turn_right_backward(speed=0.3, angle=-15.0)
chassis.stop()

# Get status
battery = chassis.get_battery()  # {'voltage', 'current', 'capacity', 'soc', 'high_temp', 'low_temp'}
wheels = chassis.get_wheels()    # {'FL', 'RL', 'RR', 'FR'}
state = chassis.get_state()      # {'gear', 'speed', 'steering'}

# Odometer functionality
odom = chassis.get_odometry()    # {'x', 'y', 'theta', 'distance'}
chassis.reset_odometry()         # Reset to origin

# Cleanup
chassis.close()
```

**Full Controller API:**

```python
from chassis import ChassisController, Gear

with ChassisController() as ctrl:
    ctrl.send_control(Gear.D, speed=0.5, steering_angle=15.0, brake=0)
    battery = ctrl.get_battery()
    odom = ctrl.get_odometry()
```

### Damiao (Gimbal Motors)

**Simple API (Recommended - Singleton Pattern):**

```python
from damiao import motors

# Set single axis
motors.set_pos('yaw', 15)              # 15 degrees
motors.set_pos('pitch', -10, velocity=5)  # with velocity (deg/s)

# Batch control
motors.set_multi({'yaw': 15, 'pitch': -10, 'roll': 5}, velocity=5)

# Query position
yaw_pos = motors.get_pos('yaw')
all_pos = motors.get_all_pos()  # {'yaw': x, 'pitch': y, 'roll': z}

# Home position
motors.home()  # or motors.home(['yaw', 'pitch'])

# Cleanup
motors.close()
```

**Full Controller API:**

```python
from damiao import MotorController, DmActData, DM_Motor_Type, Control_Mode

configs = [
    DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x001, 0x701),
    DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x002, 0x702),
    DmActData(DM_Motor_Type.DM10010L, Control_Mode.POS_VEL_MODE, 0x003, 0x703),
]
with MotorController(configs, simulation=True) as ctrl:
    ctrl.set_pos_vel(0x001, position=0.5, velocity=0.8)  # radians
```

### Lift (升降系统)

**Simple API (Recommended - Singleton Pattern):**

```python
from lift import lift, mm_to_pulse, pulse_to_mm, m_to_pulse, pulse_to_m

# Relative mode (default)
lift.up(distance=100000)       # Move up 100000 pulses (~10mm)
lift.down(distance=50000)      # Move down 50000 pulses (~5mm)

# Absolute mode
from lift import ControlMode
lift.set_mode(ControlMode.ABSOLUTE)
lift.move_to(position=200000)  # Move to absolute position
lift.home()                    # Return to zero (absolute mode only)

# Query
pos = lift.query()             # Query current position from hardware
cached = lift.get_position()   # Get cached position

# Unit conversion
pulses = mm_to_pulse(10)       # 100000
mm = pulse_to_mm(100000)       # 10.0
m_pulses = m_to_pulse(0.1)     # 1000000

# Cleanup
lift.close()
```

**Full Controller API:**

```python
from lift import LiftController, ControlMode

with LiftController(mode=ControlMode.RELATIVE, default_speed=1000) as ctrl:
    ctrl.up(distance=100000)
    position = ctrl.query()
```

### Orchestrator (Sequence Execution)

**Using the orchestrator module:**

```python
from orchestrator import Orchestrator
from log import Logger

# Create logging session
log = Logger(enable_can=True)

# Set loggers for modules
from damiao import set_damiao_logger
from lift import set_lift_logger
from chassis import set_chassis_logger

set_damiao_logger(log.module('damiao'))
set_lift_logger(log.module('lift'))
set_chassis_logger(log.module('chassis'))

# Execute sequence
with Orchestrator('seq_landing.json', logger=log.module('orchestrator')) as orch:
    orch.run()
```

---

## 7. JSON Sequence Format

Sequence files define control points at specific timestamps:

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
        "height": -5.5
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
        "yaw": 25,
        "pitch": 25,
        "roll": 20,
        "height": 0.7
      }
    }
  ]
}
```

**Field Descriptions:**

| Field | Type | Description |
|-------|------|-------------|
| `time` | float | Timestamp in seconds (ascending order required) |
| `car.speed` | float | Vehicle speed in m/s (0.0 to 2.0) |
| `car.direction` | string | "forward" or "backward" |
| `car.steering` | float | Steering angle in degrees (-30 to 30) |
| `gimbal.yaw` | float | Gimbal yaw angle in degrees |
| `gimbal.pitch` | float | Gimbal pitch angle in degrees |
| `gimbal.roll` | float | Gimbal roll angle in degrees |
| `gimbal.height` | float | Lift height in meters (can be negative) |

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
- Modular packages with clear separation of concerns

### Example:

```python
def set_pos(self, axis: str, position: float, velocity: Optional[float] = None) -> bool:
    """
    Set motor position
    
    Args:
        axis: Motor axis ('yaw', 'pitch', 'roll')
        position: Target position in degrees
        velocity: Optional velocity in degrees/second
    
    Returns:
        True if command sent successfully
    """
```

### Logging Conventions

#### New Hierarchical Logging System (Recommended)

The new `log` module provides session-based hierarchical logging with automatic directory structure:

```python
from log import Logger
from damiao import set_damiao_logger
from lift import set_lift_logger
from chassis import set_chassis_logger

# Create logging session (auto-timestamped directory)
log = Logger(enable_can=True)  # Enable CAN frame logging

# Set loggers for each module (MUST be done before using modules!)
set_damiao_logger(log.module('damiao'))
set_lift_logger(log.module('lift'))
set_chassis_logger(log.module('chassis'))

# Now use modules - all logs go to separate files
from damiao import motors
from lift import lift
from chassis import chassis

motors.set_pos('pitch', 15)  # Logs to log_file/YYYYMMDD_HHMMSS/damiao/
lift.up(100000)              # Logs to log_file/YYYYMMDD_HHMMSS/lift/
chassis.forward(0.5)         # Logs to log_file/YYYYMMDD_HHMMSS/chassis/

# Close session
log.close()
```

**Directory Structure:**
```
log_file/
└── 20250312_143205/          # Session directory (timestamp)
    ├── meta.json             # Session metadata
    ├── damiao/               # Module directory
    │   ├── app.log           # Application logs (INFO+)
    │   ├── state.log         # State logs (position, velocity)
    │   ├── sensor.log        # Sensor data (50Hz)
    │   └── can/              # CAN frames
    │       └── can_0001.log  # Raw CAN TX/RX
    ├── lift/
    │   └── ...
    └── chassis/
        └── ...
```

**Logger Interface Methods:**
- `info(msg)` - Application info messages
- `debug(msg)` - Debug messages
- `warning(msg)` - Warnings
- `error(msg)` - Errors
- `state(**kwargs)` - State variables (timestamped key=value pairs)
- `sensor(**kwargs)` - High-frequency sensor data
- `can_tx(can_id, data)` - CAN frame transmission
- `can_rx(can_id, data)` - CAN frame reception
- `flush()` - Force flush all logs to disk

#### Legacy Logging System

For legacy code in `integrate/`:

```python
from integrate.logging_system import (
    log_vehicle, log_gimbal, log_lift,
    log_error, log_success, log_warning
)

log_vehicle(f"Moving forward at {speed} m/s")
log_gimbal(f"Yaw angle set to {angle}°")
log_error(f"CAN communication failed: {e}")
```

---

## 9. Testing Instructions

### Simulation Mode

All modules support simulation mode when hardware is unavailable:

```python
# Automatic hardware detection (Windows = simulation mode)
from chassis import chassis
from damiao import motors
from lift import lift

# On Windows or without CAN hardware, automatically uses simulation
motors.set_pos('yaw', 15)   # Prints instead of sending CAN frames
lift.up(distance=100000)    # Simulates position changes
chassis.forward(speed=0.5)  # Simulates vehicle movement
```

When running without CAN hardware:
- `damiao`/`lift`/`chassis` packages automatically enable simulation mode
- Simulated controllers print actions instead of sending CAN frames
- GUI can be fully tested without physical hardware

### Debug Mode

Enable debug logging for troubleshooting:

```bash
python integrate/sequence_executor.py integrate/SequenceExample.json --debug
```

Or set environment variable:

```bash
export DEBUG=1
python integrate/remoteCtl.py
```

---

## 10. Security Considerations

### CAN Bus Security

- CAN interfaces require root privileges to configure
- Use `sudo` only for setup scripts, not for main application
- The application uses socketcan which requires appropriate permissions

### Vehicle Safety

- **Emergency stop**: Press Ctrl+C to immediately stop all movement
- **Angle limits**: Gimbal angles are automatically clamped to safe ranges
- **Speed limits**: Vehicle speed is limited to safe values (max 2.0 m/s)
- **Battery monitoring**: System monitors battery voltage, current, and temperature

### Configuration Safety

- Speed parameters are clamped to valid ranges (e.g., lift speed max 1200)
- Position limits prevent mechanical damage
- All movements have timeout protection
- NaN/Inf rejection in motor controllers

---

## 11. Anti-Patterns (AVOID)

| Anti-Pattern | Correct Approach |
|--------------|------------------|
| Direct imports from legacy modules (`damiao.py`, `upDown.py`, `vehicleCtl.py`) | Use `from damiao import motors`, `from lift import lift`, `from chassis import chassis` |
| Hardcoded CAN IDs | Use config files in package directories (`config.py`) |
| Print statements | Use new logging system (`log.Logger`) or legacy (`integrate/logging_system.py`) |
| Manual controller lifecycle management | Use singleton pattern or context managers |
| Setting logger after module initialization | Set logger BEFORE first module use: `set_*_logger()` before `motors.set_pos()` |
| Duplicate class definitions in singleton | Keep class body clean, avoid copy-paste errors |

---

## 12. Common Commands Reference

### CAN Commands (for debugging)

```bash
# Monitor CAN traffic
candump can1 | grep -v " 701 "
candump can2
candump can3

# Send manual commands (Gimbal)
cansend can3 101#92A60A3E86A60A3E  # Position command example

# Send manual commands (Lift)
cansend can1 601#23806000d0070000  # Initialize lift
cansend can1 601#237A600010270000  # Move up (10000)
cansend can1 601#4064600000000000  # Query position
```

### Log Control

Control log verbosity via command line:

| Flag | Description |
|------|-------------|
| `--log-all-off` | Disable all optional logs |
| `--log-lift-off` | Disable lift system logs |
| `--log-gimbal-off` | Disable gimbal logs |
| `--log-vehicle-off` | Disable vehicle logs |
| `--log-can-off` | Disable CAN communication logs |
| `--debug` | Enable debug logs |

---

## 13. Troubleshooting

### CAN Interface Issues

```bash
# Check interface status
ip link show can1
ip link show can2
ip link show can3

# Restart interfaces
sudo bash integrate/setup_can.sh
```

### Permission Issues

The application needs appropriate permissions for CAN access:
- Run setup script with sudo: `sudo bash integrate/setup_can.sh`
- Main application can run as regular user (uses configured interfaces)

### Module Import Errors

If modules are not found, ensure:
1. Conda environment is activated: `conda activate py313qt6`
2. Working directory is the project root
3. For new modular packages, use: `from damiao import motors`

### Simulation Mode Issues

If simulation mode doesn't work:

```python
# Force simulation mode
from chassis import ChassisController
ctrl = ChassisController(simulation=True)

from damiao import MotorController
ctrl = MotorController(configs, simulation=True)

from lift import LiftController
ctrl = LiftController(mode=ControlMode.RELATIVE, simulation=True)
```

---

## 14. Development Notes

### Adding New Features

1. **New motor types**: Add to `DM_Motor_Type` enum in `damiao/enums.py`
2. **New sequence actions**: Extend `Orchestrator` in `orchestrator/core.py`
3. **New UI components**: Add to Vue components in `web_frontend/src/components/`
4. **New motor control logic**: Extend respective controller classes

### Thread Safety

The system uses multiple threads:
- Main thread: GUI updates
- `MotorControlThread`: CAN message processing
- `MotorStatusThread`: Status polling
- CAN receive threads: Frame processing
- Simulation threads: Background state updates

New modular packages handle thread safety internally via singleton pattern with locks.

### Adding Logging to New Modules

To add logging support to a new hardware module:

1. **Create `_DummyLog` class** in `controller.py`:
```python
class _DummyLog:
    def info(self, msg): print(f'[Module] {msg}')
    def debug(self, msg): pass
    def warning(self, msg): print(f'[Module WARN] {msg}')
    def error(self, msg): print(f'[Module ERR] {msg}')
    def state(self, **kwargs): pass
    def sensor(self, **kwargs): pass
    def can_tx(self, can_id, data): pass
    def can_rx(self, can_id, data): pass
```

2. **Accept logger in controller `__init__`**:
```python
def __init__(self, ..., logger: Optional[Any] = None):
    self.log = logger if logger else _DummyLog()
```

3. **Log CAN frames in `_send_frame`** (both real and simulation mode):
```python
def _send_frame(self, can_id, data):
    self.log.can_tx(can_id, bytes(data))  # Log before simulation check
    if self.simulation:
        return True
    # ... real CAN send
```

4. **Create singleton with logger support** in `__init__.py`:
```python
class _ModuleSingleton:
    _instance: Optional[ModuleController] = None
    _logger: Optional[Any] = None
    
    @classmethod
    def set_logger(cls, logger):
        cls._logger = logger
        if cls._instance:
            cls._instance.log = logger
    
    @classmethod
    def _get_instance(cls):
        if cls._instance is None:
            cls._instance = ModuleController(logger=cls._logger)
        return cls._instance

def set_module_logger(logger):
    _ModuleSingleton.set_logger(logger)
```

5. **Usage** (logger must be set BEFORE first use):
```python
from log import Logger
from module import set_module_logger

log = Logger(enable_can=True)
set_module_logger(log.module('module'))  # Set before using module!

from module import module  # Import AFTER setting logger
module.do_something()  # Logs will be written
```

---

## 15. References

- Detailed documentation: `integrate/AGENTS.md` (600+ lines)
- Function audit report: `FUNCTION_AUDIT.md`
- Module comparison: `SimpleCar_COMPARISON.md`
- Sequence format docs: `integrate/README_sequence.md`

---

*Last Updated: 2026-03-16*  
*Status: Production Ready*  
*Test Coverage: damiao & lift packages verified 100% CAN frame compatible*

---

## 16. Recent Changes (2026-03-14 to 2026-03-16)

### New Logging System
- Added `log/` module with hierarchical directory structure
- Each module gets separate `app.log`, `state.log`, `sensor.log`, `can/*.log`
- CAN logging with buffered write (0.5s flush interval)
- Automatic log rotation at 100,000 entries per file

### New Orchestrator Module
- Added `orchestrator/` module with `Orchestrator` class
- Trajectory tracking controller with EMA smoothing
- Coordinated multi-axis movement for vehicle, gimbal, and lift
- Parallel execution using ThreadPoolExecutor

### Web Control Interface
- Added `web_backend/` with FastAPI backend
- Added `web_frontend/` with Vue.js 3 frontend
- WebSocket-based real-time communication
- HardwareManager singleton for unified hardware access

### Bug Fixes
- **Fixed**: `chassis/__init__.py` and `lift/__init__.py` had duplicate class definitions causing logger to be `None`
- **Fixed**: `lift/controller.py` wasn't logging CAN frames in simulation mode
- **Fixed**: `orchestrator/core.py` had duplicate `__init__` methods

### Known Issues
- **Logger setup order matters**: Logger must be set BEFORE first module use
  ```python
  # CORRECT
  set_damiao_logger(log.module('damiao'))
  from damiao import motors  # Import after setting logger
  
  # WRONG - won't log
  from damiao import motors  # Creates singleton with _DummyLog
  set_damiao_logger(log.module('damiao'))  # Too late!
  ```
