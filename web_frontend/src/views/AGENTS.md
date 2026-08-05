# Views Directory

Vue.js page components for the SimpleCar web control interface.

## Overview

Eight view components handling vehicle control, sensor management, log viewing, and sequence editing through a real-time WebSocket connection.

## Where to Look

| File | Purpose | Key Feature |
|------|---------|-------------|
| `SensorView.vue` | ROS sensor management | Composition root; panels live in `../components/sensor/` (SensorControlBar, SensorBriefing, RosGraphPanel, RecordingPanel) |
| `LogsView.vue` | Log file browser | ANSI color rendering, reverse chronological order |
| `LogStreamView.vue` | Real-time log streaming | WebSocket `/ws/logs` with live ANSI colors |
| `SequenceManageView.vue` | JSON sequence editor | Composition root; editor pieces live in `../components/sequence/` (SequenceLibrary, TimelineEditor, PointInspector, types.ts) |
| `DashboardView.vue` | System overview | Status cards for all subsystems |
| `GimbalView.vue` | Gimbal control | Yaw/Pitch/Roll sliders |
| `LiftView.vue` | Lift control | Height adjustment with position display |
| `ChassisView.vue` | Vehicle control | Movement buttons, battery/wheel status |

**Composition rule:** views are composition roots (state + command wiring). Once a view grows past ~500 lines, extract panels into `../components/<domain>/` with props-down/emit-up (or direct store access, matching the existing sensor components).

## Conventions

**Component Structure:**
- `<script setup lang="ts">` for all components
- Pinia stores imported from `../stores/` (hardware, sensors, logStream)
- WebSocket via `../utils/websocket.ts`
- Fire-and-forget WS commands via `useCommandSender()` composable (shared by Gimbal/Lift/Chassis/Sequence views — do not re-implement per-view `sendCommand`); pending/result lifecycles via `useCommandLifecycle()`
- Types from `../types/index.ts`

**State Management:**
- Hardware state: `useHardwareStore()` (gimbal/lift/chassis)
- Sensor state: `useSensorsStore()` (ROS nodes, topics, processes)
- Log stream state: `useLogStreamStore()` (live stream buffer); LogsView reads log files via `apiFetch` + `localStorage` (no store)

**UI Patterns:**
- Top action bar for primary actions (no scroll required)
- Cards for grouped controls
- Real-time status indicators via WebSocket broadcasts
- Loading states for async operations

## Unique Styles

**ROS Graph Visualization (SensorView.vue):**
- Expandable tree nodes for ROS nodes and topics
- Three tabs: ROS Nodes | Topics | Processes
- Simulated data in Windows/simulation mode

**Log Display (LogsView.vue, LogStreamView.vue):**
- ANSI color code parsing for terminal-like output
- Module names in purple, numbers in cyan, status words colored
- Newest entries first (reverse order)
- Pause/resume for live stream

**Sequence Editor (SequenceManageView.vue):**
- JSON validation and formatting
- Visual timeline with point reorder via ↑↓ buttons
- Preview and execute controls

---

*All views subscribe to `hardware.status` and `sensor.status` WebSocket broadcasts for real-time updates.*
