# Sensor Refactor Stage 1 Summary

> Status note: this document captures the `2026-04-20` stage-1 sensor refactor boundary.  
> It is still useful for understanding what was intentionally removed or preserved, but it is not the canonical current-state overview for the whole project.

Date: 2026-04-20

## Outcome

Stage 1 is complete for the sensor subsystem refactor.

- Removed the abandoned `sensor_bridge_py2/` path and related bridge provider code.
- Kept the existing Python 3 execution path for `start/stop/record/replay/kill_all`.
- Switched ROS graph querying to Python 3 ROS Master XML-RPC first, with shell fallback preserved.
- Removed the duplicate legacy implementation file `sensor/sensor_manager_v2.py`.
- Preserved outward-facing `SensorService`, sensor status APIs, WebSocket payloads, and frontend `ros_nodes` / `ros_topics` data shape.

## Current Architecture

- Query plane:
  - `sensor/providers/xmlrpc_query.py`
  - `sensor/ros_query.py`
  - XML-RPC first, shell fallback
- Execution plane:
  - `sensor/core.py`
  - Python 3 `subprocess`-based runtime control
- Service boundary:
  - `sensor/interfaces.py`
  - `sensor/factory.py`
  - `sensor/__init__.py`

## Verification

- WSL validation proved Python 3 can query ROS Master directly with:
  - `getUri`
  - `getSystemState`
  - `getTopicTypes`
  - `lookupNode`
- Local regression coverage added in `tests/test_ros_query.py`
- Verified:
  - `pytest tests/test_ros_query.py`
  - `compileall` on `sensor`
  - `get_sensor_service().status().to_dict()` still includes `ros_nodes` and `ros_topics`

## Remaining Work

Stage 2 should focus on execution-plane governance rather than new architecture:

- Replace broad `pkill -9 -f` cleanup with more precise process-group control.
- Improve lifecycle and health checks for `roscore`, `roslaunch`, recording, and replay.
- Clarify runtime state transitions and failure handling.
- Synchronize broader project docs that still mention the removed bridge path or deleted duplicate module.
