# SimpleCar Runtime Map

Use this reference when the task is specifically about `F:\\SimpleCar`.

## 1. Startup Entry Points

- Root launcher: `main.py`
- Backend launcher: `web_backend/run.py`
- FastAPI assembly: `web_backend/app/main.py`

## 2. Current Architecture

High-level layers:

1. frontend: `web_frontend/`
2. API entry: `web_backend/app/api/`
3. service and runtime orchestration: `web_backend/app/services/`, `web_backend/app/core/`
4. device modules: `chassis/`, `damiao/`, `lift/`, `sensor/`, `orchestrator/`
5. physical interfaces: CAN, ROS, Linux subprocesses

## 3. Key Backend Boundaries

- Auth and runtime requirement: `web_backend/app/core/auth.py`
- Hardware manager: `web_backend/app/core/hardware.py`
- HTTP endpoints: `web_backend/app/api/http.py`
- WebSocket entry: `web_backend/app/api/websocket.py`
- WebSocket command registry: `web_backend/app/api/websocket_commands.py`
- Connection manager: `web_backend/app/services/websocket.py`
- State aggregation: `web_backend/app/services/state.py`
- State broadcast loop: `web_backend/app/services/broadcast.py`
- Sequence service: `web_backend/app/services/sequence.py`
- Shared sequence validation: `web_backend/app/services/sequence_validation.py`

## 4. Key Device Boundaries

- Chassis: `chassis/controller.py`
- Gimbal: `damiao/controller.py`
- Lift: `lift/controller.py`
- Sensor runtime: `sensor/core.py`
- Sequence orchestrator: `orchestrator/core.py`

## 5. Frontend Boundaries

- App shell: `web_frontend/src/App.vue`
- Router: `web_frontend/src/router/index.ts`
- WebSocket client: `web_frontend/src/utils/websocket.ts`
- Hardware store: `web_frontend/src/stores/hardware.ts`
- Sensor store: `web_frontend/src/stores/sensors.ts`
- Main views: `web_frontend/src/views/`

## 6. Runtime Modes

The project currently uses:

- `simulation`
- `auto`
- `real-strict`

`real-strict` requires auth token configuration and should fail fast if that boundary is not met.

## 7. Current Validation Baseline

As of the current reviewed state:

- `python -m pytest tests -q`
- `npm.cmd run type-check`
- `npm.cmd run build`

In this repo, do not rely on old reports for the latest numbers; check current docs or rerun the commands.

## 8. Thesis and Evidence Companion Artifacts

When work crosses into `F:\\graduate`, the most useful companion files are:

- thesis entrypoint: `F:\\graduate\\main.tex`
- design chapter: `F:\\graduate\\data\\chapter3.tex`
- implementation chapter: `F:\\graduate\\data\\chapter4.tex`
- quality and validation chapter: `F:\\graduate\\data\\chapter5.tex`
- source mapping: `F:\\graduate\\thesis_code_mapping.md`
- living review notes: `F:\\graduate\\文字稿建议\\GPT5.5的建议.md`
- figure review notes: `F:\\graduate\\插图建议\\figure_review_source_verification.md`
- source-derived figure generator: `F:\\graduate\\tools\\generate_source_diagrams.py`

These are companion evidence artifacts, not replacements for checking the current source in `F:\\SimpleCar`.

## 9. Repo-Specific Sharp Edges

- Preserve monkeypatch-friendly access patterns used by WebSocket tests around `ws_api.manager` and `ws_api.hardware`.
- Treat `sequence_validation.py` as the shared truth for sequence payload rules.
- Treat `orchestrator/core.py` as the lower-layer place where path-boundary drift can still hide.
- Keep `web_backend/app/static/` policy in mind when frontend builds refresh static assets.
- Do not trust historical docs as current runtime truth unless they explicitly say they are current-state docs.
