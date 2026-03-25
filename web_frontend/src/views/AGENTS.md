# Views Directory

Vue.js page components for the SimpleCar web control interface.

## Overview

Eight view components handling vehicle control, sensor management, log viewing, and sequence editing through a real-time WebSocket connection.

## Where to Look

| File | Purpose | Key Feature |
|------|---------|-------------|
| `SensorView.vue` | ROS sensor management | Tree-view ROS graph (Nodes/Topics/Processes tabs) |
| `LogsView.vue` | Log file browser | ANSI color rendering, reverse chronological order |
| `LogStreamView.vue` | Real-time log streaming | WebSocket `/ws/logs` with live ANSI colors |
| `SequenceManageView.vue` | JSON sequence editor | Timeline editor for automated sequences |
| `DashboardView.vue` | System overview | Status cards for all subsystems |
| `GimbalView.vue` | Gimbal control | Yaw/Pitch/Roll sliders |
| `LiftView.vue` | Lift control | Height adjustment with position display |
| `ChassisView.vue` | Vehicle control | Movement buttons, battery/wheel status |

## Conventions

**Component Structure:**
- `<script setup lang="ts">` for all components
- Pinia stores imported from `../stores/` (hardware, sensors, logs, settings)
- WebSocket via `../utils/websocket.ts`
- Types from `../types/index.ts`

**State Management:**
- Hardware state: `useHardwareStore()` (gimbal/lift/chassis)
- Sensor state: `useSensorsStore()` (ROS nodes, topics, processes)
- Logs state: `useLogsStore()` (log files, content)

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
- Visual timeline with draggable points
- Preview and execute controls

---

*All views subscribe to `hardware.status` and `sensor.status` WebSocket broadcasts for real-time updates.*
