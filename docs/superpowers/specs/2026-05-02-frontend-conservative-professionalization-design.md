# SimpleCar 前端保守专业化设计方案

日期：2026-05-02

## 1. 背景

SimpleCar 前端已经具备完整的控制台功能：系统总览、云台、升降、底盘、传感器、序列管理、日志浏览和实时日志。现有设计系统也已经明确转向工业控制面板风格，核心依据是 `docs/工业控制面板设计提示词.md` 和 `web_frontend/src/styles/design-system.scss`。

当前问题不是缺少视觉方向，而是执行不完全一致。部分页面使用新版 `Card` / `Button` 组件，部分页面仍保留自定义 `.panel`、`.btn`、页面级圆角、历史动画和旧设计语言。结果是页面功能完整，但视觉上像多个阶段叠加形成的界面。

本方案的目标是做保守专业化优化：不改变业务流程，不新增依赖，不重写复杂页面，只把现有界面收敛成一致、清晰、可信的工业控制台。

## 2. 设计目标

1. 统一视觉语言：页面、组件、状态、按钮和面板应像同一个系统。
2. 提升操作可信度：关键状态和危险操作要更清晰，装饰性视觉不干扰判断。
3. 降低维护成本：减少页面内重复样式和硬编码，使后续页面更容易遵循同一套规范。
4. 保持低风险：不修改 WebSocket、HTTP API、Pinia store 或硬件控制逻辑。

## 3. 非目标

以下内容不在本轮范围内：

- 不做暗色主题。
- 不做科技感大改版、霓虹、渐变、毛玻璃或装饰背景。
- 不重排 `SensorView`、`SequenceManageView` 的核心交互结构。
- 不引入新的 UI 框架、图标库或动画库。
- 不改后端 API、WebSocket 协议或硬件状态模型。

## 4. 设计原则

本轮优化遵循 `docs/工业控制面板设计提示词.md`：

- 安静优于炫技。
- 信号优于装饰。
- 可读性优于品牌。
- 被信任的秩序优于被欣赏的美。

允许的视觉运动只包括：

- 录制中提示。
- 告警或危险状态提示。
- 序列执行中进度反馈。
- 加载 spinner。
- 很轻的 hover / focus 过渡。

不允许保留的视觉模式：

- 非功能性的 blur / glass / glow。
- hover 或 active 的 `scale()` 缩放。
- idle 状态闪烁。
- 装饰性页面入场动画。
- 大圆角工作面板。

## 5. 总体方案

采用“组件与页面骨架统一”为主线，同时包含必要的设计系统清理。

页面结构统一为：

```text
Page Header
├── Eyebrow / module label
├── Page title
├── One-line subtitle
└── Right-side status and primary actions

Action Bar
├── Primary command group
├── Secondary command group
└── Dangerous command separated on the right

Main Work Area
├── Primary feedback panel
└── Primary control/input panel

Secondary Area
└── Presets, logs, file list, inspector, or collapsed help
```

`DashboardView` 是例外。它是系统总览页，应保持状态汇总布局，而不是强行套用控制/反馈双栏。

## 6. 设计系统调整

### 6.1 Token

保留当前工业控制面板色彩方向：

- 页面底色：`--bg-secondary: #faf9f5`
- 卡片底色：`--bg-primary: #ffffff`
- 主强调色：`--accent: #c56a4a`
- 功能色：降饱和的 success / warning / danger

需要清理：

- 历史注释中与 Apple、glass、liquid glass 不一致的设计语言。
- 直接写在视图里的重复 `rgba()`、硬编码圆角、硬编码字号。
- 不符合规范的负字距和宽字距，保留仅限标题或短英文标签的合理使用。

### 6.2 组件

`Card.vue`、`Button.vue`、`Badge.vue` 和页面内 panel 需要收敛到同一视觉规则：

- 工作面板圆角使用 `var(--radius-md)`。
- 面板边框使用 `var(--separator)`。
- 阴影使用 `var(--shadow-card)`，不使用强阴影或光晕。
- 按钮高度和 padding 使用 design token。
- 危险按钮使用 `danger`，警告操作使用 `warning` 或独立语义样式。
- 禁用态只降低透明度，不额外增加装饰。

## 7. 页面策略

### 7.1 App Shell

`App.vue` 保持现有顶部导航和底部状态栏，但需要清理：

- 移除移动菜单 overlay 的非必要 `backdrop-filter`。
- 修正或确认中文文案编码，避免局部乱码风险。
- 保持急停按钮在桌面和移动端都清晰可达。
- 页面切换动画可以缩短或取消，避免装饰性入场感。

### 7.2 DashboardView

保留系统总览定位。

优化重点：

- 统一 panel/card 样式。
- 让状态卡、子系统摘要、日志摘要使用一致标题层级。
- 避免局部手写样式和组件样式冲突。

不重构信息架构。

### 7.3 GimbalView

已经接近目标形态，作为页面骨架统一的参考页。

优化重点：

- 移除 slider thumb hover 的 `scale()`。
- 统一 `Card` 与页面内 panel 的 radius / padding。
- 保留三轴姿态球，但去掉非必要 blur 或玻璃质感。
- 保持实时反馈与目标输入并列。

### 7.4 LiftView

优化重点：

- 将页面标题、状态、主要操作收敛到标准 Page Header / Action Bar。
- 统一高度读数、目标高度、模式切换的视觉层级。
- 移除 glow、重复硬编码颜色和双分号等样式问题。

不改变升降控制逻辑。

### 7.5 ChassisView

优化重点：

- 将停止、安全相关操作放在更明确的位置。
- 统一方向控制、速度设置、里程和电池状态的 panel 样式。
- 移除 hover scale 或过度动画。

不改变运动命令发送逻辑。

### 7.6 SensorView

这是复杂页面，本轮只做视觉收敛，不做结构重排。

优化重点：

- 保留已做过的密度优化。
- 移除 idle blink，保留录制中和危险状态动效。
- 统一 action bar、panel、tab、tree row 的基础间距和边框。
- 避免改动 ROS graph 数据结构和 store 行为。

### 7.7 SequenceManageView

本轮不做三栏重构，只做低风险收敛。

优化重点：

- 统一运行状态、文件列表、时间线和编辑区的 panel 样式。
- 保留执行中动效，但避免 idle pulse。
- 统一保存、运行、停止等按钮的语义和位置。

### 7.8 LogsView / LogStreamView

优化重点：

- 保持日志可读性优先。
- 确保 ANSI 颜色适配暖白背景。
- 统一过滤、刷新、暂停/恢复操作条。
- 不改变日志解析和 WebSocket 流逻辑。

## 8. 实现边界

建议实现顺序：

1. 清理全局设计 token、mixins 和历史注释。
2. 收敛 `Card.vue`、`Button.vue`、`Badge.vue` 的基础样式。
3. 处理 `App.vue` shell 的 blur、动画和文案编码风险。
4. 逐页做低风险样式收敛：Dashboard、Gimbal、Lift、Chassis。
5. 对 Sensor、Sequence、Logs 只做视觉一致性清理。
6. 运行前端构建检查。

每一步都应避免修改业务逻辑。

## 9. 验收标准

- 所有主页面看起来属于同一工业控制台系统。
- 主要操作和危险操作位置稳定、语义清晰。
- 无非功能性的 blur、glow、hover scale、idle blink。
- 工作面板默认使用 8px 圆角和细边框。
- 中文文案不出现乱码。
- 不新增依赖。
- 前端构建通过。

## 10. 风险与缓解

风险：`SensorView` 和 `SequenceManageView` 文件较大，直接重构容易引入回归。

缓解：本轮不重排核心结构，只清理样式和局部组件表现。

风险：全局组件样式改动可能影响多个页面。

缓解：先做小范围 token 和组件收敛，再逐页检查视觉结果。

风险：临时 `.superpowers/brainstorm/` 文件可能进入工作树。

缓解：正式提交只包含 spec 和后续受控源码改动，不提交临时预览文件。
