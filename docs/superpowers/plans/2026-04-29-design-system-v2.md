# SimpleCar Design System v2 — 工业控制面板方向

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将设计系统从「Claude 内容消费品牌」转向「工业控制面板」方向——保留暖色底和克制留白，切换到无衬线字体，统一色彩饱和度，移除装饰性动效，保留功能性信号。

**Architecture:** 所有改动集中在 `design-system.scss`（色彩+字体+行高 token）、`mixins-v2.scss`（移除 scale active）、`global.scss`（移除 pulse 工具类）、`animations.scss`（清理装饰性 keyframes）、`Button.vue`（移除 scale），以及 4 个视图文件中的散落违规样式。

**Tech Stack:** Vue 3 + SCSS + Vite

**设计原则:** 三原则见正文第一节。

---

## 一、设计三原则（本次计划的设计依据）

1. **字体：无衬线为主，等宽为辅** — 标题 Poppins（保留），正文从 Lora 衬线改为 Noto Sans SC 无衬线，行高从 1.5 拉到 1.6。中文 14-16px 衬线体在 1080p 屏幕上笔画粘连，无衬线可读性更好。

2. **色彩：保留多强调色，统一饱和度** — 当前橙/蓝/绿三强调色对应三个物理子系统，信息意义明确，不砍。但统一到同一明度水平线，功能色降饱和。

3. **动效：区分「功能信号」和「装饰」** — 录制中 pulse、紧急告警 pulse、序列执行中指示 = 功能信号，保留。状态指示灯 idle pulse、button scale、card hover > 1px 上浮 = 装饰，移除。

---

### Task 1: 核心设计 Token 更新 — 字体 + 色彩 + 行高

**Files:**
- Modify: `web_frontend/src/styles/design-system.scss`

- [ ] **Step 1: 更新注释头**

替换文件头注释：
```scss
/**
 * SimpleCar Design System v4.0
 * Industrial Control Panel — warm cream base, sans-serif body, unified accents.
 *
 * Rules:
 * - Warm cream base (#faf9f5), not cold white.
 * - Sans-serif body (Noto Sans SC), Poppins headings.
 * - Three subsystem accents at matched lightness, desaturated functional colors.
 * - Border-based separation, minimal shadows.
 * - No decorative animations. Functional signals only (recording, alert, execution).
 */
```

- [ ] **Step 2: 替换正文字体 token**

```scss
// 改前
--font-family: "Lora", Georgia, serif;
// 改后
--font-family: "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
```

- [ ] **Step 3: 提升正文行高**

```scss
// 改前
--leading-relaxed: 1.5;
// 改后
--leading-relaxed: 1.6;
```

- [ ] **Step 4: 提升 text-tertiary 对比度**

```scss
// 改前
--text-tertiary: #b0aea5;
// 改后
--text-tertiary: #8a8880;
```

- [ ] **Step 5: 统一三强调色到同一明度线**

当前三色在 HSL 中亮度不一致。统一到 ~55% 亮度水平：

```scss
// 改前
--accent: #d97757;        // HSL: 15°, 60%, 60% — 偏亮
--accent-blue: #6a9bcc;   // HSL: 207°, 42%, 61%
--accent-green: #788c5d;  // HSL: 90°, 24%, 46% — 偏暗

// 改后
--accent: #c56a4a;        // HSL: 15°, 50%, 53% — 主操作（底盘/车辆）
--accent-blue: #5a8fb5;   // HSL: 207°, 38%, 53% — 传感器
--accent-green: #6d8a52;  // HSL: 90°, 26%, 43% — 升降（绿色天生显暗，需微提）
```

同步更新衍生变量：
```scss
// 改前
--accent-hover: #e08a6d;
--accent-active: #c56a4a;
--accent-subtle: rgba(217, 119, 87, 0.08);

// 改后
--accent-hover: #d4835e;
--accent-active: #b05a3d;
--accent-subtle: rgba(197, 106, 74, 0.08);
```

```scss
// 改前
--accent-blue-subtle: rgba(106, 155, 204, 0.1);
// 改后
--accent-blue-subtle: rgba(90, 143, 181, 0.1);
```

```scss
// 改前
--accent-green-subtle: rgba(120, 140, 93, 0.1);
// 改后
--accent-green-subtle: rgba(109, 138, 82, 0.1);
```

- [ ] **Step 6: 功能色降饱和**

```scss
// 改前
--success: #788c5d;
--success-subtle: rgba(120, 140, 93, 0.1);
--warning: #d97757;                    // 与 accent 同色 — 语义混淆
--warning-subtle: rgba(217, 119, 87, 0.1);
--danger: #d93737;
--danger-hover: #c03232;
--danger-subtle: rgba(217, 55, 55, 0.1);

// 改后
--success: #5c8a4a;                    // 降饱和暗绿
--success-subtle: rgba(92, 138, 74, 0.1);
--warning: #c27a2d;                    // 琥珀色，与 accent 橙明显区分
--warning-subtle: rgba(194, 122, 45, 0.1);
--danger: #c0392b;                     // 暗红，安全关键色
--danger-hover: #a83225;
--danger-subtle: rgba(192, 57, 43, 0.1);
```

- [ ] **Step 7: 验证**

运行：`cd F:/SimpleCar/web_frontend && npx sass --no-source-map src/styles/design-system.scss /dev/null 2>&1`
预期：无编译错误。

- [ ] **Step 8: 提交**

```bash
git add web_frontend/src/styles/design-system.scss
git commit -m "refactor(design): v4.0 tokens — sans-serif body, unified accents, desaturated functional colors"
```

---

### Task 2: 移除 Button scale active + 全局 pulse 工具类

**Files:**
- Modify: `web_frontend/src/styles/mixins-v2.scss:50-56`
- Modify: `web_frontend/src/components/ui/Button.vue:57-60`
- Modify: `web_frontend/src/styles/global.scss:241-258`
- Modify: `web_frontend/src/styles/animations.scss:80-92, 279, 334-343`

- [ ] **Step 1: 移除 mixins-v2.scss 中 btn-base 的 scale active**

```scss
// 改前（第 53-55 行）
  &:active {
    transform: scale(0.97);
  }
// 改后：删除这三行。保留 transition 声明中的 transform（card hover 需要），
// 但 btn-base 不再做 scale。
```

同时更新过渡声明，从 `btn-base` 中移除 `transform`（因为不再有 transform 过渡）：
```scss
// 改前（第 49-51 行）
  transition:
    background var(--duration-fast) var(--ease-out),
    transform var(--duration-fast) var(--ease-out);
// 改后
  transition:
    background var(--duration-fast) var(--ease-out);
```

- [ ] **Step 2: 移除 Button.vue 中的 scale active**

```css
/* 改前（第 59 行） */
  &:active { transform: scale(0.97); }
/* 改后：删除整行 */
```

- [ ] **Step 3: 移除 global.scss 中的 pulse keyframes 和 .animate-pulse 类**

删除第 241-244 行：
```css
/* DELETE */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

删除第 255-257 行：
```css
/* DELETE */
.animate-pulse {
  animation: pulse 2s ease-in-out infinite;
}
```

- [ ] **Step 4: 移除 animations.scss 中的装饰性 pulse**

删除 `@keyframes pulse` 块（第 80-87 行）：
```scss
/* DELETE */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

保留 `@keyframes pulseRing`（可能用于告警），但标注为仅告警使用。

删除 `.animate-pulse` 工具类（第 279 行）：
```scss
/* DELETE */
.animate-pulse { animation: pulse 2s ease-in-out infinite; }
```

删除 `.hover-scale` 工具类（第 334-343 行）：
```scss
/* DELETE */
.hover-scale {
  transition: transform var(--duration-fast) var(--ease-out);
  &:hover { transform: scale(1.02); }
}
```

- [ ] **Step 5: 验证**

运行：`cd F:/SimpleCar/web_frontend && grep -rn "scale(0.97)\|scale(1.0[0-9])" src/styles/ src/components/ui/`
预期：仅保留 card hover 的 `translateY` 无 scale。

- [ ] **Step 6: 提交**

```bash
git add web_frontend/src/styles/mixins-v2.scss web_frontend/src/styles/global.scss web_frontend/src/styles/animations.scss web_frontend/src/components/ui/Button.vue
git commit -m "fix(design): remove button scale active, global pulse, and hover-scale utility"
```

---

### Task 3: 修复字体 weight 非标准值 + 替换 body 字体引用

**Files:**
- Modify: `web_frontend/src/views/GimbalView.vue`
- Modify: `web_frontend/src/styles/global.scss:27-35`
- Modify: `web_frontend/src/styles/mixins-v2.scss:1-8`

- [ ] **Step 1: GimbalView 修复 font-weight: 750 → 700**

三处（约在第 321、376、470 行），全部替换：

```css
/* 改前 */
font-weight: 750;
/* 改后 */
font-weight: var(--weight-bold);  /* = 700 */
```

- [ ] **Step 2: global.scss 更新 body 字体**

```css
/* 改前（第 28 行） */
font-family: "Lora", Georgia, "PingFang SC", "Microsoft YaHei", serif;
/* 改后 */
font-family: "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
```

更新 body 行高：
```css
/* 改前（第 30 行） */
line-height: 1.5;
/* 改后 */
line-height: var(--leading-relaxed);  /* = 1.6 */
```

- [ ] **Step 3: mixins-v2.scss 更新注释头**

```scss
// 改前
 * Mixins V3 — Anthropic Claude Brand
 *
 * Warm cream base. Border separation. Orange accent.
 * Poppins headings. Lora body.
// 改后
 * Mixins V4 — Industrial Control Panel
 *
 * Warm cream base. Border separation. Matched accents.
 * Poppins headings. Noto Sans SC body.
```

- [ ] **Step 4: 验证**

运行：`cd F:/SimpleCar/web_frontend && grep -rn "Lora\|font-weight: 750" src/`
预期：无结果（Lora 仅保留在 design-system.scss 的注释中作为历史记录，750 全部替换）。

- [ ] **Step 5: 提交**

```bash
git add web_frontend/src/views/GimbalView.vue web_frontend/src/styles/global.scss web_frontend/src/styles/mixins-v2.scss
git commit -m "fix(font): replace Lora with Noto Sans SC, fix font-weight 750→700, line-height 1.5→1.6"
```

---

### Task 4: 视图中移除装饰性动画，保留功能信号

**Files:**
- Modify: `web_frontend/src/views/SensorView.vue`
- Modify: `web_frontend/src/views/DashboardView.vue`
- Modify: `web_frontend/src/views/ChassisView.vue`
- Modify: `web_frontend/src/views/SequenceManageView.vue`

- [ ] **Step 1: SensorView — 移除 idle status-dot pulse，保留 recording-pulse**

删除 `.status-dot` 的 pulse 动画（第 875 行）：
```css
/* 改前 */
.status-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: currentColor;
  animation: pulse 2s infinite;
}
/* 改后 */
.status-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  background: currentColor;
}
```

删除不再使用的局部 `@keyframes pulse`（第 878-881 行）：
```css
/* DELETE */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

删除 rosbag active 卡片的 pulse 动画（第 1709 行）：
```css
/* 改前 */
.content-item.rosbag.active {
  background: var(--danger-subtle);
  border: 1px solid var(--separator);
  animation: pulse 2s infinite;
}
/* 改后 */
.content-item.rosbag.active {
  background: var(--danger-subtle);
  border: 1px solid var(--danger);  /* 用静态边框替代闪烁 */
}
```

删除另一个局部 `@keyframes pulse`（第 1712-1715 行）：
```css
/* DELETE */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.8; }
}
```

**保留不动**（功能信号）：
- `recording-pulse` keyframes（第 918-925 行）— 录制中红色脉冲，告知操作员数据正在写入
- `.recording-duration.recording` 的 `recording-pulse`（第 915 行）
- `.btn-record.recording` 的 `recording-pulse`（第 1048 行）

- [ ] **Step 2: DashboardView — 移除 param-item scale hover**

```css
/* 改前（第 476-479 行） */
.param-item {
  ...
  &:hover {
    background: var(--bg-primary);
    transform: scale(1.02);
  }
}
/* 改后 */
.param-item {
  ...
  &:hover {
    background: var(--bg-primary);
  }
}
```

- [ ] **Step 3: ChassisView — 移除 d-pad 按钮 scale hover**

两处（第 379 和 386 行）：
```css
/* 改前 */
.dpad-btn:hover {
  ...
  transform: scale(1.05);
}
/* 改后：删除 transform: scale(1.05); 保留其他样式 */
```

```css
/* 改前 */
.dpad-btn.active {
  ...
  transform: scale(1.05);
}
/* 改后：删除 transform: scale(1.05); 保留其他样式 */
```

- [ ] **Step 4: SequenceManageView — 评估 running-pulse 和 pulse-scale**

`running-pulse`（第 739 行）在序列卡片执行中显示——这是功能信号（告知操作员「有任务在执行中」），**保留**。

`pulse-scale`（第 776 行）是装饰性的卡片缩放脉冲——**移除**：
```css
/* DELETE */
animation: pulse-scale 1.5s infinite;
```
及对应的 keyframes 块。

- [ ] **Step 5: 验证**

运行构建：`cd F:/SimpleCar/web_frontend && npm run build 2>&1 | tail -5`
预期：构建成功。

- [ ] **Step 6: 提交**

```bash
git add web_frontend/src/views/SensorView.vue web_frontend/src/views/DashboardView.vue web_frontend/src/views/ChassisView.vue web_frontend/src/views/SequenceManageView.vue
git commit -m "fix(design): remove decorative animations (idle pulse, scale hover), keep functional signals (record pulse, running pulse)"
```

---

### Task 5: 最终验证

**Files:** 无（仅验证）

- [ ] **Step 1: TypeScript 类型检查**

```bash
cd F:/SimpleCar/web_frontend && npm run type-check
```
预期：仅 `App.vue(206,16): 'checkNetwork' is declared but never read` 一个预存错误。

- [ ] **Step 2: Vite 生产构建**

```bash
cd F:/SimpleCar/web_frontend && npm run build
```
预期：构建成功。

- [ ] **Step 3: 颜色总数统计**

```bash
cd F:/SimpleCar && grep -cP '--[\w-]+:\s*#[0-9a-fA-F]{6}' web_frontend/src/styles/design-system.scss
```
预期：≤ 15 个（含背景、文字、强调、功能、边框）。

- [ ] **Step 4: 禁止项排查**

```bash
echo "=== scale ===" && grep -rn "scale(" web_frontend/src/styles/ web_frontend/src/components/ui/ 2>/dev/null || echo "(none)"
echo "=== glow ===" && grep -rn "box-shadow: 0 0.*rgba" web_frontend/src/views/ 2>/dev/null || echo "(none)"
echo "=== font-weight: 750 ===" && grep -rn "font-weight: 750" web_frontend/src/ 2>/dev/null || echo "(none)"
echo "=== Lora ===" && grep -rn "Lora" web_frontend/src/ 2>/dev/null | grep -v "design-system.scss" | grep -v "node_modules" || echo "(none in active use)"
```

- [ ] **Step 5: 提交构建产物**

```bash
git add web_backend/app/static/ && git commit -m "chore: update production build artifacts for design v4.0"
```

---

## 实现顺序

```
Task 1 (token 更新) → Task 2 (移除 scale + pulse 工具类) → Task 3 (字体替换)
                                                                    ↓
                                                            Task 4 (视图中移除装饰动画)
                                                                    ↓
                                                            Task 5 (最终验证)
```

Task 1、2、3 严格顺序执行（Task 2 依赖 Task 1 新的 color token 已就位，避免引用不存在的颜色）。Task 4 依赖前三个全部完成。

---

## 变更影响总结

| 文件 | 改动类型 | 改动量 |
|------|---------|--------|
| `design-system.scss` | 色彩值 + 字体 + 行高 token | ~30 行 |
| `mixins-v2.scss` | 移除 scale active + 更新注释 | ~5 行 |
| `global.scss` | body 字体 + 行高 + 移除 pulse | ~10 行 |
| `animations.scss` | 移除 pulse keyframes + hover-scale | ~20 行 |
| `Button.vue` | 移除 scale active | 1 行 |
| `Card.vue` | 无需改动 | — |
| `GimbalView.vue` | font-weight 修复 | 3 行 |
| `DashboardView.vue` | 移除 scale(1.02) | 1 行 |
| `ChassisView.vue` | 移除 scale(1.05) ×2 | 2 行 |
| `SensorView.vue` | 移除 idle pulse ×3 | ~15 行 |
| `SequenceManageView.vue` | 移除 pulse-scale | ~8 行 |
| **合计** | | **~95 行改动** |
