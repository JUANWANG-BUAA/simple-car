# SimpleCar Frontend Layout Redesign Handoff

> **For next implementer:** This is a design handoff and implementation plan for the remaining frontend layout work. Read this before making more UI changes. The immediate goal is not to add new features; it is to make the existing control system look and behave like a coherent industrial control console suitable for a graduation project demo.

**Current status as of 2026-04-30:**

- `DashboardView.vue` has already been refactored once toward a compact system console.
- `SensorView.vue` has already received a density pass: compact status/action bars, folded help panel, and fixed `sensorStore.statusClass`.
- `Card.vue` has already been tightened: smaller radius, border, smaller padding.
- `design-system.scss` already points to the v4 industrial-control direction: warm cream background, sans-serif body, desaturated functional colors, minimal decorative animation.

This document describes what still needs to be redesigned and how.

---

## 1. Design Goal

SimpleCar should feel like an operational control panel for a real data collection vehicle, not like a marketing page or a generic admin dashboard.

The desired visual impression:

- Dense but readable.
- Calm, restrained, and technical.
- State-first: operators should immediately see whether each subsystem is ready, stopped, running, recording, replaying, or in error.
- Controls close to their feedback: when a user changes yaw, lift height, chassis speed, or starts a sequence, the relevant status should be adjacent.
- Desktop-first. Mobile must remain usable, but the primary demo target is a laptop or desktop browser.

The app should avoid:

- Oversized hero-like headings.
- Decorative animation.
- Large floating cards with excessive empty space.
- Repeated nested cards.
- Visual styles that differ strongly between pages.
- In-app text that reads like a tutorial occupying permanent workspace.

---

## 2. Global Layout Standard

Every main view should follow the same structural rhythm unless the page has a strong reason not to.

### 2.1 Page Shell

Each view should use this page-level pattern:

```text
Page Root
├── Page Header
│   ├── Eyebrow / module label
│   ├── Page title
│   ├── Short subtitle, one line max
│   └── Primary status/actions, right aligned on desktop
├── Top Action Bar
│   ├── Main commands
│   ├── Secondary commands
│   └── Dangerous command separated at far right
├── Main Work Area
│   ├── Primary feedback panel
│   └── Primary control/input panel
└── Secondary Area
    ├── Presets / logs / file list / detail inspector
    └── Optional collapsed help
```

Use this structure for:

- `GimbalView.vue`
- `LiftView.vue`
- `ChassisView.vue`
- `SensorView.vue`
- `SequenceManageView.vue`
- `LogsView.vue`
- `LogStreamView.vue`

`DashboardView.vue` is the exception: it is the system overview, so it should use a console summary layout rather than one control/feedback pair.

### 2.2 Header Rules

Headers should be compact.

Use:

- `eyebrow`: 11-12px mono or uppercase module label.
- `h1`: `var(--text-3xl)` on desktop, `var(--text-2xl)` on mobile.
- subtitle: `var(--text-sm)`, muted, one line where possible.

Avoid:

- 40px+ headings.
- Large vertical gaps after the header.
- Page-specific header styles that do not use design tokens.
- "Apple style" comments or design language in code.

### 2.3 Action Bar Rules

Action bars should be visible without scrolling on desktop.

Rules:

- Height target: 48-56px.
- Use grouped controls when commands are paired, for example start/stop or record/stop record.
- Dangerous controls must be visually separated and use `danger` or warning semantics.
- Button labels should be short: `启动`, `停止`, `录制`, `回放`, `归零`, `保存`, `运行`.
- Icons should come from `Icon.vue`.
- No hover lift, glow, or scale.

Recommended action bar structure:

```html
<div class="action-bar">
  <div class="btn-group">primary command pair</div>
  <div class="btn-group">secondary command pair</div>
  <div class="spacer"></div>
  <button class="danger">stop / kill / emergency-like action</button>
</div>
```

### 2.4 Panel Rules

Use panels, not decorative cards.

Panel styling should converge toward:

```scss
background: var(--bg-primary);
border: 1px solid var(--separator);
border-radius: var(--radius-md);
box-shadow: var(--shadow-card);
padding: var(--space-4);
```

Panel headers:

- 14-19px title depending on density.
- Bottom border for separation.
- Actions right aligned.

Avoid:

- `var(--radius-xl)` on primary panels.
- Heavy shadows.
- Nested panels unless the nested item is repeated data, such as a log row, sequence item, or process row.

---

## 3. Global Visual Cleanup Still Needed

### 3.1 Token Usage

Search and reduce hard-coded styles:

```bash
rg "Poppins|letter-spacing: -|radius-xl|#[0-9a-fA-F]{3,6}|rgba\\(" web_frontend/src -n
```

Not every result is wrong, but each should be justified.

Preferred:

- `font-family: var(--font-heading)` for titles.
- `font-family: var(--font-family)` for body.
- `font-family: var(--font-mono)` for numeric telemetry, PID, PGID, timestamps, coordinates.
- `var(--radius-md)` for panels and buttons.
- `var(--space-*)` for spacing.

Avoid:

- Repeating `"Poppins", Arial, sans-serif` directly inside views.
- Negative letter spacing in compact panels.
- Random `rgba()` colors for shadows or backgrounds.
- Large border radius for operational surfaces.

### 3.2 Animation Policy

Allowed animation:

- Recording indicator pulse.
- Emergency/alert pulse.
- Running sequence progress.
- Spinner for loading.

Disallowed animation:

- Page entrance animation.
- Card slide-up animation.
- Hover scale.
- Hover lift above 1px.
- Glow.

Search:

```bash
rg "animation:|@keyframes|scale\\(|translateY\\(|box-shadow: 0 4px|glow" web_frontend/src -n
```

Keep only functional motion.

### 3.3 Typography Cleanup

Chinese operational UI needs clarity more than personality.

Rules:

- Body text 14-16px.
- Labels 12-14px.
- Numeric telemetry can be 16-24px depending on importance.
- Avoid huge values unless they are the primary thing on the page.
- Use mono font only for numbers, coordinates, logs, PID/PGID, timestamps.

---

## 4. Page-by-Page Redesign Specification

## 4.1 DashboardView — System Overview

Status: first pass done. Needs review after screenshots.

Purpose:

- Give the operator and graduation-project reviewer a complete overview in one screen.
- Make the system look integrated: chassis, gimbal, lift, sequence, logs.

Desired layout:

```text
Header
├── CONTROL CONSOLE
├── 系统总控台
└── quick links: 序列 / 日志

Command Strip
├── connection
├── battery
├── gear
└── sequence state

Summary Tiles
├── 云台
├── 升降
├── 底盘
└── 电池

Console Grid 2x2
├── 云台姿态
├── 升降位置
├── 底盘状态
└── 序列执行

Bottom
└── 系统日志
```

Remaining improvements:

- Verify desktop screenshot at 1280x900 and 1440x900.
- Verify no content is hidden behind the fixed bottom status bar.
- Consider adding CPU/memory from `sensorStore.systemResources` into command strip if available.
- Consider adding hardware mode if backend state exposes it.
- If the summary tiles feel too visually flat, add stronger left border color per subsystem instead of bigger icons.

Acceptance criteria:

- First viewport shows header, command strip, summary tiles, and at least the top of the 2x2 panel grid.
- No panel uses large rounded corners.
- No page entrance animation.
- Logs are readable but not dominant.

## 4.2 GimbalView — 云台控制

Current issue:

- The page is usable and visually pleasant, but still feels like a form page with large cards.
- State feedback and control inputs should be closer.
- Presets are visible but not clearly subordinate to the main control task.

Target layout:

```text
Header
├── GIMBAL
├── 云台控制
├── subtitle: 三轴姿态控制与预设位置
└── right: enabled badge / enable / disable / stop

Main Work Area
├── Left Panel: 实时姿态
│   ├── Yaw current value + mini bar
│   ├── Pitch current value + mini bar
│   └── Roll current value + mini bar
└── Right Panel: 目标位置
    ├── Yaw slider + numeric input
    ├── Pitch slider + numeric input
    ├── Roll slider + numeric input
    ├── velocity slider/input
    └── action row: 归零 / 执行位置设置

Secondary Area
└── 姿态预设 horizontal row
```

Specific changes:

- Keep main area two columns on desktop: `minmax(320px, 0.8fr) minmax(520px, 1.2fr)`.
- Left realtime panel should use compact rows, not oversized separate tiles.
- Slider rows should align labels, slider, and numeric input in one grid:

```text
label | slider | input
```

- Presets should be smaller, likely a grid of six compact buttons.
- Use color only to indicate current active subsystem and dangerous stop state.
- `停止` should remain visually strong but not larger than primary action unless it is emergency-like.

Acceptance criteria:

- At 1280px width, realtime posture and target sliders are both visible above the fold.
- The user can understand current value and target input without scrolling.
- Presets do not visually compete with the main slider controls.

## 4.3 LiftView — 升降控制

Current issue:

- Height information, motion controls, and presets can be more tightly integrated.
- The page should better communicate current height, target height, limits, and mode.

Target layout:

```text
Header
├── LIFT
├── 升降控制
└── right: enabled badge / enable / disable / stop

Main Work Area
├── Left Panel: 高度反馈
│   ├── current height large numeric
│   ├── target height
│   ├── vertical/linear scale 0-1000mm
│   └── limit/status badges
└── Right Panel: 控制输入
    ├── mode segmented control: relative / absolute
    ├── target height input or stepper
    ├── speed input/slider
    └── action row: 上升 / 下降 / 移动到 / 归零

Secondary Area
└── 常用高度 presets
```

Specific changes:

- Put current height and target height in the same panel.
- Use a clear scale: `0 / 250 / 500 / 750 / 1000 mm` if space allows.
- If negative position is supported by backend, show the actual min/max policy clearly. Do not hard-code only 0-1000 if actual range includes `-500mm`.
- Relative and absolute modes must look mutually exclusive.
- Disable impossible actions visually.

Acceptance criteria:

- The operator can see current height and target before clicking move.
- Mode is unambiguous.
- The control panel has no permanent instructional text block.

## 4.4 ChassisView — 底盘控制

Current issue:

- The page likely has the most operational risk, so feedback and stop actions need stronger hierarchy.
- Direction pad, speed, steering, odometry, battery, gear should be arranged as one control surface.

Target layout:

```text
Header
├── CHASSIS
├── 底盘控制
└── right: gear/status + stop

Top Action/State Strip
├── battery
├── gear
├── speed
├── steering
└── odometry

Main Work Area
├── Left Panel: 运动控制
│   ├── direction pad
│   ├── stop centered / clearly visible
│   └── speed presets
└── Right Panel: 参数控制
    ├── speed slider/input
    ├── steering slider/input
    ├── gear selector
    └── reset odometry

Secondary Area
└── Wheel feedback / odometry detail
```

Specific changes:

- Direction controls should have fixed square dimensions so layout never shifts.
- Stop button must be visually distinct and always easy to find.
- Gear should use segmented control or compact option buttons, not a free-looking select if currently present.
- Battery and odometry should remain visible without scrolling.
- Avoid decorative car imagery; use numeric status and clear control affordances.

Acceptance criteria:

- All movement controls fit in one viewport at 1280x900.
- Stop is visible at all times in the control section.
- Speed and steering values are visible next to controls.

## 4.5 SensorView — 传感器管理

Status: density pass done. Further redesign recommended.

Current issue:

- Sensor page has many functions: start/stop nodes, record/replay, ROS graph, process monitoring, recording file browser.
- It should be treated as a technical operations page, not a help/instruction page.

Target layout:

```text
Status Header
├── mode
├── running state
├── nodes count
├── recording duration
└── ROS nodes/topics count

Action Bar
├── start/stop sensors
├── record/stop record
├── replay/stop replay
└── kill all

Main Grid
├── Left: ROS计算图
│   ├── tabs: 节点 / Topics / 进程
│   └── tree/process list
└── Right: 录制文件
    ├── folder selector
    ├── folder contents
    └── selected bag file state

Collapsed
└── 操作提示
```

Further improvements:

- Add selected bag file display near replay controls, so users know what will replay.
- When no bag file is selected, show replay button disabled with concise reason via tooltip or nearby muted text.
- Consider moving `操作提示` to a small icon button or `details`, already partially done.
- Fix any remaining raw `rgba()` and old hover styles in this file.
- Use `var(--space-*)` consistently in new styles.
- Consider giving ROS tree and recording browser fixed min heights so the grid is stable.

Acceptance criteria:

- ROS graph has the most visual space.
- Recording browser is visible but secondary.
- Help text is not permanently consuming work area.
- Status class works: stopped/running/recording/replaying are visibly different.

## 4.6 SequenceManageView — 序列工作室

This is the highest-value remaining redesign.

Why this matters:

- Sequence execution is a graduation-project highlight.
- A strong visual sequence editor communicates project complexity better than individual manual controls.
- Current page is functional but still reads like file management plus a form.

Target layout:

```text
Header
├── SEQUENCE
├── 序列工作室
├── sequence count / current file
└── right: 新建 / 保存 / 校验 / 运行 / 停止

Three-column Editor
├── Left Sidebar: 序列库
│   ├── search
│   ├── sequence list
│   └── compact metadata
├── Center Workspace: 时间线
│   ├── timeline ruler
│   ├── key point list/cards
│   ├── add point
│   └── validation messages
└── Right Inspector: 当前关键点
    ├── time
    ├── car controls
    ├── gimbal controls
    └── lift controls

Sticky Footer or Top Action Rail
└── 保存 / 取消 / 运行 / 停止 / JSON preview optional
```

Detailed behavior:

- Selecting a sequence in the left sidebar loads it into the center workspace.
- Selecting a timeline point opens its fields in the right inspector.
- Adding a point should append to timeline and immediately select it.
- The right inspector should not force every key point to expand inline.
- The center timeline should remain readable with many points.
- Save/run controls should be visible without scrolling.

Visual structure:

- Left sidebar width: 260-320px.
- Right inspector width: 300-360px.
- Center uses remaining width.
- At widths below 1100px, collapse into two columns: sequence list above or hidden behind view toggle.
- At mobile widths, keep existing library/editor mode but improve sticky actions.

Specific component placement:

Left sidebar:

```text
Search input
Create button
List item
  ├── name
  ├── duration / steps
  └── running indicator if active
```

Center timeline:

```text
Timeline toolbar
  ├── total duration
  ├── point count
  └── add point
Timeline point row
  ├── time
  ├── subsystem chips: car/gimbal/lift
  ├── short summary
  └── delete/reorder buttons
```

Right inspector:

```text
Selected point title
Time input
Car section
Gimbal section
Lift section
Validation messages
```

Acceptance criteria:

- A reviewer can immediately identify the page as a timeline editor.
- JSON editing details do not dominate the primary UI.
- Save and run controls remain visible.
- Running sequence has a clear but non-decorative indicator.
- The page remains usable with 10-20 timeline points.

## 4.7 LogsView — 日志浏览器

Current issue:

- Feature-rich but visually heavy.
- It should feel like an engineering log tool.

Target layout:

```text
Header
├── LOGS
├── 日志浏览器
└── right: refresh / flush / download

Toolbar
├── date filter
├── module filter
├── type filter
├── search
└── options: timestamp / autoscroll

Main Split
├── Left: compact file tree, 280-340px
└── Right: log content terminal, takes rest

Footer
└── line count / error count / warning count
```

Specific changes:

- Move filters into a single horizontal toolbar at the top.
- Keep file tree narrow.
- Let log content occupy most width.
- Error and warning counts should be visible near the toolbar or footer.
- Use mono font for log body and line numbers.
- Keep ANSI rendering, but ensure background and text contrast are strong.

Acceptance criteria:

- Log content is the dominant area.
- Filter controls do not consume a tall left sidebar.
- Refresh/flush/download are visually available but not oversized.

## 4.8 LogStreamView — 实时日志流

Current issue:

- It is likely functional but should be aligned with LogsView.

Target layout:

```text
Header
├── STREAM
├── 实时日志
└── right: connected badge / reconnect / pause / clear

Main
└── terminal-like stream area

Bottom
└── line count / pending count
```

Specific changes:

- Match LogsView terminal styling.
- Keep controls in one top row.
- Show connection state clearly.
- If auth is required later, ensure `/ws/logs` also authenticates.

Acceptance criteria:

- Looks like a live engineering console.
- Connection state is impossible to miss.
- Pause/clear/reconnect controls are available without taking vertical space.

---

## 5. Component and Pattern Recommendations

### 5.1 Add Shared Page Components

If multiple pages keep duplicating styles, create shared components under `web_frontend/src/components/ui/`.

Recommended components:

- `PageHeader.vue`
- `ActionBar.vue`
- `Panel.vue` or extend `Card.vue` into operational panel mode
- `StatusPill.vue`
- `SegmentedControl.vue`
- `TelemetryCell.vue`

Do not over-abstract immediately. Add a component only when at least 3 pages need the same pattern.

### 5.2 PageHeader API Sketch

```vue
<PageHeader
  eyebrow="GIMBAL"
  title="云台控制"
  subtitle="三轴姿态控制与预设位置"
>
  <template #actions>
    ...
  </template>
</PageHeader>
```

Expected behavior:

- Desktop: title left, actions right.
- Mobile: actions wrap below title.
- Uses design-system tokens only.

### 5.3 TelemetryCell API Sketch

```vue
<TelemetryCell
  label="速度"
  value="0.00"
  unit="m/s"
  tone="default"
/>
```

Use for:

- speed
- steering
- yaw/pitch/roll
- height
- battery
- odometry
- PID/PGID if adapted for process rows

### 5.4 SegmentedControl

Use for:

- Lift relative/absolute mode.
- Chassis gear selector if safe.
- Logs filters only if the option count is small.
- Sensor tabs only if replacing current tab buttons.

---

## 6. Implementation Order

Follow this order to minimize regression risk.

### Phase 1 — Finish Global Layout Cleanup

Files:

- `web_frontend/src/components/ui/Card.vue`
- `web_frontend/src/styles/design-system.scss`
- `web_frontend/src/styles/mixins-v2.scss`
- `web_frontend/src/styles/global.scss`
- `web_frontend/src/styles/animations.scss`

Tasks:

- [ ] Search and reduce remaining `radius-xl` usage in operational panels.
- [ ] Remove leftover decorative page/card animations.
- [ ] Replace repeated direct `Poppins` with `var(--font-heading)` where safe.
- [ ] Verify no button hover scale/lift remains in shared UI.
- [ ] Run `npm.cmd run type-check`.
- [ ] Run `npm.cmd run build`.

### Phase 2 — Manual Control Pages

Files:

- `web_frontend/src/views/GimbalView.vue`
- `web_frontend/src/views/LiftView.vue`
- `web_frontend/src/views/ChassisView.vue`

Tasks:

- [ ] Align all three pages to header/action/main/secondary layout.
- [ ] Put realtime feedback and controls next to each other.
- [ ] Make stop actions visible and semantically colored.
- [ ] Reduce panel radius and excess spacing.
- [ ] Use shared components where duplication is obvious.
- [ ] Verify each page at 1280x900 and 390x844.

### Phase 3 — Sequence Editor Redesign

File:

- `web_frontend/src/views/SequenceManageView.vue`

Tasks:

- [ ] Redesign to three-column editor on desktop.
- [ ] Move selected point editing to right inspector.
- [ ] Make timeline the center of the page.
- [ ] Add sticky save/run/stop actions.
- [ ] Preserve existing JSON save/load/run behavior.
- [ ] Verify with existing sequence files.

### Phase 4 — Logs

Files:

- `web_frontend/src/views/LogsView.vue`
- `web_frontend/src/views/LogStreamView.vue`

Tasks:

- [ ] Convert LogsView filters into top toolbar.
- [ ] Make log content the dominant area.
- [ ] Align LogStreamView with LogsView terminal style.
- [ ] Keep ANSI color rendering.
- [ ] Verify large log files remain usable.

### Phase 5 — Final Visual Verification

Tasks:

- [ ] Run `npm.cmd run type-check`.
- [ ] Run `npm.cmd run build`.
- [ ] Start Vite dev server.
- [ ] Capture screenshots:
  - Dashboard
  - Gimbal
  - Lift
  - Chassis
  - Sensor
  - Sequence
  - Logs
  - Log Stream
- [ ] Compare screenshots for consistent header, spacing, panels, buttons, and typography.
- [ ] Check mobile viewport for no overlap and no clipped button text.

---

## 7. Validation Checklist

Use this checklist after each page change.

Functional:

- [ ] Existing commands still call the same WebSocket command names.
- [ ] Existing HTTP calls still use `apiFetch` where appropriate.
- [ ] Store state names are not changed unless all consumers are updated.
- [ ] Sequence save/load/run behavior is preserved.
- [ ] Sensor record/replay state is preserved.

Layout:

- [ ] Main controls are visible without scrolling on desktop.
- [ ] Dangerous actions are visible and distinct.
- [ ] Feedback is adjacent to the control that changes it.
- [ ] No permanent help/instruction block consumes primary workspace.
- [ ] No nested cards unless used for repeated list items.

Visual:

- [ ] Panels use `var(--radius-md)` unless there is a strong reason.
- [ ] No glow.
- [ ] No decorative hover lift/scale.
- [ ] Fonts use design tokens.
- [ ] Colors use design tokens.
- [ ] Numeric telemetry uses mono font.

Responsive:

- [ ] 1280x900 works.
- [ ] 1440x900 works.
- [ ] 390x844 works without overlap.
- [ ] Buttons do not clip labels.
- [ ] Fixed bottom status bar does not cover important content.

Build:

- [ ] `npm.cmd run type-check` passes.
- [ ] `npm.cmd run build` passes.
- [ ] Generated `web_backend/app/static` assets are updated if production build is expected.

---

## 8. Known Risks and Notes

### Auth Integration

Frontend token utilities exist, but verify backend auth is merged before claiming auth is complete.

Check:

- `/api/auth/status` exists.
- HTTP middleware validates `Authorization: Bearer ...`.
- Main `/ws` accepts `auth` message.
- `/ws/logs` is either intentionally public or has equivalent auth support.

### Backend Dependency During UI Preview

Vite dev server proxies `/api` and `/ws` to `localhost:8000`. If backend is not running, UI layout can still be inspected, but status and commands will fail.

### Production Build

`npm.cmd run build` writes to:

```text
web_backend/app/static
```

This changes hashed asset names. Include generated assets in commits only when the branch expects production artifacts.

### Existing Dirty Worktree

There may be unrelated files in the worktree, such as screenshots, `.superpowers/`, or `.claude/settings.local.json`. Do not delete or revert them unless explicitly asked.

---

## 9. Definition of Done

The frontend redesign is done when:

1. All primary pages share a clear operational layout language.
2. Sequence editor looks like a real timeline/workflow tool, not just a JSON manager.
3. Manual control pages place feedback and controls together.
4. Logs pages read as engineering tools.
5. Decorative styling is removed or minimized.
6. Desktop demo looks coherent at first glance.
7. Type-check and build pass.
8. Screenshots prove no major overlap, clipping, or inconsistent page structure.

