# Kimi 风格前端重设计 + 前后端工程化重构 — 设计文档

日期：2026-07-22
状态：已批准（auto 模式下按用户指令执行）
范围：`web_frontend/`（视觉 + 代码结构）、`web_backend/`（代码结构）。硬件包（chassis/damiao/lift/sensor）不在本轮范围。

## 1. 目标

1. 前端美术/颜色/组件/布局全面切换为「Kimi 风」：极简、近单色、单一强调色、大留白、细边框、柔和圆角、微阴影、深色模式精致。
2. 前端代码：消除巨型单体文件中的复制逻辑与死代码，模块化、DRY。
3. 后端代码：消除 `core/hardware.py` 内部复制、修分层耦合，行为完全不变。

## 2. 现状依据（三路审计结论）

- 前端 token 骨干健康（`styles/design-system.scss` 242 行 + ~50 个别名 token），约 40 处硬编码颜色/圆角/阴影绕过 token（AttitudeBall JS 颜色、暖棕阴影族、4/6/7px 半径、ANSI 洋红/青色等）。
- 前端大文件体积主要来自 style block；真正值得拆的 script 只有 LogsView 与 App.vue。recover 生命周期在 GimbalView/LiftView 逐字复制 ×2；日志转义/着色三套实现；`.panel` 样式逐字重复 ×3；mixins-v2.scss 34 个 mixin 仅 9 个在用。
- 后端 `_exec_async`/`_exec_sensor_async` 近乎复制（~65 行）、`enable_all`/`disable_all`、`gimbal_recover`/`lift_recover` 同构；`get_backend_logger` 全局在 main.py 导致 api→main 延迟 import 循环；HTTP/WS 各 7 个 sensor 端点浅重复；`velocity=0 → None` 潜在 bug；死方法 `run_sequence`/`lift_is_enabled`。
- 测试安全网：423 pytest 全绿（WS 命令面、广播、关闭竞态均被钉住）；前端有 type-check/lint/stylelint/quality/build 门。

## 3. 视觉设计（Kimi 风）

### 3.1 色彩

- 浅色：`--bg` 暖白 `#fafafa`，`--panel`/`--surface-card` 纯白 `#ffffff`，`--text` 近黑 `#171717`，次级 `#525252`/`#8a8a8a`，`--line` `#e5e5e5`。
- 深色：`--bg` `#0a0a0a`，面板 `#161616`/`#1c1c1c`，文本 `#f5f5f5`，`--line` `#262626`。
- 单一强调色：Kimi 蓝（light `#3d63f5` / dark `#7c9bff`），`--accent-soft/-strong` 配套。
- 语义信号色降饱和收敛（green/amber/red 各一），保留 per-axis 编码（Gimbal 三轴）但降低饱和度。
- 别名层（`--bg-primary`、`--text-primary`、`--radius-md` 等 ~50 个）全部保留并重指向新值，不逐文件改名。

### 3.2 质感与布局

- 删除 body 控制室网格纹理与径向辉光（`global.scss:39-94`）→ 纯色背景。
- 阴影：暖棕族全部改为中性黑低透明度；卡片默认近乎无阴影，仅 popover/toast/drawer 用轻阴影。
- 去掉 hover `translateY(-2px)` 抬升（card mixin、Dashboard tiles、Button 等 ~6 处），改为边框/背景微变化。
- 圆角刻度统一：`--radius-xs: 8px`、`--radius-sm: 10px→12px`、`--radius: 16px`、`--radius-full`；清扫 4/6/7px 字面量（Badge、Button.sm、SensorControlBar、SensorView、Toast 左边条等）。
- 布局骨架不变（58px 顶栏 / 44px 状态栏 / 1360px 容器 / 24px 网格距），仅视觉换新；`standard` 密度保留。

### 3.3 字体与同步项

- 保留 Instrument Sans + JetBrains Mono + Noto Sans SC；删除 `--serif-display`/`--serif-text`/`--mono-compact` 死 token 与 index.html 中未用的 Noto Serif SC 加载。
- `index.html` 预绘脚本颜色、favicon fill、`AttitudeBall.vue` 的 9 个 three.js 硬编码色接入新调色板（JS 侧做主题色映射表）。
- ANSI 日志调色板补齐 token 化（洋红/青色硬编码）。
- `DESIGN_SPEC.md` 重写为 Kimi 风规范。

## 4. 前端代码重构

按价值/风险排序，行为不变：

1. **死代码删除**：`stores/logs.ts` 整个、types/index.ts 6 个死 interface、logStream/sensors/websocket 死 API、mixins-v2.scss ~25 个死 mixin、global.scss 死工具类；修正 views/AGENTS.md:36 失实描述。
2. **`composables/useRecoverCommand.ts`**：统一 GimbalView/LiftView recover 生命周期（各 −60 行）。
3. **`utils/logFormat.ts`**：escapeHtml/parseLogLine/formatColoredText/formatSize 单一份；LogsView script −90 行；helpers.ts 死导出清理。
4. **PageHeader 移动端覆盖下沉**到 `components/ui/PageHeader.vue`，删 LogsView/LogStreamView 两段 `:deep` 重复。
5. **`.panel` 样式收敛**为共享 mixin（SensorView/RosGraphPanel/RecordingPanel 三份重复，−100~150 行 SCSS）。
6. **App.vue 拆分**：`composables/useAppWebSocket.ts`（WS handlers 注册表 + sensor error 认领规则注入）、`components/layout/AppStatusBar.vue`、`components/layout/AppMobileDrawer.vue`；App.vue → ~500 行。
7. **stores/sensors.ts 瘦身**：默认节点表外移 `stores/sensors/defaults.ts`、录制计时器抽 `useRecordingTimer`、删 `groupedNodes`、收窄导出。
8. **helpers 补 `parseNumericInput`**，替换两 view 空串守卫；`utils/sequenceNormalize.ts` 接管 SequenceManageView 内联迁移逻辑；types/index.ts 与 sequence/types.ts 重复类型去重（以 sequence/types.ts 为准）。
9. LogStreamView 重连退避与 wsClient 去重：仅提取共享退避 helper（保守做法）。

预期：删除约 600–800 行；LogsView → ~700 行、App.vue → ~500 行、GimbalView/LiftView 各 −60 行、sensors.ts → ~380 行。

## 5. 后端代码重构

行为不变；保持所有公开名（`HardwareManager` 方法名、`ws_api.manager`/`ws_api.hardware`、`ws_commands.get_backend_logger`、导入路径）。

- **P0（纯 DRY）**：
  1. `_set_all_enabled(enable: bool)` 合并 enable_all/disable_all；
  2. `_recover(target, level)` 合并 gimbal_recover/lift_recover；
  3. `services/state.py::build_state_payload(hw)` 供 http.py 与 websocket_commands.py 共用；
  4. `_resolve_sequence_path()` 提取重复的路径包含校验；
  5. 修复 `float(velocity) if velocity else None` → `is not None`（零值边界 bug，提交说明中标注）；
  6. 删 `run_sequence`、`lift_is_enabled` 死方法。
- **P1（结构性）**：
  7. `core/execution.py`：AsyncExecutor 消除 `_exec_async`/`_exec_sensor_async`/双 lock getter（−100 行）；
  8. `core/runtime_log.py`：迁移 `get_backend_logger` 全局，消除 api→main 延迟 import；`hardware._logger` 私有读取改公开访问器；
  9. motion facade 提取（`core/motion.py`），hardware.py ≤ ~400 行，公开方法名全部保留；
  10. `websocket_commands.py` 的 `_log_info()` helper 收敛 ~10 份样板。
- **P2（选做，需动测试）**：ConnectionManager 注入 hardware getter；HardwareManager 迁 services/ 留 compat re-export。本轮仅在 P0/P1 全绿后视余量执行。

## 6. 验证

每波执行后：
- `python -m pytest tests -q`（基线 423 passed）
- `pyright`
- `cd web_frontend && npm run type-check && npm run lint && npm run stylelint && npm run build`
- 视觉波后目检关键页面（Playwright 截图浅色/深色）。

## 7. 不做的事（YAGNI）

- 不改组件 props/事件 API；不改 WS/HTTP 协议；不动硬件包；不引入新依赖；
- 不做暗色优先默认值变更（保持系统偏好决定）；
- 不替换 `sys._log_broadcaster` 跨包隐式接线（跨包爆炸半径，记录为后续项）；
- LiftView/GimbalView/DashboardView 模板继续保留单文件（样式去重后自然瘦身）。
