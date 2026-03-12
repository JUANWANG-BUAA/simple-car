# AGENTS.md - 数据采集车控制系统 (Data Collection Vehicle Control System)

## Project Overview

This is a **Data Collection Vehicle Control System** (数据采集车控制系统) designed for automated data collection using a mobile vehicle platform. The system controls three main subsystems via CAN bus communication:

- **Vehicle Movement** (车辆控制): Forward/backward movement, steering, speed control
- **Gimbal System** (云台控制): 3-axis stabilization (Yaw/Pitch/Roll) using servo motors
- **Lift System** (升降控制): Vertical height adjustment for sensor platform

### Key Capabilities

- Real-time manual control via remote controller (CAN bus)
- Automated sequence execution from JSON timeline files
- PyQt6-based GUI for monitoring and configuration
- **Simulation mode for testing without hardware**
- **Unified logging system with configurable verbosity**
- **Modular motor control packages** (damiao & lift)

## Technology Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.13+ |
| GUI Framework | PyQt6 6.7.1 |
| CAN Communication | python-can 4.6.1 |
| Environment | Conda (miniconda3) |
| Platform | Linux (NVIDIA Jetson / ARM64) |

### Python Dependencies

Core dependencies are managed via Conda environment (`environment.yml`):

```yaml
- python=3.13
- pyqt=6.7.1
- pip dependencies:
  - python-can==4.6.1
  - numpy==2.3.4
  - pyyaml>=6.0  # For configuration files
```

## Hardware Architecture

### CAN Bus Configuration

The system uses three CAN interfaces with different baud rates:

| Interface | Subsystem | Baud Rate | Purpose |
|-----------|-----------|-----------|---------|
| `can1` | Lift System | 250,000 | Vertical actuator control (SDO protocol) |
| `can2` | Vehicle Control | 500,000 | Vehicle movement commands |
| `can3` | Gimbal Motors | 250,000 | Yaw/Pitch/Roll servo control |

### Motor Configuration

**Gimbal Motors (DM10010L servo motors):**
- Yaw (偏航角): CAN ID `0x001`, MST ID `0x701`, Range: ±22.5°
- Pitch (俯仰角): CAN ID `0x002`, MST ID `0x702`, Range: ±15°
- Roll (翻滚角): CAN ID `0x003`, MST ID `0x703`, Range: ±15°
- Protocol: Custom DM servo protocol (float32 position/velocity commands)

**Lift System:**
- CAN ID: `0x601` (Command), `0x0581` (Feedback)
- Position unit: pulses (1000 pulses = 1mm, 1,000,000 pulses = 1m)
- Speed range: 1-1200 (arbitrary units)
- Control modes: Relative position (mode=0), Absolute position (mode=1)
- Protocol: Standard CANopen SDO

## Project Structure

```
├── Core Control Modules
│   ├── vehicleCtl.py              # Vehicle CAN control (movement, steering)
│   ├── damiao.py                  # Legacy: Gimbal motor control (deprecated)
│   ├── upDown.py                  # Legacy: Lift system control (deprecated)
│   │
│   ├── damiao/                    # NEW: Modular gimbal motor package
│   │   ├── __init__.py
│   │   ├── simple_api.py          # Global singleton: motors.set_pos('yaw', 15)
│   │   ├── core/                  # Enums, models, config
│   │   ├── controller/            # CAN interface, command builder, parser
│   │   ├── utils/                 # Angle types, config
│   │   └── tests/                 # 88 unit tests
│   │
│   └── lift/                      # NEW: Modular lift control package
│       ├── __init__.py
│       ├── simple_api.py          # Global singleton: lift.up(distance=100000)
│       ├── core/                  # Enums (ControlMode), models (LiftConfig)
│       ├── controller/            # LiftController, CAN interface, SDO commands
│       └── tests/                 # 88 unit tests
│
├── Application Layer
│   ├── remoteCtl.py               # Main GUI application (PyQt6)
│   ├── sequence_executor.py       # Automated sequence execution engine
│   └── sequence_executor_ui.py    # Sequence executor GUI component
│
├── Support Modules
│   ├── logging_system.py          # Unified logging with category control
│   ├── motor_speed_coordinator.py # Speed coordination for synchronized movement
│   └── motor_presets.json         # Preset position configurations
│
├── Configuration Files
│   ├── motor_control_params.json  # Motor velocity/angle limits
│   ├── gimbal_config.yaml         # Gimbal motor configurations
│   ├── motor_specs.yaml           # DM motor specifications
│   ├── timing.yaml                # Control timing parameters
│   ├── SequenceExample.json       # Example sequence timeline
│   ├── seq_takeoff.json           # Takeoff sequence preset
│   ├── seq_landing.json           # Landing sequence preset
│   └── setup_can.sh               # CAN interface setup script
│
├── Test Files
│   ├── test_sequence.py           # Sequence executor test
│   ├── test_lift.py               # Legacy lift test (deprecated)
│   ├── test_vehicle_movement.py   # Vehicle movement test
│   └── test_*.py                  # Various other tests
│
└── Documentation
    ├── README_sequence.md         # Sequence format documentation
    ├── check_can_cmd.txt          # CAN command reference
    └── logging_usage_guide.py     # Logging system usage examples
```

## New Modular Architecture (Post-Refactor)

### Damiao Package (Gimbal Motors)

**Simple API (Recommended):**
```python
from damiao.simple_api import motors

# Set single axis
motors.set_pos('yaw', 15)           # 15 degrees
motors.set_pos('pitch', -10, vel=5)  # with velocity

# Batch control
motors.set_pos({'yaw': 15, 'pitch': -10, 'roll': 5})

# Query position
yaw_pos = motors.get_pos('yaw')

# Auto cleanup on exit (singleton pattern)
```

**Full Controller API:**
```python
from damiao import MotorController, DmActData, DM_Motor_Type

configs = [
    DmActData(motor_type=DM_Motor_Type.DM10010L, can_id=0x001, ...),
]
with MotorController(configs, simulation=True) as ctrl:
    ctrl.set_pos_vel(0x001, position=0.5, velocity=0.8)
```

**Test Coverage:** 88 tests, CAN frame byte-level verified 100% compatible with original

### Lift Package (Lift System)

**Simple API (Recommended):**
```python
from lift.simple_api import lift

# Relative mode (default)
lift.up(distance=100000)      # Move up 100000 pulses (~10mm)
lift.down(distance=50000)     # Move down 50000 pulses

# Absolute mode (requires mode=1)
lift.move_to(position=200000)  # Move to absolute position

# Query
pos = lift.get_position()      # Get current position in pulses

# Auto cleanup on exit (singleton pattern)
```

**Full Controller API:**
```python
from lift import LiftController, LiftConfig
from lift.core.enums import ControlMode

config = LiftConfig(
    can_channel='can1',
    control_mode=ControlMode.RELATIVE,
    default_speed=1000
)
with LiftController(config, simulation=True) as ctrl:
    ctrl.up(distance=100000)
    position = ctrl.query()
```

**Test Coverage:** 88 tests, CAN frame byte-level verified 100% compatible with original upDown.py

## Build and Run Commands

### Environment Setup

```bash
# Create conda environment
conda env create -f environment.yml
conda activate py313qt6

# Setup CAN interfaces (requires root)
bash setup_can.sh
# Or manually:
sudo ifconfig can1 down && sudo ip link set can1 type can bitrate 250000 && sudo ifconfig can1 up
sudo ifconfig can2 down && sudo ip link set can2 type can bitrate 500000 && sudo ifconfig can2 up
sudo ifconfig can3 down && sudo ip link set can3 type can bitrate 250000 && sudo ifconfig can3 up
```

### Running the Application

```bash
# Main GUI application
python3 remoteCtl.py

# Run sequence execution (CLI mode)
python3 sequence_executor.py SequenceExample.json

# Run with minimal logging
python3 sequence_executor.py SequenceExample.json --log-all-off

# Test new modular packages
python -m pytest damiao/tests/ -v    # Run all damiao tests
python -m pytest lift/tests/ -v      # Run all lift tests

# Legacy tests (still functional)
python3 test_lift.py                 # Test lift system
python3 vehicleCtl.py                # Test vehicle control
python3 damiao.py                    # Test gimbal motors
python3 test_sequence.py             # Test sequence execution
```

### Running Tests

```bash
# All tests
python -m pytest damiao/tests/ lift/tests/ -v

# Quick test (no verbose output)
python -m pytest damiao/tests/ lift/tests/ -q

# With coverage report
python -m pytest damiao/tests/ lift/tests/ --cov=damiao --cov=lift

# Specific test module
python -m pytest damiao/tests/test_controller/test_motor_controller.py -v
python -m pytest lift/tests/test_controller/test_lift_controller.py -v
```

### Sequence Execution

Sequences are JSON files defining timed control points:

```bash
# Basic execution
python3 sequence_executor.py SequenceExample.json

# Quiet mode (minimal output)
python3 sequence_executor.py SequenceExample.json --log-all-off

# Debug mode (verbose output)
python3 sequence_executor.py SequenceExample.json --debug
```

## JSON Sequence Format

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

**Field descriptions:**
- `time`: Timestamp in seconds (must be in ascending order)
- `car.speed`: Vehicle speed in m/s (0.0 to 2.0)
- `car.direction`: "forward" or "backward"
- `car.steering`: Steering angle in degrees (-30 to 30)
- `gimbal.yaw/pitch/roll`: Gimbal angles in degrees
- `gimbal.height`: Lift height in decimeters

## Code Style Guidelines

### Naming Conventions

- **Classes**: PascalCase (e.g., `MotorController`, `LiftController`)
- **Functions/Methods**: snake_case (e.g., `send_control_command`, `move_up`)
- **Constants**: UPPER_SNAKE_CASE (e.g., `GEAR_D`, `CAN_INTERFACE`)
- **Private methods**: leading underscore (e.g., `_setup_can_interface`)

### Code Organization

- Use type hints for function parameters and return values
- Include docstrings for classes and public methods
- Keep hardware initialization in dedicated methods
- Use context managers (`with` statements) for resource cleanup
- Modular packages with clear separation of concerns

Example:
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

Use the unified logging system instead of raw print statements:

```python
from logging_system import (
    log_vehicle, log_gimbal, log_lift,
    log_error, log_success, log_warning
)

# System-specific logs
log_vehicle(f"Moving forward at {speed} m/s")
log_gimbal(f"Yaw angle set to {angle}°")
log_lift(f"Height adjusted to {height}m")

# Always-visible logs
log_error(f"CAN communication failed: {e}")
log_success("Sequence completed successfully")
log_warning("Motor approaching limit")
```

## Testing Instructions

### Running Tests

```bash
# Test new modular packages (recommended)
python -m pytest damiao/tests/ -v    # 88 tests
python -m pytest lift/tests/ -v      # 88 tests

# Legacy tests (still functional)
python3 test_lift.py                 # Test lift system
python3 test_vehicle_movement.py     # Test vehicle movement
python3 test_sequence.py             # Test sequence execution
python3 test_logging_system.py       # Test logging system
```

### Simulation Mode

All modules support simulation mode when hardware is unavailable:

```python
# Automatic hardware detection
from damiao.simple_api import motors
from lift.simple_api import lift

# On Windows or without CAN hardware, automatically uses simulation mode
motors.set_pos('yaw', 15)   # Prints instead of sending CAN frames
lift.up(distance=100000)    # Simulates position changes
```

When running without CAN hardware:
- `damiao`/`lift` packages automatically enable simulation mode
- Simulated controllers print actions instead of sending CAN frames
- Full test suites run without physical hardware
- GUI can be fully tested without physical hardware

### CAN Frame Verification

Both new packages have been verified to produce **byte-identical** CAN frames compared to original code:

```python
# Verification command (already done)
python verify_can_frames.py      # damiao: 100% match
python verify_lift_frames.py     # lift: 100% match
```

### Debug Mode

Enable debug logging for troubleshooting:

```bash
python3 sequence_executor.py SequenceExample.json --debug
```

Or set environment variable:
```bash
export DEBUG=1
python3 remoteCtl.py
```

## Security Considerations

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

## Common Commands Reference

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

### Preset Management

Presets are stored in `motor_presets.json`:

```json
{
    "preset1": {
        "yaw_position": 0.0,
        "pitch_position": 0.0,
        "roll_position": 0.0,
        "lift_position": -5.0,
        "yaw_velocity": 0.8,
        "pitch_velocity": 0.8,
        "roll_velocity": 0.5
    }
}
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

Or via environment variables:
```bash
export LOG_ALL_OFF=1
export DEBUG=1
```

## Troubleshooting

### CAN Interface Issues

```bash
# Check interface status
ip link show can1
ip link show can2
ip link show can3

# Restart interfaces
sudo bash setup_can.sh
```

### Permission Issues

The application needs appropriate permissions for CAN access:
- Run setup script with sudo: `sudo bash setup_can.sh`
- Main application can run as regular user (uses configured interfaces)

### Module Import Errors

If modules are not found, ensure:
1. Conda environment is activated: `conda activate py313qt6`
2. Working directory is the project root
3. For new modular packages, use: `from damiao.simple_api import motors`

### Simulation Mode Issues

If simulation mode doesn't work:
```python
# Force simulation mode
from damiao import MotorController
ctrl = MotorController(configs, simulation=True)

from lift import LiftController
ctrl = LiftController(config, simulation=True)
```

## Development Notes

### Adding New Features

1. **New motor types**: Add to `DM_Motor_Type` enum in `damiao/core/enums.py`
2. **New sequence actions**: Extend `SequenceExecutor` in `sequence_executor.py`
3. **New UI components**: Add to `MotorControlGUI` in `remoteCtl.py`
4. **New motor control logic**: Extend respective controller classes

### Migration from Legacy Code

**From damiao.py to damiao package:**
```python
# Old (monolithic)
from damiao import MotorController
motor = damiao.DmActData(...)

# New (modular)
from damiao.simple_api import motors
motors.set_pos('yaw', 15)
```

**From upDown.py to lift package:**
```python
# Old (monolithic)
from upDown import CANController
ctrl = CANController(can_channel='can1', mode=0)

# New (modular)
from lift.simple_api import lift
lift.up(distance=100000)
```

### Thread Safety

The system uses multiple threads:
- Main thread: GUI updates
- `MotorControlThread`: CAN message processing
- `MotorStatusThread`: Status polling
- CAN receive threads: Frame processing

New modular packages handle thread safety internally:
```python
# Thread-safe singleton
from damiao.simple_api import motors  # Thread-safe
from lift.simple_api import lift      # Thread-safe
```

For direct controller access, use locks:
```python
self.bus_lock = threading.Lock()
with self.bus_lock:
    self.bus_instance.send(msg)
```

### Testing Guidelines

1. **Unit tests**: Add to `damiao/tests/` or `lift/tests/`
2. **Integration tests**: Use `test_integration/` directories
3. **CAN frame verification**: Always verify against original code
4. **Simulation mode**: Test both with and without hardware

---

*Created: 2026-03-09*  
*Updated: 2026-03-09 (Added damiao & lift modular packages)*  
*Project: Data Collection Vehicle Control System (数据采集车控制系统)*  
*Platform: NVIDIA Jetson / ARM64 Linux*  
*Status: damiao & lift packages refactored, 176 tests passing, CAN frame compatibility verified*
