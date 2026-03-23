# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SimpleCar is a **Data Collection Vehicle Control System** (数据采集车控制系统) running on NVIDIA Jetson (ARM64 Linux). It controls a mobile vehicle platform with gimbal and lift systems via CAN bus, with a web-based control interface.

**Primary Language:** Python 3.10+ (core), TypeScript/JavaScript (frontend)
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows (Simulation Mode)
**Node.js:** >=16.0.0 required for frontend

---

## Common Commands

### Environment Setup
```bash
# Create conda environment (recommended)
conda env create -f integrate/environment.yml
conda activate car

# Or use venv
python3.10 -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows
pip install -r requirements.txt

# Setup CAN interfaces (requires root, Linux only)
sudo bash integrate/setup_can.sh
```

### Running Applications
```bash
# Web backend (Terminal 1)
cd web_backend
python run.py

# Web frontend development (Terminal 2)
cd web_frontend
npm install           # First time only
npm run dev           # Dev server with hot reload
npm run build         # Production build to web_backend/app/static
npm run type-check    # TypeScript validation

# Access at http://localhost:8000
```

### Testing
```bash
# Run from project root to ensure correct imports
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py
python tests/test_complex_motion.py
python tests/test_openloop_orchestrator.py
```

### CAN Bus Debugging (Linux only)
```bash
candump can1  # Monitor lift system (250kbps)
candump can2  # Monitor vehicle control (500kbps)
candump can3  # Monitor gimbal motors (250kbps)
```

---

## Architecture

### CAN Bus Subsystems

| Interface | Subsystem | Baud Rate | Python Module |
|-----------|-----------|-----------|---------------|
| `can1` | Lift System | 250,000 | `lift/` |
| `can2` | Vehicle Control | 500,000 | `chassis/` |
| `can3` | Gimbal Motors | 250,000 | `damiao/` |

### Directory Structure

```
SimpleCar/
├── chassis/              # Vehicle movement (speed, steering, odometry)
├── damiao/               # 3-axis gimbal (Yaw/Pitch/Roll) motor control
├── lift/                 # Vertical lift actuator control
├── log/                  # Colorful logging with ANSI colors
├── orchestrator/         # Sequence execution (open-loop velocity preset)
├── sensor_manager_module/ # ROS sensor management (simulation support)
│   ├── core.py           # Core sensor management logic
│   ├── sensor_manager_v2.py  # Main SensorManagerV2 class
│   ├── ros_query.py      # ROS node/topic query functionality
│   └── file_browser.py   # Recording file browser
├── web_backend/          # FastAPI + WebSocket control server
│   ├── run.py            # Entry point
│   └── app/
│       ├── api/          # HTTP + WebSocket routes
│       └── core/         # HardwareManager, cleanup, log streaming
├── web_frontend/         # Vue.js + Pinia control interface
├── tests/                # Test files
├── integrate/            # Legacy PyQt6 GUI (deprecated, see integrate/CLAUDE.md)
└── docs/                 # Documentation (API_REFERENCE.md, PROJECT_STRUCTURE.md)
```

### Key Architecture Patterns

1. **Thread-safe singletons**: Each hardware module exports a singleton via `__init__.py`
2. **Simulation mode**: Auto-detected on Windows; pass `simulation=True` to force
3. **WebSocket control**: Real-time command streaming via `web_backend/app/api/websocket.py`
4. **HardwareManager**: Unified async interface in `web_backend/app/core/hardware.py`
5. **State broadcast**: 20Hz real-time state updates via WebSocket (2Hz for sensors)
6. **Resource cleanup**: `web_backend/app/core/cleanup.py` handles graceful shutdown (signals, subprocesses, threads)
7. **Sensor management**: `sensor_manager_module/` provides ROS sensor control with auto simulation mode detection

---

## Code Style

### Naming Conventions
- **Classes**: PascalCase (`ChassisController`, `MotorController`)
- **Functions/Methods**: snake_case (`send_control`, `move_up`)
- **Constants**: UPPER_SNAKE_CASE (`GEAR_D`, `CAN_CHANNEL`)
- **Private methods**: leading underscore (`_setup_can_interface`)

### Module Structure Pattern
Each hardware module (`chassis/`, `damiao/`, `lift/`) follows this pattern:
```python
# module/__init__.py exports singleton
from .controller import SomeController

class _ModuleSingleton:
    _instance = None
    _lock = threading.Lock()

    @classmethod
    def _get_instance(cls, simulation=False):
        # Double-checked locking pattern
        ...

    @classmethod
    def some_method(cls, ...):
        return cls._get_instance().some_method(...)

# Usage: from module import module_singleton
module_singleton = _ModuleSingleton
```

---

## Important Notes

- **Windows = Simulation**: All hardware modules auto-detect Windows and run in simulation mode
- **CAN requires root**: Linux CAN interfaces need root or `can` group membership (`sudo usermod -aG can $USER`)
- **PYTHONPATH**: Run commands from project root or ensure `PYTHONPATH` includes the project directory
- **WebSocket latency**: Default broadcast frequency is 20Hz in `hardware.py` (2Hz for sensor status)
- **Sequence JSON**: Timeline format documented in `integrate/README_sequence.md`
- **integrate/ deprecated**: Legacy PyQt6 GUI, use web interface instead. See `integrate/CLAUDE.md` for legacy docs.
- **Frontend dev server**: Vite dev server on port 5173 proxies API to backend on 8000
- **Production build**: `npm run build` outputs to `web_backend/app/static`, served by FastAPI at `/`

---

## Related Documentation

- `docs/API_REFERENCE.md` - Complete API documentation
- `docs/PROJECT_STRUCTURE.md` - Detailed project structure
- `AGENTS.md` - Comprehensive knowledge base with testing strategy, deployment guide, and recent changes
