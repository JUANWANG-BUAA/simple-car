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
conda activate py313qt6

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
python test_chassis_simple.py
python test_damiao_lift.py
python test_complex_motion.py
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
├── integrate/        # Legacy PyQt6 GUI + utilities
├── docs/             # Documentation
└── main.py           # Entry point with demo
```

### Key Architecture Patterns

1. **Thread-safe singletons**: Each hardware module (`chassis`, `damiao`, `lift`) exports a singleton instance
2. **Simulation mode**: Auto-detected on Windows; pass `simulation=True` to force
3. **WebSocket control**: Real-time command streaming via `web_backend/app/api/websocket.py`
4. **HardwareManager**: Unified async interface in `web_backend/app/core/hardware.py`
5. **State broadcast**: 20Hz real-time state updates via WebSocket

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

## Code Optimization Notes

The codebase has been optimized for maintainability:

- **HardwareManager async wrapper**: Common async patterns extracted to `_exec_async()` method
- **Chassis controller**: Duration handling unified in `_drive_with_duration()`
- **Damiao module**: CAN ID lookup unified in `_get_motor_id()`

These are internal implementation details - all public APIs remain unchanged.

---

## Important Notes

- **Windows = Simulation**: All hardware modules auto-detect Windows and run in simulation mode
- **CAN requires root**: Linux CAN interfaces need root or `can` group membership
- **WebSocket latency**: Default broadcast frequency is 20Hz in `web_backend/app/core/hardware.py`
- **Sequence JSON**: Timeline format documented in `integrate/README_sequence.md`

---

## Related Documentation

- `docs/API_REFERENCE.md` - Complete API documentation
- `AGENTS.md` - Comprehensive knowledge base with testing strategy, deployment guide
- `integrate/CLAUDE.md` - Legacy integrate/ folder specific guidance
