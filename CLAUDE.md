# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SimpleCar is a **Data Collection Vehicle Control System** (数据采集车控制系统) running on NVIDIA Jetson (ARM64 Linux). It controls a mobile vehicle platform with gimbal and lift systems via CAN bus, with a web-based control interface.

**Primary Language:** Python 3.10+ (core), TypeScript/Vue.js (frontend)
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows (Simulation Mode)

---

## Common Commands

### Environment Setup
```bash
python3.10 -m venv venv
source venv/bin/activate  # Linux
pip install -r requirements.txt

# Setup CAN interfaces (requires root, Linux only)
sudo ip link set can1 type can bitrate 250000 && sudo ip link set can1 up
sudo ip link set can2 type can bitrate 500000 && sudo ip link set can2 up
sudo ip link set can3 type can bitrate 250000 && sudo ip link set can3 up
```

### Running Applications
```bash
# Web backend — preferred launcher from project root (handles PYTHONPATH automatically)
python main.py

# Alternative: launch from inside web_backend/
cd web_backend
python run.py

# Web frontend dev server (Terminal 2)
cd web_frontend
npm install           # First time only
npm run dev           # Dev server with hot reload (port 5173)
npm run build         # Production build to web_backend/app/static
npm run type-check    # TypeScript validation (vue-tsc --noEmit)

# Access at http://localhost:8000
```

### Testing
```bash
# Run all tests (156 tests, 70% coverage)
pytest tests/ -q

# Run a single test file
pytest tests/test_chassis.py -v
pytest tests/test_orchestrator_stop.py -v

# Run with coverage report
pytest tests/ --cov=. --cov-report=html

# Manual integration smoke tests
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py

# Quantitative experiment data (thesis)
python tests/experiment_stability.py
```

### Static Analysis
```bash
# Flake8 — currently 0 violations across all modules
python -m flake8 chassis/ damiao/ lift/ log/ orchestrator/ sensor/ web_backend/ --max-line-length=120

# Pylint per module (target: 9.0+)
python -m pylint chassis/ --disable=C0114,C0115,C0116
python -m pylint damiao/ --disable=C0114,C0115,C0116
python -m pylint lift/ --disable=C0114,C0115,C0116
python -m pylint sensor/ --disable=C0114,C0115,C0116
python -m pylint web_backend/ --disable=C0114,C0115,C0116
python -m pylint orchestrator/ --disable=C0114,C0115,C0116
python -m pylint log/ --disable=C0114,C0115,C0116

# Full code quality comparison (new vs old architecture)
python analysis/code_quality_compare.py

# Generate thesis charts
python analysis/generate_charts.py
```

---

## Architecture

### CAN Bus Subsystems

| Interface | Subsystem | Baud Rate | Python Module |
|-----------|-----------|-----------|---------------|
| `can1` | Lift System | 250,000 | `lift/` |
| `can2` | Vehicle Control | 500,000 | `chassis/` |
| `can3` | Gimbal Motors | 250,000 | `damiao/` |

### Directory Map

```
SimpleCar/
├── chassis/          # Vehicle movement (speed, steering, odometry) — 4 files
├── damiao/           # 3-axis gimbal motor control — 4 files
├── lift/             # Vertical lift actuator — 4 files
├── sensor/           # ROS sensor management + simulation — 15 files
├── orchestrator/     # Open-loop sequence execution — 2 files
├── log/              # ANSI-color logging system — 2 files
├── web_backend/
│   ├── run.py        # Entry point (uvicorn)
│   └── app/
│       ├── api/      # HTTP routes (http.py) + WebSocket commands (websocket.py)
│       ├── core/     # HardwareManager, cleanup, hardware_mode policy
│       └── services/ # _broadcast_base (CallbackBroadcastService[T]), broadcast, sensor_broadcast,
│                     # sensor_control, sequence, sequence_validation, state, logs, websocket
├── web_frontend/     # Vue.js 3 + Pinia console (8 views, 6 stores)
├── analysis/         # Code quality comparison, auto-fix, chart generation
├── tools/            # CLI utilities (query_sensor_graph, shutdown_sensor_node)
├── tests/            # 156 pytest tests (21 chassis, 6 orchestrator, 11 sensor close, etc.)
├── ros_dummy/        # Dummy ROS packages for sensor simulation
├── docs/             # Reports and documentation
├── main.py           # Top-level launcher for the web backend
└── seq_*.json        # Example sequence definitions consumed by the orchestrator
```

### Key Architecture Patterns

1. **Thread-safe singletons**: Each hardware module (`chassis/`, `damiao/`, `lift/`) exports a singleton via `__init__.py` using double-checked locking. `close()` holds the lock while clearing `_instance` to prevent races with `_get_instance()`.
2. **Simulation mode**: Auto-detected on Windows; controlled by `SIMPLECAR_HARDWARE_MODE` env var (`auto`|`simulation`|`real-strict`). Resolved in `hardware_mode.py`.
3. **HardwareManager**: Unified async facade in `web_backend/app/core/hardware.py` — wraps all hardware singletons, runs sync ops via `run_in_executor`, with a lock-free emergency stop path.
4. **Service layer**: Extracted services in `web_backend/app/services/` use `CallbackBroadcastService[T]` generic base for lifecycle management (start/stop/callback registration with error isolation).
5. **State broadcast**: 20Hz (0.05s interval) real-time system state push via WebSocket.
6. **Sequence orchestration**: Open-loop velocity preset strategy — velocity = distance / duration, with time0 closed-loop positioning and per-point timeout protection.
7. **Sequence validation**: Centralized schema/range validation in `sequence_validation.py` — shared by HTTP and WebSocket entry points.
8. **Cleanup**: Signal handlers set an event and call registered cleanup callbacks, but do NOT raise exceptions or perform blocking work inside the signal context.

---

## Code Style

### Naming Conventions
- **Classes**: PascalCase (`ChassisController`, `MotorController`)
- **Functions/Methods**: snake_case (`send_control`, `move_up`)
- **Constants**: UPPER_SNAKE_CASE (`GEAR_D`, `CAN_CHANNEL`)
- **Private methods**: leading underscore (`_setup_can_interface`)

### Module Singleton Pattern
Each hardware module exports a singleton with double-checked locking:
```python
class _ModuleSingleton:
    _instance = None
    _lock = threading.Lock()

    @classmethod
    def _get_instance(cls, simulation=False):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = SomeController(simulation=simulation)
        return cls._instance

    @classmethod
    def close(cls):
        with cls._lock:           # lock held during teardown
            if cls._instance:
                cls._instance.close()
                cls._instance = None
```

### Frontend Conventions
- All Vue components use `<script setup lang="ts">`
- Pinia stores use Composition API style (`defineStore` with refs/computed)
- WebSocket client in `src/utils/websocket.ts`; HTTP helper in `src/utils/api.ts`
- Types centralized in `src/types/index.ts`
- UI components in `src/components/ui/` (Badge, Button, Card, Icon, ToastContainer)
- Design tokens in `src/styles/design-system.scss`; mixins in `mixins-v2.scss`
- Path alias `@/` maps to `src/`
- Visual language: **Industrial Control Panel v4.0** — warm cream base (`#faf9f5`), terracotta accent (`#c56a4a`), desaturated subsystem colors, border-based separation, minimal shadows. Fonts: `var(--font-heading)` for titles, `var(--font-family)` for body, `var(--font-mono)` for telemetry/PID/timestamps.

### Page Layout Standard
Every view follows this rhythm (see `docs/superpowers/plans/` for full spec):
```text
Page Header  (eyebrow 12px mono → h1 → subtitle 1-line)
Action Bar   (primary/secondary/danger groups, 48–56px target height)
Main Area    (feedback panel adjacent to control panel)
Secondary    (presets / logs / file list / collapsed help)
```
Desktop-first. Mobile uses view-switching (library↔editor) for complex pages like Sequence; overlays only for inspectors. No decorative animations — functional signals only (recording pulse, emergency alert, sequence progress).

---

## Important Notes

- **Windows = Simulation**: All hardware modules auto-detect Windows and run in simulation mode. Override via `SIMPLECAR_HARDWARE_MODE` env var (`auto` | `simulation` | `real-strict`)
- **CAN requires root**: Linux CAN interfaces need root or `can` group membership
- **PYTHONPATH**: Run commands from project root or ensure `PYTHONPATH` includes the project directory
- **Flake8**: Maintained at 0 violations across all modules. Run before committing.
- **Frontend dev proxy**: Vite dev server proxies `/api` and `/ws` to `http://localhost:8000`

---

## Related Documentation

- `AGENTS.md` — Exhaustive knowledge base: API usage, testing strategy, deployment, full change history
- `docs/API_REFERENCE.md` — Complete API documentation
- `web_frontend/DESIGN_SPEC.md` — Visual design specification (v4.0 industrial control panel)
- `docs/superpowers/plans/` — Implementation plans for major redesigns
- `analysis/` — Code quality tooling (comparison script, auto-fix, chart generation)
