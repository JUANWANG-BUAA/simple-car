# SimpleCar - PROJECT KNOWLEDGE BASE

**Generated:** 2026-03-11
**Commit:** 57228e5
**Branch:** master

## OVERVIEW

Python-based **Data Collection Vehicle Control System** (数据采集车控制系统) for automated data collection using a mobile vehicle platform with gimbal and lift subsystems. Runs on NVIDIA Jetson (ARM64 Linux), communicates via CAN bus.

## STRUCTURE

```
SimpleCar/
├── main.py                 # Entry point
├── chassis/                # Vehicle movement control package
├── damiao/                 # Gimbal motor control package
├── lift/                   # Lift system control package
├── integrate/              # Legacy code + GUI + sequences (detailed docs: ./integrate/AGENTS.md)
├── SimpleCar_COMPARISON.md
└── FUNCTION_AUDIT.md
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Run GUI | `python main.py` or `integrate/remoteCtl.py` | PyQt6 application |
| Run sequences | `integrate/sequence_executor.py <json>` | Automated control |
| Motor control API | `damiao/simple_api.py`, `lift/simple_api.py` | Recommended interfaces |
| CAN config | `integrate/setup_can.sh` | Requires root |
| Legacy code | `integrate/vehicleCtl.py`, `integrate/upDown.py`, `integrate/damiao.py` | Deprecated |
| Detailed docs | `integrate/AGENTS.md` | 600+ lines comprehensive |

## CONVENTIONS (THIS PROJECT)

- **Logging**: Use unified logging system (`integrate/logging_system.py`)
- **Entry**: `main.py` initializes all subsystems
- **CAN**: 3 interfaces (can1/lift: 250k, can2/vehicle: 500k, can3/gimbal: 250k)
- **Simulation**: Auto-detected when CAN hardware unavailable

## ANTI-PATTERNS (THIS PROJECT)

- Direct imports from legacy modules (`damiao.py`, `upDown.py`) → Use `damiao/simple_api` or `lift/simple_api`
- Hardcoded CAN IDs → Use config files in `integrate/`
- Print statements → Use logging system

## UNIQUE STYLES

- Modular packages (`chassis/`, `damiao/`, `lift/`) with `simple_api.py` singletons
- JSON sequence files for timed automation (`seq_takeoff.json`, `seq_landing.json`)
- No standard CI/build configs - manual build required
- Chinese terminology in code comments (云台, 车辆控制, 升降控制)

## COMMANDS

```bash
# Environment
conda env create -f integrate/environment.yml
conda activate py313qt6
sudo bash integrate/setup_can.sh

# Run
python main.py                              # Full system
python integrate/sequence_executor.py integrate/SequenceExample.json

# Test
pytest damiao/tests/ lift/tests/ -v
python integrate/test_lift.py
python integrate/test_vehicle_movement.py
```

## NOTES

- integrate/AGENTS.md has 600+ lines of detailed documentation
- Legacy code in integrate/ still functional but deprecated
- All modules support simulation mode for testing without hardware
