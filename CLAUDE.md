# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SimpleCar is a **Data Collection Vehicle Control System** (数据采集车控制系统) running on NVIDIA Jetson (ARM64 Linux). It controls a mobile vehicle platform with gimbal and lift systems via CAN bus, with a web-based control interface.

**Primary Language:** Python 3.10+ (core), TypeScript/JavaScript (frontend)
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows (Simulation Mode)

---

## Common Commands

### Environment Setup
```bash
# Create conda environment (recommended)
conda env create -f integrate/environment.yml
conda activate car

# Or use venv
python3.10 -m venv venv
source venv/bin/activate  # Linux
pip install -r requirements.txt

# Setup CAN interfaces (requires root, Linux only)
sudo bash integrate/setup_can.sh
```

### Running Applications
```bash
# Web backend (recommended)
cd web_backend
python run.py        # Terminal 1

# Web frontend
cd web_frontend
npm run dev         # Terminal 2 (dev mode)
npm run build       # Production build

# Access at http://localhost:8000
```

### Testing
```bash
# Module tests (simulation mode on Windows)
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py
python tests/test_complex_motion.py
```

---

## Architecture

### Three CAN Bus Subsystems

| Interface | Subsystem | Baud Rate | Python Module |
|-----------|-----------|-----------|---------------|
| `can1` | Lift System | 250,000 | `lift/` |
| `can2` | Vehicle Control | 500,000 | `chassis/` |
| `can3` | Gimbal Motors | 250,000 | `damiao/` |

### High-Level Structure

```
SimpleCar/
├── chassis/           # Vehicle movement (speed, steering, odometry)
├── damiao/           # 3-axis gimbal (Yaw/Pitch/Roll) motor control
├── lift/             # Vertical lift actuator control
├── log/              # Colorful logging with ANSI colors
├── orchestrator/     # Sequence execution + trajectory tracking
├── web_backend/     # FastAPI + WebSocket control server
├── web_frontend/     # Vue.js + Pinia control interface
├── tests/            # Test files
├── docs/             # Documentation
└── integrate/        # Legacy PyQt6 GUI (deprecated)
```

### Key Architecture Patterns

1. **Thread-safe singletons**: Each hardware module (`chassis`, `damiao`, `lift`) exports a singleton instance
2. **Simulation mode**: Auto-detected on Windows; pass `simulation=True` to force
3. **WebSocket control**: Real-time command streaming via `web_backend/app/api/websocket.py`
4. **HardwareManager**: Unified async interface in `web_backend/app/core/hardware.py`
5. **State broadcast**: 20Hz real-time state updates via WebSocket
6. **Log aggregation**: `backend` module collects logs from all modules

---

## Recent Changes (2026-03-18)

### Code Cleanup
- Removed ~300 lines of dead/deprecated code
- Consolidated duplicate code in `chassis`, `damiao`, `lift` modules
- Removed unused methods: `turn_left/right/left_backward/right_backward` from chassis
- Removed unused SDO query methods from damiao

### Log System Enhancement
- Backend logs now aggregated in `backend/` module
- HTTP and WebSocket requests logged
- Frontend: Colorful log display (module names purple, numbers cyan, status words colored)
- Frontend: Reverse log order (newest first)
- Frontend: Flush button for manual refresh

### UI Optimization
- Gimbal/Lift pages: Action buttons moved to top action bar
- No scrolling needed for common operations
- Status indicator shows enable/disable state

---

## Hardware Configuration

### Gimbal Motors (DM10010L)
- Yaw (0x001): ±22.5°
- Pitch (0x002): ±15°
- Roll (0x003): ±15°

### Lift System
- Position: 10000 pulses = 1mm
- Speed: 1-1200 (arbitrary units)
- Modes: Relative (0) / Absolute (1)

### Vehicle
- Max speed: 2.0 m/s
- CAN ID: 0x98C4D2D0

---

## API Reference

### HTTP API
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/state` | 获取系统状态 |
| POST | `/api/emergency_stop` | 紧急停止 |
| GET | `/api/logs` | 获取日志文件列表 |
| GET | `/api/logs/{path}` | 读取日志文件 |
| GET | `/api/sequences` | 获取序列文件列表 |

### WebSocket
- URL: `ws://localhost:8000/ws`
- See `docs/API_REFERENCE.md` for full message format

---

## Code Style

### Naming Conventions
- **Classes**: PascalCase (`ChassisController`, `MotorController`)
- **Functions/Methods**: snake_case (`send_control`, `move_up`)
- **Constants**: UPPER_SNAKE_CASE (`GEAR_D`, `CAN_CHANNEL`)
- **Private methods**: leading underscore (`_setup_can_interface`)

### Module Structure Pattern
Each hardware module follows this pattern:
```python
# module/__init__.py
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

## Important Notes

- **Windows = Simulation**: All hardware modules auto-detect Windows and run in simulation mode
- **CAN requires root**: Linux CAN interfaces need root or `can` group membership
- **WebSocket latency**: Default broadcast frequency is 20Hz in `web_backend/app/core/hardware.py`
- **Sequence JSON**: Timeline format documented in `integrate/README_sequence.md`
- **integrate/ deprecated**: Legacy PyQt6 GUI, use web interface instead

---

## Related Documentation

- `docs/API_REFERENCE.md` - Complete API documentation
- `docs/PROJECT_STRUCTURE.md` - Detailed project structure
- `AGENTS.md` - Comprehensive knowledge base with testing strategy, deployment guide
- `README.md` - User-facing documentation
