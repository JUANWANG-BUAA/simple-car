# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Data Collection Vehicle Control System** (数据采集车控制系统) for automated data collection using a mobile vehicle platform with gimbal and lift systems. The system runs on NVIDIA Jetson (ARM64 Linux) and communicates via CAN bus.

## Common Commands

### Environment Setup
```bash
conda env create -f environment.yml
conda activate py313qt6

# Setup CAN interfaces (requires root, run once per boot)
bash setup_can.sh
```

### Running Applications
```bash
# Main GUI application
python3 remoteCtl.py

# Sequence execution (automated control from JSON)
python3 sequence_executor.py SequenceExample.json
python3 sequence_executor.py SequenceExample.json --log-all-off  # Quiet mode
python3 sequence_executor.py SequenceExample.json --debug       # Verbose mode
```

### Testing Individual Subsystems
```bash
python3 test_lift.py           # Lift system tests
python3 test_vehicle_movement.py  # Vehicle movement tests
python3 damiao.py              # Gimbal motor tests
python3 test_sequence.py       # Sequence executor tests
```

### CAN Bus Debugging
```bash
candump can1  # Monitor lift system (250kbps)
candump can2  # Monitor vehicle control (500kbps)
candump can3  # Monitor gimbal motors (250kbps)
```

## Architecture

### Three CAN Bus Subsystems

| Interface | Subsystem | Baud Rate | Module |
|-----------|-----------|-----------|--------|
| `can1` | Lift System | 250,000 | `upDown.py` |
| `can2` | Vehicle Control | 500,000 | `vehicleCtl.py` |
| `can3` | Gimbal Motors | 250,000 | `damiao.py` |

### Core Module Hierarchy

```
remoteCtl.py (Main GUI - PyQt6)
    ├── vehicleCtl.py     # Vehicle CAN control (movement, steering)
    ├── damiao.py         # Gimbal motor control (DM servo drivers)
    └── upDown.py         # Lift system control (CAN controller)

sequence_executor.py (Automated sequence execution)
    ├── vehicleCtl.py
    ├── damiao.py
    ├── upDown.py
    ├── motor_speed_coordinator.py  # Synchronized movement
    └── logging_system.py           # Unified logging
```

### Key Classes

- **`MotorController`** (damiao.py): Controls DM10010L servo motors for gimbal (yaw/pitch/roll)
- **`CANController`** (upDown.py): Controls vertical lift actuator with absolute/relative positioning
- **`VehicleController`** (sequence_executor.py): Wraps vehicleCtl functions for sequence execution
- **`MotorControlGUI`** (remoteCtl.py): Main PyQt6 application window

## Code Conventions

### Logging System
Use the unified logging system instead of print statements:

```python
from logging_system import (
    log_vehicle, log_gimbal, log_lift,
    log_error, log_success, log_warning
)

log_vehicle(f"Moving at {speed} m/s")
log_gimbal(f"Yaw set to {angle}°")
log_error(f"CAN failed: {e}")
```

### Thread Safety
The system uses multiple threads for CAN processing. Use locks for shared resources:

```python
self.bus_lock = threading.Lock()
with self.bus_lock:
    self.bus.send(msg)
```

### Simulation Mode
All modules support simulation when hardware is unavailable (auto-detected on import failure). This allows GUI testing without physical CAN hardware.

## JSON Sequence Format

Sequences define timed control points for all subsystems:

```json
{
  "timeline": [
    {
      "time": 0,
      "car": {"speed": 0.1, "direction": "forward", "steering": 0},
      "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": -5.5}
    }
  ]
}
```

- `time`: Seconds (ascending order required)
- `car.speed`: m/s (0.0 to 2.0)
- `car.direction`: "forward" or "backward"
- `car.steering`: degrees (-30 to 30)
- `gimbal.yaw/pitch/roll`: degrees (roll: ±20°, others: ±30°)
- `gimbal.height`: decimeters

## Safety Limits

- Gimbal angles are automatically clamped to safe ranges
- Vehicle speed is limited to 2.0 m/s max
- Lift speed range: 1-1200 (arbitrary units)
- Press Ctrl+C for emergency stop during sequence execution
