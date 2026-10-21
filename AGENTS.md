<!-- AGENTS.md for SimpleCar -->
# SimpleCar - AI Agent Knowledge Base

**Project:** 数据采集车控制系统 (Data Collection Vehicle Control System, graduate thesis project)
**Language:** Chinese (zh-CN) documentation / English code comments and docstrings
**Platform:** NVIDIA Jetson (ARM64 Linux) / Ubuntu 18.04+ / Windows/macOS (Simulation Mode)

> This file is the entry point for AI coding agents. Companion agent docs in this repo:
> `CLAUDE.md`, `QWEN.md`, `SIMPLECAR_DEVELOPMENT_SKILL.md` (handoff reading),
> `sensor/AGENTS.md`, `web_frontend/src/views/AGENTS.md` (subdirectory conventions).
> `docs/DOCUMENTATION_GUIDE.md` explains which docs in `docs/` reflect the current
> system and which are historical snapshots — consult it before trusting any report.

---

## 1. Project Overview

SimpleCar is a Python-based control system for an automated data collection vehicle platform. It manages four hardware subsystems over CAN bus and exposes them through a web-based control console (Vue 3 + FastAPI + WebSocket):

- **Chassis (底盘/车辆控制)**: Vehicle movement, steering, speed control, battery monitoring, wheel speed feedback, odometry tracking
- **Damiao (达妙/云台控制)**: 3-axis gimbal (Yaw/Pitch/Roll) using DM10010L servo motors
- **Lift (升降控制)**: Vertical height adjustment for the sensor platform (relative/absolute position modes, CANopen SDO protocol)
- **Sensors (传感器管理)**: ROS sensor node lifecycle management (GPS, Camera, ZED2, LiDAR) with record/replay and automatic simulation mode

### Key Capabilities

- Real-time manual control via web interface (`web_frontend/` + `web_backend/`)
- Automated sequence execution from JSON timeline files (`orchestrator/core.py`), with a visual sequence editor (`SequenceManageView.vue`)
- **Simulation mode** for development without hardware — automatic on Windows/macOS, policy-controlled on Linux (`SIMPLECAR_HARDWARE_MODE`)
- **Colorful ANSI logging system** (`log/`) with file output, in-memory streaming, and real-time push over `/ws/logs`
- **Modular hardware packages** with thread-safe singletons (`chassis/`, `damiao/`, `lift/`) built on `base.HardwareSingleton`
- **Odometer** for real-time vehicle position tracking
- **Open-loop sequence orchestrator** with velocity preset for coordinated multi-axis movement
- **Sensor management**: start/stop ROS nodes, rosbag/KITTI record & replay, PID/PGID process monitoring, ROS graph visualization (Nodes/Topics/Processes)
- **Linux ROS bridge** (optional): `sensor.start()` publishes `/simplecar/gimbal_attitude` and `/simplecar/lift_height`; `sensor.record()` starts `kitti_recorder` writing `rosbag/` and `simplecar_pose/`. See `ROS_BRIDGE_DEPLOYMENT.md`.

---

## 2. Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Language | Python | 3.10+ |
| CAN Communication | python-can | 4.6.1 |
| Web Backend | FastAPI + Uvicorn | 0.156.4 / 0.54.0 |
| Web Frontend | Vue.js + TypeScript | 3.5.x / 5.9.x |
| State Management | Pinia (+ persistedstate) | 2.1.0 |
| Frontend Build | Vite | 7.3.x (Node 22.12+ or 24 LTS) |
| 3D Visualization | three | 0.184 |
| Target Hardware | NVIDIA Jetson (ARM64) | Ubuntu 18.04+, ROS Melodic |

### Key Configuration Files

- **`requirements.txt`** — Python runtime dependencies (FastAPI, uvicorn, websockets, pydantic, python-can, numpy, psutil). PyQt6 is optional/conda-only for a legacy GUI.
- **`requirements-dev.txt`** — 开发/测试依赖（pytest, pytest-asyncio）。安装：`pip install -r requirements.txt -r requirements-dev.txt`
- **`pytest.ini`** — `pythonpath = .`, `testpaths = tests`
- **`pyrightconfig.json`** — Pyright `basic` mode over the repo root; excludes `tests/`, `analysis/`, `tools/`, `web_frontend/`, `ros_bridge_py2/`, `ros_dummy/`, `damiao-rust/`
- **`.env.example`** — Template for all runtime environment variables (see §6)
- **`web_frontend/package.json`** — NPM deps and scripts
- **`web_frontend/vite.config.ts`** — Dev server on :5173 proxying `/api` and `/ws` to :8000; build output goes to `web_backend/app/static` with manual vendor/view chunk splitting
- **`web_frontend/tsconfig.json`**, **`eslint.config.js`** (flat config), **`.prettierrc.json`**, stylelint — frontend lint/format toolchain
- **`seq_*.json`** — Sample sequence timeline files at repo root
- **`start.sh`** — Production launcher: sources ROS + workspace + conda env, exports `SIMPLECAR_*` vars, runs `main.py`
- **`ros_query.sh`** — Shell helper that sources ROS env for graph queries
- **`ruff.toml`** — Ruff 配置：仅启用 E9/F 规则，排除 ros 侧与实验目录（见 §5）
- **`.editorconfig`** — LF / UTF-8 / 缩进统一（py 4 空格、前端 2 空格）
- **`.github/workflows/{ci,frontend,delivery}.yml` / `Jenkinsfile`** — 跨平台 CI 与仿真交付；Gitee 接入方式见 `docs/ENGINEERING.md`。配置存在不代表远端已执行。
- **`start.bat` / `tools/bootstrap.py` / `tools/check.py`** — 本地仿真准备启动和统一门禁；`.venv` 不提交。
- **`.github/dependabot.yml`** — pip + npm 依赖更新（weekly）
- **`LICENSE` / `CONTRIBUTING.md` / `CODE_OF_CONDUCT.md` / `SECURITY.md`** — 开源社区文件

> **Note:** There is no `pyproject.toml`, `setup.py`, or `setup.cfg`. Python path is handled by `pytest.ini` and by entry scripts inserting the repo root into `sys.path`.

### Experimental: `damiao-rust/`

An untracked work-in-progress Rust port of the `damiao/` gimbal driver (design doc: `docs/rust_damiao_design.md`). **It is not buildable**: `Cargo.toml`, `src/lib.rs`, `src/can.rs`, `src/motor.rs`, `src/protocol.rs` are empty files; only `src/main.rs` (~220 lines, a self-contained sim-mode sketch) has content. Do not treat it as part of the shipping system; the Python `damiao/` package is the production driver. Related runtime logs land in `log_file/rust_*/`.

---

## 3. Project Structure

```
SimpleCar/
├── main.py                      # Entry point: uvicorn web_backend.app.main:app on 0.0.0.0:8000
├── base.py                      # HardwareSingleton (double-checked locking) + BaseDummyLog + RepeatedLogLimiter
├── can_utils.py                 # Shared SocketCAN bring-up / Bus creation / auto-sim fallback
├── ruff.toml                    # Ruff 配置：仅 E9/F 规则（见 §5）
├── .editorconfig                # LF / UTF-8 / 缩进统一（py 4 空格、前端 2 空格）
├── .github/                     # GitHub 项目化：workflows/ci.yml + frontend.yml、ISSUE_TEMPLATE/、
│   │                            #   PULL_REQUEST_TEMPLATE.md、dependabot.yml
│
├── chassis/                     # Vehicle movement control package
│   ├── __init__.py              # Exports chassis singleton + ChassisController + Gear
│   ├── controller.py            # ChassisController with odometry
│   ├── config.py                # CAN IDs, control params, defaults
│   └── enums.py                 # Gear IntEnum (P=0x01/R=0x02/N=0x03/D=0x04)
│
├── damiao/                      # Gimbal motor control package (production driver)
│   ├── __init__.py              # Exports motors singleton + MotorController
│   ├── controller.py            # MotorController with colorful logging
│   ├── config.py                # CAN IDs, ±30° limits, DmActData dataclass
│   └── enums.py                 # DM_Motor_Type, Control_Mode enums
│
├── lift/                        # Lift system control package
│   ├── __init__.py              # Exports lift singleton + LiftController + mm_to_pulse
│   ├── controller.py            # LiftController (CANopen SDO)
│   ├── config.py                # CAN IDs, SDO command frames, unit conversions
│   └── enums.py                 # ControlMode enum (RELATIVE/ABSOLUTE)
│
├── sensor/                      # ROS sensor management package (has own AGENTS.md)
│   ├── core.py                  # Active SensorManagerV2 implementation
│   ├── factory.py / interfaces.py  # Service singleton boundary
│   ├── models.py                # Dataclasses: ProcessInfo, SensorNodeInfo, ...
│   ├── ros_query.py             # XML-RPC-first ROS graph query, shell fallback
│   ├── providers/xmlrpc_query.py   # Python 3 ROS Master XML-RPC client
│   ├── runtime.py / bridge_runtime.py  # Subprocess runtime, record-bridge session
│   ├── state.py / updater.py    # State views, 1Hz auto-update thread
│   ├── system_monitor.py        # CPU/mem resource monitoring (psutil)
│   ├── file_browser.py          # Recording file browser
│   └── enums.py / utils.py
│
├── orchestrator/                # Sequence execution
│   ├── core.py                  # Open-loop orchestrator, velocity preset, ThreadPoolExecutor
│   └── sequence_validation.py   # 序列校验canonical实现（纯校验，无 web 依赖；
│                                #   web_backend/app/services/sequence_validation.py 为兼容 re-export）
│
├── log/                         # Colorful logging system
│   └── core.py                  # Logger with ANSI colors, file + stream output
│
├── web_backend/                 # FastAPI backend
│   ├── run.py                   # Dev entry (equivalent to root main.py)
│   └── app/
│       ├── main.py              # FastAPI app: lifespan, CORS allowlist, auth middleware, SPA static serving
│       ├── api/
│       │   ├── http.py          # HTTP API routes
│       │   ├── websocket.py     # /ws command channel + /ws/logs stream
│       │   ├── websocket_commands.py   # Command registry (gimbal/lift/chassis/sequence/sensor)
│       │   ├── websocket_payloads.py   # Payload validation
│       │   └── websocket_runtime.py    # Runtime WS utilities
│       ├── core/
│       │   ├── auth.py          # Bearer-token auth, real-strict fail-fast
│       │   ├── hardware.py      # HardwareManager singleton (lifecycle + executor wiring)
│       │   ├── motion.py        # MotionFacadeMixin: gimbal/lift/chassis/enable/recover wrappers
│       │   ├── execution.py     # AsyncExecutor: thread-pool exec with timeout + late logging
│       │   ├── runtime_log.py   # Backend logger handle (get/set_backend_logger)
│       │   ├── hardware_mode.py # simulation/auto/real-strict policy
│       │   ├── log_stream.py    # In-memory log broadcaster
│       │   └── cleanup.py       # Signal-based cleanup manager
│       ├── services/
│       │   ├── broadcast.py / _broadcast_base.py  # State broadcast
│       │   ├── logs.py / state.py                 # Log browsing, state aggregation
│       │   ├── sensor_broadcast.py / sensor_control.py
│       │   ├── sequence.py / sequence_validation.py
│       │   └── websocket.py     # Connection manager
│       └── static/              # Frontend build output (gitignored, generated)
│
├── web_frontend/                # Vue 3 + TS frontend
│   ├── index.html / package.json / vite.config.ts / tsconfig.json
│   ├── eslint.config.js / .prettierrc.json / DESIGN_SPEC.md
│   ├── scripts/frontend_quality_report.mjs   # `npm run quality` gate
│   └── src/
│       ├── App.vue / main.ts / env.d.ts
│       ├── router/index.ts      # 8 routes
│       ├── stores/              # Pinia: hardware, sensors (+ sensors/defaults.ts), logStream, toast
│       ├── views/               # 8 pages (has own AGENTS.md): Dashboard, Gimbal, Lift,
│       │                        #   Chassis, Sensor, SequenceManage, Logs, LogStream
│       ├── components/ui/       # AttitudeBall, Badge, Button, Card, Icon, PageHeader, ToastContainer
│       ├── components/layout/   # AppStatusBar, AppMobileDrawer (split out of App.vue)
│       ├── components/sensor/   # SensorControlBar, SensorBriefing, RosGraphPanel, RecordingPanel
│       ├── components/sequence/ # SequenceLibrary, TimelineEditor, PointInspector, types.ts
│       ├── composables/         # useCommandLifecycle, useCommandSender, useLocalStorage,
│       │                        #   useSensorStatusSync, useRecoverCommand, useRecordingTimer, useAppWebSocket
│       ├── utils/               # websocket.ts (WS client singleton), api.ts, auth.ts, helpers.ts,
│       │                        #   logFormat.ts (日志解析/着色), sequenceNormalize.ts, theme.ts
│       ├── types/index.ts       # Central TS interfaces (sequence types live in components/sequence/types.ts)
│       └── styles/              # SCSS: design-system, mixins-v2, global, animations
│
├── tests/                       # pytest suite (42 test modules + conftest.py + 2 manual/experiment scripts, see §7)
├── docs/                        # Large doc set; DOCUMENTATION_GUIDE.md separates current vs historical
├── analysis/                    # architecture_advantage_report.py only (rest of dir is gitignored)
├── tools/                       # query_sensor_graph.py, shutdown_sensor_node.py, start_vm_ros_record_chain.sh
├── ros_bridge_py2/              # Python 2 ROS sidecar: gimbal_lift_bridge package (launch + node script)
├── ros_dummy/                   # simplecar_dummy_sensors ROS package (dummy GPS/camera/ZED2/Livox/health)
├── damiao-rust/                 # Experimental Rust port — NOT buildable (see §2)
├── skills/simplecar-embedded-project-dev/  # Agent skill: embedded-project development guidance
├── log_file/                    # Runtime logs: web/, test/, rust_*/ (gitignored, created at runtime)
└── build/                       # Stray CMake build dir (gitignored, safe to ignore)
```

Root-level agent/doc files: `README.md` (Chinese, project entry), `AGENTS.md` (this file), `CLAUDE.md`, `QWEN.md`, `SIMPLECAR_DEVELOPMENT_SKILL.md`, `ROS_BRIDGE_DEPLOYMENT.md`, `plan.md` (type-annotation/comment cleanup plan — documents the repo's comment conventions, see §8).

GitHub 社区/工程化文件：`LICENSE`（MIT）、`CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`SECURITY.md`、`ruff.toml`（E9/F 规则）、`.editorconfig`（LF/UTF-8）、`.github/`（workflows 双流水线 + issue/PR 模板 + dependabot.yml，见 §5）。

---

## 4. Hardware Architecture

### CAN Bus (verified against `*/config.py`)

| Interface | Subsystem | Baud Rate | Purpose |
|-----------|-----------|-----------|---------|
| `can1` | Lift | 250,000 | CANopen SDO actuator control |
| `can2` | Chassis | 500,000 | Vehicle movement commands + feedback |
| `can3` | Gimbal | 250,000 | Yaw/Pitch/Roll servo control |

### Gimbal Motors (DM10010L servos)

| Axis | CAN ID | Master ID | Range |
|------|--------|-----------|-------|
| Yaw 偏航 | 0x001 | 0x701 | ±30° |
| Pitch 俯仰 | 0x002 | 0x702 | ±30° |
| Roll 翻滚 | 0x003 | 0x703 | ±30° |

Command ID = motor ID + `CMD_OFFSET` (0x100). Command bytes: enable `0xFC`, disable `0xFD`, query `0xCC`; broadcast query ID `0x7FF`.

### Lift

- TX SDO `0x601`, RX SDO `0x581` (ignore `0x701`)
- Units: 10,000 pulses = 1 mm; position range **−500 mm … +1000 mm** (negative supported)
- Speed range 1–1200 (arbitrary units), default 1000; relative (mode 0) / absolute (mode 1)

### Chassis

- TX command `0x98C4D2D0`; RX battery `0x18C4E1EF`/`0x18C4E2EF`, wheels FL/RL/RR/FR `0x18C4D6EF`–`0x18C4D9EF`
- Steering limit ±32°, speed precision 0.001 m/s, default speed 0.5 m/s, command send interval 0.01 s
- Gears: P / R / N / D

---

## 5. Build and Run

### Setup

```bash
python3.10 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cd web_frontend && npm ci       # Node 22.12+ or 24 LTS

# CAN interfaces (Linux only, needs root)
sudo ip link set can1 type can bitrate 250000 && sudo ip link set can1 up
sudo ip link set can2 type can bitrate 500000 && sudo ip link set can2 up
sudo ip link set can3 type can bitrate 250000 && sudo ip link set can3 up
```

### Run (development)

```bash
# Terminal 1 — backend (either works)
python main.py                  # from repo root
# or: cd web_backend && python run.py

# Terminal 2 — frontend dev server (hot reload, proxy to :8000)
cd web_frontend && npm run dev

# Browser: http://localhost:5173 for Vite; :8000 serves the built SPA
```

### Run (production-style)

```bash
cd web_frontend && npm run build   # outputs to web_backend/app/static
cd ../web_backend && python run.py
# or on the Jetson/VM: ./start.sh  (sources ROS + conda, exports SIMPLECAR_* vars)
```

### Frontend quality gates

```bash
cd web_frontend
npm run type-check   # vue-tsc --noEmit
npm run lint         # eslint
npm run stylelint    # scss/vue styles
npm run format       # prettier --write
npm run quality      # scripts/frontend_quality_report.mjs --verify
```

### Python type checking

```bash
pyright              # uses pyrightconfig.json (basic mode, repo root)
```

### CI / engineering gates

- 统一入口：`python tools/bootstrap.py --setup-only --dev`，再用 `.venv/bin/python tools/check.py all`；Windows 使用 `start.bat` 与 `.venv\Scripts\python.exe`。
- `ci.yml`：Python 3.10 / 3.13 × Ubuntu / Windows，Ruff → Pyright → pytest + 95% coverage，保存 XML。
- `frontend.yml`：Ubuntu Node 22、Windows Node 24，安装 lock、类型/规范/格式/构建与依赖审计。
- `delivery.yml`：实际 bootstrap、完整门禁与服务冒烟；Linux 审计后打包含源码、前端、提交号和 SHA256 的 zip。
- `Jenkinsfile`：Gitee SCM 轮询 + Linux 同一门禁/审计/打包，需维护者一次性配置 Jenkins 节点；Gitee push 不运行 GitHub Actions。
- Ruff 仍为 E9/F；Pyright basic 已启用门禁。使用当前虚拟环境解释器，排除 `.venv`、`.tmp`、生成物等。
- 每周 Dependabot 覆盖 pip / npm / Actions（仅 GitHub 生效）。`tools/audit_frontend.py` 强制运行依赖通过；开发工具无补丁公告只按精确 URL 与到期日期放行，详见 `docs/ENGINEERING.md`。
- `.env.example` 为参考，应用不自动加载 `.env`。本地 bootstrap 强制 simulation，仅监听 127.0.0.1。

---

## 6. Runtime Modes and Environment Variables

Defined in `.env.example`, enforced by `web_backend/app/core/hardware_mode.py` + `auth.py`, documented in `docs/RUNTIME_CONFIGURATION.md`.

| Variable | Purpose | Default |
|----------|---------|---------|
| `SIMPLECAR_HARDWARE_MODE` | `simulation` / `auto` / `real-strict` | Windows+macOS: `simulation`; Linux: `auto` |
| `SIMPLECAR_AUTH_TOKEN` | Bearer token for HTTP + WebSocket auth | unset = auth disabled; **mandatory in `real-strict`** |
| `SIMPLECAR_ALLOWED_ORIGINS` | Comma-separated CORS allowlist | localhost dev origins (5173/8000) |
| `SIMPLECAR_SENSOR_PROFILE` | `real` / `dummy` sensor config | `real` |
| `SIMPLECAR_SENSOR_WORKSPACE` | Sensor ROS workspace `src` dir | `/home/nvidia/Documents/camera/src` |
| `SIMPLECAR_SENSOR_BAG_PATH` | rosbag/KITTI data dir | `/home/nvidia/Documents/camera/kitti_data` |
| `SIMPLECAR_SENSOR_ROS_PATH` | ROS setup script | `/opt/ros/melodic/setup.bash` |
| `SIMPLECAR_RECORD_BRIDGE_ENABLED` | Enable gimbal/lift ROS bridge | `0` |
| `SIMPLECAR_PY2_EXECUTABLE` | Python 2 executable for the bridge sidecar | `python2.7` |
| `SIMPLECAR_RECORD_BRIDGE_HZ` / `_GIMBAL_TOPIC` / `_LIFT_TOPIC` / `_BRIDGE_SOCKET` | Bridge tuning | 50 Hz, `/simplecar/gimbal_attitude`, `/simplecar/lift_height`, `/tmp/simplecar_gimbal_lift_bridge.sock` |

Mode semantics:

- `simulation` — always simulate; for Windows/macOS dev and demos without hardware
- `auto` — simulate on Windows/macOS; on Linux prefer real hardware with fallback allowed
- `real-strict` — no simulation fallback; startup **fails fast** if `SIMPLECAR_AUTH_TOKEN` is missing

Simulation mode in hardware modules is decided in `base.HardwareSingleton._get_instance()` (`platform.system() in {"Windows", "Darwin"}`), overridable via `configure_runtime()` before first use.

---

## 7. Testing

### Commands

```bash
python -m pytest tests -q        # full suite (pytest.ini: pythonpath=., testpaths=tests)
pytest tests/test_damiao.py      # single module

# Coverage baseline (authoritative command, see docs/COVERAGE_BASELINE.md §1)
# 测量前先 rm -f .coverage，避免并行会话遗留合并数据虚高
python -m pytest tests -q \
    --cov=chassis --cov=damiao --cov=lift --cov=sensor \
    --cov=web_backend --cov=orchestrator --cov=log \
    --cov=base --cov=can_utils \
    --cov-report=term-missing

# Integration scripts (direct execution, simulation mode on dev machines)
python tests/test_chassis_simple.py
python tests/test_damiao_lift.py
python tests/test_complex_motion.py
python tests/test_openloop_orchestrator.py
```

测试基建：共享 fixture 集中在 `tests/conftest.py`（如 `mock_can_bus`）；`pytest.ini` 配置 `pythonpath = .`、`testpaths = tests`、`asyncio_mode = auto`。

### Latest local verification (2026-10-21, macOS)

在隔离 `.venv` 中运行 `tools/check.py python`：**998 passed**，131.71s；Ruff 全绿，Pyright 0 errors；前端类型/规范/样式/格式/构建/quality、真实服务冒烟通过。

覆盖率 **99.54%**（6239 stmts / 29 miss），详见 `docs/COVERAGE_BASELINE.md` 与 `docs/VERIFICATION_2026-10-21.md`。这是软件仿真证据，Windows/Linux runner 和真实 Jetson 尚需对应执行记录。

此前 Windows-only 信号/路径测试假设已修复。根目录 `seq_test_save.json` / `seq_test_roundtrip.json` 是测试临时文件，当前未被跟踪，无需 `git rm --cached`。历史测试数字保留于日期化迭代说明。

### Test inventory (all in `tests/`)

- **Hardware units:** `test_chassis.py`, `test_damiao.py`, `test_lift.py`, `test_lift_stop_robustness.py`
- **Integration:** `test_chassis_simple.py`, `test_complex_motion.py`, `test_damiao_lift.py`, `test_openloop_orchestrator.py`, `test_orchestrator_stop.py`
- **Orchestrator/sequence:** `test_sequence_validation.py`, `test_sequence_service_lifecycle.py`, `test_sequence_service_extended.py`, `test_sequence_service_extra.py`
- **Safety/stop semantics:** `test_p0_safety_hardening.py`, `test_safe_stop_semantics.py`, `test_shutdown_scenarios.py`
- **Sensor module:** `test_sensor_start.py`, `test_sensor_state.py`, `test_sensor_cleanup.py`, `test_sensor_close.py`, `test_sensor_cmd.py`, `test_sensor_control_service.py`, `test_sensor_factory.py`, `test_sensor_graph_update.py`, `test_sensor_merge_cleanup.py`, `test_sensor_runtime_warnings.py`, `test_sensor_replay.py`, `test_bridge_runtime.py`, `test_ros_query.py`
- **Web backend:** `test_api_integration.py`, `test_websocket_command_registry.py`, `test_connection_manager.py`, `test_broadcast_base.py`, `test_state_service.py`
- **Logging:** `test_log_service.py`, `test_log_stream_service.py`, `test_log_throttling.py`, `test_log_core.py`
- **Resilience/misc:** `test_runtime_loop_resilience.py`, `test_runtime_stress.py`, `test_dry_refactor_safety.py`, `test_frontend_resilience_static.py`
- **Manual/experimental (not unit tests):** `manual_verify_sensor_runtime.py`, `experiment_stability.py` (+ `experiment_results.json`)

### Test conventions

1. Use `try/finally` or context managers for hardware cleanup; handle `KeyboardInterrupt`
2. Tests run in simulation mode on dev machines — never require real CAN/ROS
3. Log activities and verify final state
4. `test_api_integration.py` 创建并清理根目录 `seq_test_save.json` / `seq_test_roundtrip.json`；它们当前未被跟踪，不要提交测试产物。

---

## 8. Code Style Guidelines

### Python

- **Type hints everywhere**: full annotations on params/returns/attributes; `from __future__ import annotations` at the top of each module (allows `list[str]` etc. on 3.10)
- **Docstrings in English**, concise; **business-logic inline comments in Chinese** when needed (convention from `plan.md` and existing code)
- Inline comments explain *why*, not *what*; no historical notes like "基于 xxx 重构" or "修复：..." — delete them when touched
- LF line endings (some legacy files still have CR/CRLF — normalize when editing)
- Naming: classes `PascalCase`, functions/methods `snake_case`, constants `UPPER_SNAKE_CASE`, private methods `_leading_underscore`
- Config per module lives in `module/config.py` as plain classes (`CanId`, `ControlParams`, `Defaults`); enums in `module/enums.py`
- Keep safety-warning comments (e.g., lift platform may slide when disabled)

### Hardware module pattern (chassis/damiao/lift)

```python
# module/__init__.py — thread-safe singleton over base.HardwareSingleton
class _ModuleSingleton(HardwareSingleton):
    @classmethod
    def _create_controller(cls, simulation: bool): ...
    @classmethod
    def some_method(cls, ...):
        return cls._get_instance().some_method(...)

module = _ModuleSingleton   # exported singleton used by callers
```

`HardwareSingleton` provides double-checked-locking instantiation, auto-simulation on Windows/Darwin, `configure_runtime()` (must run before first `_get_instance()`), `set_logger()`, and thread-safe `close()`. CAN bring-up goes through `can_utils.bring_up_can_interface()` with auto-simulation fallback.

### Frontend

- All Vue components use `<script setup lang="ts">`
- Pinia stores in Composition API style (`defineStore` with refs/computed)
- WebSocket only through `utils/websocket.ts` singleton; types centralized in `types/index.ts`
- Path alias `@/` → `src/`; SCSS in `styles/`
- Never let the frontend own hardware/auth/safety policy — those live in the backend

---

## 9. API Surface (summary)

Full details: `docs/API_REFERENCE.md`. Verified against `web_backend/app/api/http.py` and `websocket_commands.py`.

### HTTP (all under auth middleware when token set)

- `GET /api/auth/status`, `GET /api/state`, `POST /api/emergency_stop`, `GET /api/network`
- Logs: `GET /api/logs`, `GET /api/logs/{path:path}` (tail pagination), `GET /api/log-stream`
- Sequences: `GET /api/sequences`, `GET /api/sequence?file=...`, `POST /api/sequences/save`
- Sensors: `GET /api/sensors/status`, `POST /api/sensors/{start,stop,record,stop_record,replay,stop_replay,kill_all}`
- Recordings: `GET /api/recordings/folders`, `GET /api/recordings/folder/{folder_name}`

### WebSocket

- `/ws` — command channel; `/ws/logs` — incremental log stream (history via `GET /api/log-stream`)
- Commands: `gimbal.{set_pos,set_multi,home,stop,enable,disable,recover}`, `lift.{move_to,home,stop,enable,disable,recover}`, `chassis.{move,stop,heartbeat,reset_odometry}`（`chassis.heartbeat` 为 dead-man 续期静默命令：手动运动 0.8s 租约 + 控制器看门狗自动停车 + 持有连接断连立即停车，序列 10ms 连发路径不受约束）, `emergency_stop`, `sequence.{run,status,stop}`, `enable_all`, `disable_all`, `get_enabled_status`, `get_state`, `sensor.{start,stop,record,stop_record,replay,stop_replay,kill_all,status,subscribe}`, `auth`
- Broadcasts: `hardware.status.update`, `sensor.status.update`, `sequence.update`, plus `*.result` replies per command

### Sequence file format

```json
{
  "name": "序列名称",
  "description": "序列描述",
  "timeline": [
    { "time": 0,
      "car":    { "speed": 0.1, "direction": "forward", "steering": 0 },
      "gimbal": { "yaw": 0, "pitch": 10, "roll": 0 },
      "lift":   { "height": 100 } }
  ]
}
```

Legacy files may nest differently (e.g., `height` inside `gimbal`); `sequence_validation.py` normalizes them.

---

## 10. Deployment

Target: NVIDIA Jetson / Ubuntu 18.04+ with ROS Melodic. Steps:

1. `pip install -r requirements.txt` (venv or conda env `car`)
2. Bring up `can1`/`can2`/`can3` (see §5)
3. `cd web_frontend && npm ci && npm run build`
4. `python main.py` or `./start.sh` (sources ROS + workspace + conda, exports `SIMPLECAR_*`)

**systemd** example lives in `docs/RUNTIME_CONFIGURATION.md` (Environment injection of `SIMPLECAR_HARDWARE_MODE=real-strict`, token, origins; `ExecStart=<venv>/python run.py` from `web_backend/` with `PYTHONPATH` at repo root).

**ROS bridge / KITTI recording** (Linux only): `sensor.start()` launches the Py3→Unix-socket→Py2→ROS-topic bridge publishing `/simplecar/gimbal_attitude` + `/simplecar/lift_height`; `sensor.record()` starts `kitti_recorder` (writes `rosbag/`, `simplecar_pose/`); the bridge is skipped automatically off-Linux, when disabled, or when the ROS workspace is missing. Details: `ROS_BRIDGE_DEPLOYMENT.md`, `docs/ROS_BRIDGE_MIN_DEPLOYMENT.md`, `tools/start_vm_ros_record_chain.sh`.

---

## 11. Security Considerations

- **Auth**: optional Bearer token (`SIMPLECAR_AUTH_TOKEN`) covering `/api/*`, `/ws`, `/ws/logs`; **mandatory and fail-fast in `real-strict`**. Never commit tokens.
- **CORS**: allowlist via `SIMPLECAR_ALLOWED_ORIGINS`; defaults to localhost dev origins, not `*`.
- **Bind address**: `0.0.0.0` is intentional — restrict with firewall/reverse proxy in production.
- **Path traversal**: log-file and sequence-file endpoints validate paths against allowed roots; static assets are confined to `app/static/assets`.
- **CAN access**: requires root or `can` group membership (`sudo usermod -aG can $USER`).
- **Subprocess surface**: sensor/ROS management spawns shell processes — review command inputs and environment ownership when changing `sensor/runtime.py` or `bridge_runtime.py`.
- **Logs**: may contain operational data; restrict `log_file/` permissions (`chmod 750`).

---

## 12. Documentation Map and Repo Notes

- **`docs/DOCUMENTATION_GUIDE.md`** is the authority on which docs are current vs historical snapshots. Current-state docs: `README.md`, `ROS_BRIDGE_DEPLOYMENT.md`, `docs/RUNTIME_CONFIGURATION.md`, `docs/API_REFERENCE.md`, `docs/DEPLOYMENT_VERIFICATION.md`, `docs/MIGRATION_CHECKLIST.md`, `docs/PROJECT_OPTIMIZATION_TODOLIST.md`, `docs/DEFENSE_PREP_GUIDE.md`. Treat quality/assessment/migration reports (`CODE_QUALITY_REPORT.md`, `ENGINEERING_ASSESSMENT_REPORT.md`, `FRONTEND_ANALYSIS_*`, etc.) as history, not current truth.
- **2026-07-18 全方位优化轮**：四路审查（后端/前端/硬件/sensor+测试）发现的问题已修复并验证——CAN 发送结果全链路传播（急停不再谎报成功）、damiao 仿真双倍积分与速度单位、sensor 长操作独立锁、序列 stop 竞态、WS 速度上限 2.0 m/s、畸形 payload 断连、uvicorn token 日志脱敏、前端传感器 pending 死锁、急停 toast 反馈、断点统一 768px、日志暂停缓存、replay 管道死锁等。明细与暂缓项见 `docs/PROJECT_OPTIMIZATION_TODOLIST.md`。
- **2026-07-21 设计与工程化轮（R2）**：① SensorView.vue（2686 行单体 + 纯 CSS 硬编码）拆分为组合根（477 行）+ `components/sensor/` 四组件，样式全量接入设计系统 token；② SequenceManageView.vue（1235 行）拆分为组合根（410 行）+ `components/sequence/` 三组件 + `types.ts`；③ 字体刻度收敛到 13/15/17/22/29/38/50 token；④ 新增 `useCommandSender` composable 统一四页 sendCommand 重复实现；⑤ 序列校验下沉 `orchestrator/sequence_validation.py`（canonical），消除 orchestrator→web_backend 分层倒置，原路径保留兼容 re-export。
- **2026-07-22 Kimi 风重设计 + 工程化轮（R3）**：设计规范见 `docs/superpowers/specs/2026-07-22-kimi-redesign-and-refactor-design.md` 与重写后的 `web_frontend/DESIGN_SPEC.md`。① 视觉：token 层切换为近单色双主题（浅 `#fafafa`/深 `#0a0a0a` + 单一强调蓝 `#3d63f5`），删除网格纹理与暖棕阴影、移除 hover 抬升、圆角统一 8/12/16、~40 处硬编码颜色/圆角/字号接入 token（含 AttitudeBall three.js 调色板与 ANSI 日志色）；② 前端结构：`useRecoverCommand`（Gimbal/Lift recover 去重）、`utils/logFormat.ts`（日志解析/着色单一份）、`utils/sequenceNormalize.ts`、`stores/sensors/defaults.ts` + `useRecordingTimer`、App.vue 811→355 行（拆出 `useAppWebSocket` + `components/layout/` 两组件）、死代码清理（~25 个死 SCSS mixin、死工具类、8 个死 TS interface）；③ 后端结构：`core/hardware.py` 802→525 行，新增 `core/execution.py`（AsyncExecutor）/`core/motion.py`（MotionFacadeMixin）/`core/runtime_log.py`（消除 api→main 循环引用），合并 enable/recover 同构方法，修复 `velocity=0` 被丢弃的边界 bug。验证：423 pytest 全绿、pyright web_backend 27 errors 全为存量、前端四道门 + `npm run quality` 通过。
- **2026-08-05 工程化收尾轮（R4）**：① GitHub 项目化——新增 `.github/workflows/ci.yml`（Python 3.10 + 3.13、ruff、覆盖率门禁 `--cov-fail-under=95`）与 `frontend.yml`（Node 20 前端五门禁）、`ruff.toml`、`LICENSE`（MIT）、`CONTRIBUTING.md`、`CODE_OF_CONDUCT.md`、`SECURITY.md`、issue/PR 模板、`dependabot.yml`、`.editorconfig`；② 覆盖率攻坚——权威命令实测 **928 passed / 99%**（6079 stmts / 20 miss；chassis/damiao/lift/orchestrator/log/web 后端全 100%，sensor 99%，仅 dev 入口 `web_backend/run.py` 与 5 处不可达/降级防御分支未覆盖，见 `docs/COVERAGE_BASELINE.md`）；③ 文档同步——AGENTS.md/README 与实测对齐（测试数、覆盖率、CI 门禁状态、seq_test 文件清理说明、结构树补 `.github/` 与根文件）；④ 收尾——`tests/` 18 个 ruff 存量错误清零（全仓 ruff 全绿）、pyright 64 个存量清零并启用 CI 门禁、修正 1 个假绿测试（`test_handler_callback_loop_failure_swallowed` 原实现未真正命中防御分支）、`log/core.py` 与 `log_stream.py` 补测回 100%、CI 覆盖门禁上调至 95。
- **2026-08-05 设计轮（R5，serif-editorial-console）**：前端美术方向按 `serif-editorial-console` skill 重定——① 配色：Kimi 蓝 → **ink 风格**（浅色近白 `#fafafa`/`#1a1a1a`，深色 ink 蓝黑 `#0f1419`/`#e8e8e8`，强调色改为炭灰蓝 `#36454f`/`#8899a6`），panel 由纯白改为近白 `#fdfdfd`（规避纯白面板禁令）；② 字体：新增 **Instrument Serif + Noto Serif SC** 衬线展示层（`--serif` token），应用于页面 h1、品牌 SimpleCar、Dashboard 摘要大数字（≥22px、lining-nums）；控件/导航/按钮/表格保持 sans，遥测值保持 mono；③ 氛围：全局 body 增加 26px 纸张网格（0.018 透明度）+ 右上 accent 径向渐变，`--surface-card/soft` 改为半透明 rgba；④ 交互：按钮 hover 增加 `translateY(-1px)` 上浮（三态系统补全），status-dot 脉冲保持有界（enforcer MOTI-001 禁 infinite）；⑤ 文档：`web_frontend/DESIGN_SPEC.md` 重写为 v9.0 方向。验证：前端五门禁全绿 + serif enforcer PASSED。
- **2026-08-05 设计微调（R5-fix）**：① 浅色背景过白刺眼——`--bg` 由 `#fafafa` 降为柔和冷灰 `#f4f6f8`，panel-soft/line 同步微调，FOUC 与 three.js 调色板跟随；② 姿态球暗色可见性——球体提亮、线框亮灰蓝、轴向色按主题取亮色变体（后续被 R5-fix2 的万向节模型取代）。
- **2026-08-05 姿态可视化重构（R5-fix2，用户要求）**：`AttitudeBall.vue` 的**球体模型替换为三轴万向节模型**——① 结构：yaw（蓝，XZ 水平环）→ pitch（绿，绕视线轴）→ roll（琥珀，绕水平轴）三环嵌套 + 中心载荷箱体（MeshPhysicalMaterial 环境反射/清漆，带蓝色前向箭头与顶部标记盘），嵌套旋转与旧球体 `rotation.set(roll,yaw,-pitch,'YZX')` 数值语义完全一致；② 对比度根治：球体在浅色背景必然淹没，改为**非对称箱体 + 细线环**——箱体亮/暗主题取反色（亮色深灰蓝 `#3d4a58`、暗色浅灰 `#c8d0d8`），环用信号色实色，任意背景均清晰；③ 环上高对比标记点（对称环自转不可辨）；④ 固定底座环 + 指北刻度（世界参照）；⑤ 保留：PMREM 环境反射、双灯（半球+方向）、Timer 平滑插值（~0.3s 指数缓动，替代弃用的 Clock）、OrbitControls 观察视角 + 重置按钮、双主题适配。验证：明暗双主题箱体分离度 +225/-82、三环彩色像素双主题一致、拖拽/重置/姿态旋转/插值中段均实测通过、控制台 0 警告、前端五门禁全绿。
- **2026-09-05 工业化交付轮（R6，第 1/3 项：底盘心跳安全停机）**：手动底盘运动（原为单帧锁存，操作端失联后车辆持续运动）建立双层 dead-man 防线——① 控制器层（`chassis/controller.py`）：`send_control(..., manual=True)` 武装 0.8s 运动租约（`chassis/config.py` `Watchdog`，monotonic 时钟），守护线程 0.2s 轮询，超时自动发 N 档停车帧；停车帧送达失败保持重试态（节流日志），任何送达的零速帧（含编排器收尾 stop）解除租约，看门狗 tick 异常自捕获不退线程；编排器 10ms 连发路径 `manual=False` 完全不受约束（opt-in 设计，零回归）；② Web 层：`chassis.heartbeat` WS 命令（静默命令 `QUIET_COMMANDS`，不进命令日志）续期，`ConnectionManager` 跟踪手动运动持有连接，其断连立即下发 `chassis.stop`（急停/序列启动清除持有关系）；③ 前端：`ChassisView` 按住方向键期间 250ms 心跳，松手/切页/卸载即停。新增 27 个测试（看门狗语义 + WS 命令/持有者 + 断连停车，含重试/接管/异常遏制等边界）。
- **Known follow-ups** (still open): chassis 车轮速度倒车编码需对照协议手册确认（`chassis/controller.py` `_parse_wheel` 已标 TODO）；vendor-three 体积与 Sass legacy API 告警未处理；LiftView/GimbalView/LogsView 模板/样式仍为大单页（脚本逻辑已在 R3 收敛，继续拆分收益边际）；LogStreamView 重连退避与 `utils/websocket.ts` 的逻辑去重（R3 暂缓，动 /ws/logs 稳定性）；后端 P2 项（ConnectionManager 注入 hardware getter、HardwareManager 迁 services/ 留 compat re-export）；R6 剩余两项——CAN 故障自动安全停机 + 恢复、录制磁盘保护 + 时间同步。
- **`analysis/`** contains only `architecture_advantage_report.py`; the directory is otherwise gitignored for local analysis outputs.
- **`build/`** at repo root is a stray CMake directory (gitignored) — not part of the build process.
- Commit history is conventional-style English (`feat:`, `Fix`, `Harden ...`); recent work: full type annotations, ROS bridge hardening, frontend quality gates, Node 16 toolchain compatibility.

## 13. Sub-AGENTS.md Files

- **`sensor/AGENTS.md`** — sensor manager conventions: simulation detection, per-command locks, 1 Hz auto-update thread, XML-RPC ROS query pattern, anti-patterns
- **`web_frontend/src/views/AGENTS.md`** — view component conventions, Pinia usage, UI patterns (top action bar, cards, ANSI log rendering, ROS graph tree)

When editing inside those directories, their local rules take precedence over this file.

- **2026-10-21 控制契约与交接交付轮**：审查原有未提交改动，补齐发送失败、手动租约归属/过期、看门狗/接管互斥、急停停止序列、序列 monotonic/异常与 stop 竞态回归；显式 simulation 不探测 ROS。新增 `docs/LEARNING_HANDOFF.md`、Windows 快速启动、统一门禁、跨平台流水线、Gitee Jenkinsfile、服务冒烟与版本化交付。Python 3.13 实测 998 项 / 99.54%，平台限制与依赖例外以 `docs/VERIFICATION_2026-10-21.md` 和 `docs/ENGINEERING.md` 为准。
