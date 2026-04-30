# Frontend Design Polish — Claude Brand Consistency

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute the P0-P2 design review fixes: eliminate CSS errors, remove the duplicate variables.scss, unify views on shared UI components, replace emoji with SVG icons, and enforce Claude brand visual consistency.

**Architecture:** Incremental cleanup — each task touches a focused set of files. P0 tasks are independent and can run in parallel. P1 tasks depend on P0 being complete (the design tokens must be stable first). P2 tasks are polish on top of P1.

**Tech Stack:** Vue 3 + SCSS + Design System v3.0 (Claude Anthropic brand)

---

### Task 1 (P0): Add `--ease-spring` CSS variable and clean `--accent-glow`

**Files:**
- Modify: `web_frontend/src/styles/design-system.scss`

- [ ] **Step 1: Add missing variable and remove unused glow variable**

Open `web_frontend/src/styles/design-system.scss`. In the `:root` block, after the `--ease-out` line (line 114), insert:

```scss
  --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
```

There is no `--accent-glow` variable defined in design-system.scss today, but `animations.scss` references it in the `glow` keyframes and `.hover-glow` class. Rather than adding a glow variable (which violates Claude's no-glow philosophy), we replace the `glow` keyframes with a neutral pulse and remove `.hover-glow` in a later task. For now, just add `--ease-spring`.

- [ ] **Step 2: Verify the variable is defined**

Run: `grep -n "ease-spring" F:/SimpleCar/web_frontend/src/styles/design-system.scss`
Expected: One line showing the variable definition.

- [ ] **Step 3: Commit**

```bash
git add web_frontend/src/styles/design-system.scss
git commit -m "fix(design): add missing --ease-spring CSS variable"
```

---

### Task 2 (P0): Fix all CSS syntax errors (double semicolons, compressed declarations)

**Files:**
- Modify: `web_frontend/src/views/ChassisView.vue`
- Modify: `web_frontend/src/views/LiftView.vue`
- Modify: `web_frontend/src/views/LogsView.vue`

- [ ] **Step 1: Fix ChassisView.vue double semicolons**

Two occurrences at lines 382 and 450, both `background: var(--accent);;` → `background: var(--accent);`

Line 382:
```css
/* Before */
  background: var(--accent);;
/* After */
  background: var(--accent);
```

Line 450:
```css
/* Before */
  background: var(--accent);;
/* After */
  background: var(--accent);
```

- [ ] **Step 2: Fix LiftView.vue double semicolons + compressed declarations**

Line 332: `background: var(--success); color: var(--text-inverse);` → split into two lines:
```css
  background: var(--success);
  color: var(--text-inverse);
```

Line 386: `background: var(--success); color: var(--text-inverse);` → split into two lines:
```css
  background: var(--success);
  color: var(--text-inverse);
```

Line 686: `background: var(--accent);;` → `background: var(--accent);`

Line 753: `background: var(--success); color: var(--text-inverse);` → split into two lines:
```css
  background: var(--success);
  color: var(--text-inverse);
```

- [ ] **Step 3: Fix LogsView.vue double semicolons**

Find all 5 occurrences of `background: var(--accent);;` at lines 636, 715, 974, 1177, 1217 and change each to `background: var(--accent);`.

- [ ] **Step 4: Verify no double semicolons remain**

Run: `grep -rn ";;" F:/SimpleCar/web_frontend/src/`
Expected: No results.

- [ ] **Step 5: Commit**

```bash
git add web_frontend/src/views/ChassisView.vue web_frontend/src/views/LiftView.vue web_frontend/src/views/LogsView.vue
git commit -m "fix(css): remove double semicolons and split compressed declarations"
```

---

### Task 3 (P0): Delete duplicate `variables.scss` and remove unused glow animations

**Files:**
- Delete: `web_frontend/src/styles/variables.scss`
- Modify: `web_frontend/src/styles/animations.scss`

`variables.scss` is the old Tailwind-style blue theme. It is NOT imported by any file in the project. Safe to delete.

- [ ] **Step 1: Verify variables.scss has no imports**

Run: `grep -rn "variables.scss" F:/SimpleCar/web_frontend/src/`
Expected: No results (confirmed earlier).

- [ ] **Step 2: Delete the file**

```bash
rm F:/SimpleCar/web_frontend/src/styles/variables.scss
```

- [ ] **Step 3: Remove glow keyframes and classes from animations.scss**

The `glow` keyframes (lines 168-175), `.animate-glow` (lines 307-309), and `.hover-glow` (lines 357-363) reference `--accent-glow` which doesn't exist and glow effects violate the Claude design philosophy. Remove all three blocks.

Remove lines 168-175:
```scss
/* DELETE this block */
@keyframes glow {
  0%, 100% {
    box-shadow: 0 0 5px var(--accent-glow);
  }
  50% {
    box-shadow: 0 0 20px var(--accent-glow), 0 0 40px var(--accent-glow);
  }
}
```

Remove lines 307-309:
```scss
/* DELETE this block */
.animate-glow {
  animation: glow 2s ease-in-out infinite;
}
```

Remove lines 357-363:
```scss
/* DELETE this block */
.hover-glow {
  transition: box-shadow var(--duration-normal) var(--ease-out);
  
  &:hover {
    box-shadow: 0 0 20px var(--accent-glow);
  }
}
```

- [ ] **Step 4: Verify cleanup**

Run: `grep -rn "glow\|accent-glow" F:/SimpleCar/web_frontend/src/styles/`
Expected: No results.

- [ ] **Step 5: Commit**

```bash
git add web_frontend/src/styles/
git commit -m "fix(design): delete duplicate variables.scss and remove glow animations"
```

---

### Task 4 (P1): Add missing icons to Icon.vue

**Files:**
- Modify: `web_frontend/src/components/ui/Icon.vue`

- [ ] **Step 1: Add new icon templates**

Insert after the existing `v-else-if="name === 'check'"` block (after line 91) and before the `<!-- Fallback -->` comment. Add:

```html
    <!-- Battery -->
    <template v-else-if="name === 'battery'">
      <rect x="2" y="7" width="16" height="10" rx="2" />
      <path d="M22 9v6" />
      <rect x="5" y="10" width="10" height="4" rx="1" />
    </template>
    <!-- Record (circle for recording indicator) -->
    <template v-else-if="name === 'record'">
      <circle cx="12" cy="12" r="9" />
      <circle cx="12" cy="12" r="4" />
    </template>
    <!-- Alert / Warning triangle -->
    <template v-else-if="name === 'alert'">
      <path d="M12 3 2 21h20L12 3Z" />
      <path d="M12 10v4" />
      <circle cx="12" cy="17" r="0.5" fill="currentColor" />
    </template>
    <!-- Home -->
    <template v-else-if="name === 'home'">
      <path d="m3 10 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V10Z" />
      <path d="M9 21V12h6v9" />
    </template>
    <!-- Enable (power symbol) -->
    <template v-else-if="name === 'power'">
      <path d="M12 2v8" />
      <circle cx="12" cy="16" r="6" />
    </template>
    <!-- Car/vehicle icon -->
    <template v-else-if="name === 'vehicle'">
      <rect x="2" y="10" width="20" height="10" rx="2" />
      <circle cx="7" cy="20" r="2" />
      <circle cx="17" cy="20" r="2" />
      <path d="M5 10V7a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v3" />
    </template>
    <!-- Trash/delete -->
    <template v-else-if="name === 'trash'">
      <path d="M4 6h16" />
      <path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2" />
      <path d="M19 6v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V6" />
      <path d="M10 10v6" />
      <path d="M14 10v6" />
    </template>
    <!-- Folder -->
    <template v-else-if="name === 'folder'">
      <path d="M2 7a2 2 0 0 1 2-2h5l2 2h9a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7Z" />
    </template>
    <!-- Clock -->
    <template v-else-if="name === 'clock'">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 3" />
    </template>
```

- [ ] **Step 2: Verify Icon component renders correctly**

The project will use these in later tasks. For now, verify the Vue SFC compiles with no syntax errors by running type-check.

Run: `cd F:/SimpleCar/web_frontend && npx vue-tsc --noEmit src/components/ui/Icon.vue 2>&1 | head -20`
Expected: No errors from Icon.vue.

- [ ] **Step 3: Commit**

```bash
git add web_frontend/src/components/ui/Icon.vue
git commit -m "feat(icon): add battery, record, alert, home, power, vehicle, trash, folder, clock icons"
```

---

### Task 5 (P1): Replace emoji with Icon component in DashboardView

**Files:**
- Modify: `web_frontend/src/views/DashboardView.vue`

- [ ] **Step 1: Import Icon component**

In `<script setup>`, add `Icon` to the import from `../components/ui`:

```ts
import { Card, Badge, Button, Icon } from '../components/ui'
```

- [ ] **Step 2: Replace stat card emoji with Icon components**

The `stats` computed has emoji strings: `🎥`, `⬆️`, `🚗`, `🔋`. Replace with icon `name` strings:

```ts
const stats = computed(() => [
  {
    icon: 'gimbal',   // was '🎥'
    label: '云台状态',
    value: hardware.gimbal.enabled ? '运行中' : '已停止',
    badge: hardware.gimbal.enabled ? '在线' : '离线',
    badgeVariant: hardware.gimbal.enabled ? 'success' : 'default',
    color: 'purple'
  },
  {
    icon: 'lift',     // was '⬆️'
    label: '升降平台',
    value: hardware.lift.position_mm.toFixed(0) + ' mm',
    badge: hardware.lift.enabled ? '运行' : '停止',
    badgeVariant: hardware.lift.enabled ? 'success' : 'default',
    color: 'blue'
  },
  {
    icon: 'vehicle',  // was '🚗'
    label: '底盘速度',
    value: hardware.chassis.speed.toFixed(2) + ' m/s',
    meta: '档位: ' + hardware.chassis.gear,
    color: 'green'
  },
  {
    icon: 'battery',  // was '🔋'
    label: '电池电量',
    value: hardware.chassis.battery_soc.toFixed(0) + '%',
    meta: hardware.chassis.battery_voltage.toFixed(1) + 'V',
    color: 'orange'
  }
])
```

- [ ] **Step 3: Update template to render Icon component**

Replace `<span class="stat-icon">{{ stat.icon }}</span>` (line 13) with:

```html
<Icon :name="stat.icon" size="lg" />
```

- [ ] **Step 4: Replace empty-state emoji**

Line 179: `📝` emoji inside `.empty-icon` div → replace with an Icon:

```html
<div class="empty-icon"><Icon name="terminal" size="lg" /></div>
```

- [ ] **Step 5: Remove emoji-specific font-size styling**

The `.stat-icon` class (line 376) sets `font-size: 24px` which was for emoji text. The Icon component handles its own sizing via the `size` prop, so this rule can remain as-is (it won't affect SVG children). No change needed.

- [ ] **Step 6: Commit**

```bash
git add web_frontend/src/views/DashboardView.vue
git commit -m "refactor(dashboard): replace emoji with Icon components"
```

---

### Task 6 (P1): Remove glow/text-shadow effects from LiftView and LogsView

**Files:**
- Modify: `web_frontend/src/views/LiftView.vue`
- Modify: `web_frontend/src/views/LogsView.vue`

- [ ] **Step 1: Remove text-shadow from LiftView**

Line 664 — inside `.readout-value`:
```css
/* Before */
  text-shadow: 0 0 20px rgba(16, 185, 129, 0.3);
/* After — delete the line entirely */
```

Line 669 — inside `.readout-value.negative`:
```css
/* Before */
  text-shadow: 0 0 20px rgba(59, 130, 246, 0.3);
/* After — delete the line entirely */
```

- [ ] **Step 2: Remove glow box-shadow from LiftView progress fill**

Line 689 — inside `.progress-fill`:
```css
/* Before */
  box-shadow: 0 0 15px rgba(16, 185, 129, 0.4);
/* After — delete the line entirely */
```

- [ ] **Step 3: Remove glow box-shadow from LiftView button hovers**

Multiple locations with `box-shadow: 0 4px 12px rgba(...)` or `0 6px 20px rgba(...)`. These are decorative glows on hover states. Remove:

Line 334: `.btn-enable:hover:not(:disabled)` → delete `box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);`
Line 345: `.btn-disable:hover:not(:disabled)` → delete `box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);`
Line 356: `.btn-stop:hover:not(:disabled)` → delete `box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);`
Line 649: `.readout-item:hover` → delete `box-shadow: 0 2px 8px rgba(16, 185, 129, 0.2);`
Line 750: `.btn-primary` → delete `box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);`
Line 756: `.btn-primary:hover` → delete `box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);`
Line 783: `.btn-preset:hover` → delete `box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);`
Line 813: `.btn-home:hover` → delete `box-shadow: 0 4px 12px rgba(245, 158, 11, 0.2);`
Lines 839, 850, 863: `.btn-up:hover`, `.btn-down:hover`, `.btn-stop:hover` → delete each `box-shadow: 0 4px 12px rgba(...);`

- [ ] **Step 4: Remove glow box-shadows from LogsView**

Lines 905 and 910 — the `.btn-flush` active/recording states:
```css
/* Before — delete both */
  box-shadow: 0 0 8px rgba(239, 68, 68, 0.5);
  box-shadow: 0 0 8px rgba(245, 158, 11, 0.5);
```

- [ ] **Step 5: Commit**

```bash
git add web_frontend/src/views/LiftView.vue web_frontend/src/views/LogsView.vue
git commit -m "fix(design): remove all glow and text-shadow effects per Claude brand philosophy"
```

---

### Task 7 (P1): Refactor ChassisView to use shared UI components

**Files:**
- Modify: `web_frontend/src/views/ChassisView.vue`

- [ ] **Step 1: Add imports and update page title**

In `<script setup>`, add `Card, Button, Badge` imports:

```ts
import { Card, Button, Badge } from '../components/ui'
```

The `<script>` tag currently lacks `lang="ts"` — add it:

```html
<script setup lang="ts">
```

Replace the existing `<h1 class="page-title">底盘控制</h1>` with the unified Apple-style header:

```html
<div class="page-header">
  <p class="eyebrow">CHASSIS</p>
  <h1 class="page-title">底盘控制</h1>
  <p class="page-subtitle">实时控制车辆运动状态</p>
</div>
```

Remove the `.page-title::before` pseudo-element from CSS (lines 223-233) since the unified style doesn't use the decorative vertical bar.

- [ ] **Step 2: Convert direction pad emoji to SVG arrows**

Replace the d-pad emoji arrows (`▲`, `◀`, `▶`, `▼`, `■`) with actual Unicode arrow symbols that render consistently:

```
▲ → ↑  (U+2191)
◀ → ←  (U+2190)  
▶ → →  (U+2192)
▼ → ↓  (U+2193)
■ → ■  (keep, it's fine as a stop symbol)
```

Wait — these are actually Unicode geometric shapes, not emoji. `▲` `◀` `▶` `▼` are in the Geometric Shapes block (U+25B2-U+25BC). Let's keep them as they're clean monochrome symbols, but mark them up with a class for proper styling.

Actually, the review specifically calls out emoji. Let me re-read... The review mentions `🎥 🚗 🔋 📝 ⬆️ ▶️ ⏹️ ⏺️ 💀` — these are actual emoji. The ChassisView uses `▲ ◀ ▶ ▼ ■` which are Unicode geometric shapes, not emoji. These render consistently across platforms and are appropriate for directional controls. Keep them.

- [ ] **Step 3: Replace speed preset buttons with Button component**

Replace the `.preset-row` block (lines 112-117):

```html
<div class="preset-row">
  <Button variant="secondary" size="sm" @click="setSpeed(0.1)">低速</Button>
  <Button variant="secondary" size="sm" @click="setSpeed(0.5)">中速</Button>
  <Button variant="secondary" size="sm" @click="setSpeed(1.0)">高速</Button>
  <Button variant="secondary" size="sm" @click="setSpeed(2.0)">极速</Button>
</div>
```

Replace steering preset buttons (lines 120-124):

```html
<Button variant="secondary" size="sm" @click="setSteering(-30)">-30°</Button>
<Button variant="secondary" size="sm" @click="setSteering(-15)">-15°</Button>
<Button variant="secondary" size="sm" @click="setSteering(0)">0°</Button>
<Button variant="secondary" size="sm" @click="setSteering(15)">+15°</Button>
<Button variant="secondary" size="sm" @click="setSteering(30)">+30°</Button>
```

- [ ] **Step 4: Replace reset odometry button**

Line 33: `<button class="btn-text" @click="resetOdometry">重置</button>` → 

```html
<Button variant="ghost" size="sm" @click="resetOdometry">重置</Button>
```

- [ ] **Step 5: Update CSS — replace hardcoded spacing with design tokens**

Replace `gap: 20px` → `gap: var(--space-5)` (line 238, `.control-grid`)
Replace `gap: 8px` → `gap: var(--space-2)` (line 276, `.status-grid`)
Replace `gap: 10px` → `gap: var(--space-2)` (lines 354, 361 in d-pad)
Replace `margin-bottom: 24px` → `margin-bottom: var(--space-6)` (line 219, `.page-title`)
Replace `margin-bottom: 20px` → `margin-bottom: var(--space-5)` (lines 401, 434, `.control-group`)

Replace `border-radius: 10px` → `border-radius: var(--radius-lg)` (line 289, `.status-item`)
Replace `border-radius: 12px` → `border-radius: var(--radius-lg)` (line 369, `.dpad-btn`)

- [ ] **Step 6: Remove custom button CSS classes that are now handled by Button component**

Remove these now-unused CSS blocks: `.btn-preset`, `.btn-steer`, `.btn-text`.

- [ ] **Step 7: Update remaining CSS to remove glow effects**

Line 386: Remove `box-shadow: 0 4px 12px rgba(217, 119, 87, 0.2);` from `.dpad-btn.active`
Line 397: Remove `box-shadow: 0 4px 12px rgba(217, 119, 87, 0.2);` from `.dpad-btn.stop:hover`

- [ ] **Step 8: Update mobile responsive styles to match**

In the `@media (max-width: 768px)` block, update the button overrides since `.btn-preset` and `.btn-steer` CSS is gone. The Button component handles its own responsive sizing. Remove the mobile `.btn-preset` and `.btn-steer` overrides.

- [ ] **Step 9: Commit**

```bash
git add web_frontend/src/views/ChassisView.vue
git commit -m "refactor(chassis): use shared UI components and design tokens"
```

---

### Task 8 (P1): Refactor LiftView to use shared UI components

**Files:**
- Modify: `web_frontend/src/views/LiftView.vue`

- [ ] **Step 1: Add imports and update page title**

In `<script setup>`, add imports:

```ts
import { Card, Button, Badge, Icon } from '../components/ui'
```

Change `<script setup>` to `<script setup lang="ts">`.

Replace the page title with the unified header:

```html
<div class="page-header">
  <p class="eyebrow">LIFT</p>
  <h1 class="page-title">升降控制</h1>
  <p class="page-subtitle">控制升降平台位置与速度</p>
</div>
```

Remove `.page-title::before` pseudo-element from CSS.

- [ ] **Step 2: Replace action bar buttons with Button component**

Replace lines 9-15 (the entire `.action-group` block):

```html
<div class="action-group">
  <span class="action-label">驱动器控制</span>
  <Button variant="primary" size="sm" @click="enableLift" :disabled="hardware.lift.enabled">
    使能
  </Button>
  <Button variant="secondary" size="sm" @click="disableLift" :disabled="!hardware.lift.enabled">
    失能
  </Button>
  <Button variant="danger" size="sm" @click="stopMove">停止</Button>
</div>
```

- [ ] **Step 3: Replace manual control emoji arrows**

Replace `▲` and `▼` with `↑` and `↓` (consistent with ChassisView), or use Icon components.

```html
<button class="btn-manual-compact btn-up" ...>↑</button>
<button class="btn-manual-compact btn-down" ...>↓</button>
```

- [ ] **Step 4: Replace status indicator with Badge component**

Line 31-33:
```html
<Badge :variant="hardware.lift.enabled ? 'success' : 'danger'" dot>
  {{ hardware.lift.enabled ? '已使能' : '已失能' }}
</Badge>
```

- [ ] **Step 5: Replace "移动到目标位置" button**

Line 97: `<button class="btn-primary" @click="moveToPosition">移动到目标位置</button>` →

```html
<Button variant="primary" block @click="moveToPosition">移动到目标位置</Button>
```

- [ ] **Step 6: Replace preset buttons**

The `.preset-list` uses custom `.btn-preset` styled buttons. These are list items with name+value, so Card or custom styles are fine. Replace with `Button variant="secondary" block`:

```html
<Button 
  v-for="preset in presets" 
  :key="preset.value"
  variant="secondary"
  block
  @click="moveToPreset(preset.value)"
>
  <span>{{ preset.name }}</span>
  <span class="preset-value">{{ preset.value }}mm</span>
</Button>
```

- [ ] **Step 7: Replace home button**

Line 118: `<button class="btn-home" @click="goHome">归零 (Home)</button>` →

```html
<Button variant="ghost" block @click="goHome">
  <Icon name="home" size="sm" />
  归零 (Home)
</Button>
```

- [ ] **Step 8: Update CSS — remove custom button classes, replace hardcoded spacing**

Remove these CSS blocks: `.btn-action`, `.btn-enable`, `.btn-disable`, `.btn-stop`, `.btn-primary`, `.btn-preset`, `.btn-home`, `.btn-secondary`, `.btn-manual`, `.btn-up`, `.btn-down`, `.action-row .btn-secondary`.

Replace hardcoded spacing:
- `gap: 20px` → `gap: var(--space-5)` (`.control-grid`)
- `gap: 12px` → `gap: var(--space-3)` (`.readout`)
- `gap: 10px` → `gap: var(--space-2)` (`.preset-list`)
- `margin-bottom: 20px` → `margin-bottom: var(--space-5)` (`.control-group`)
- `margin-bottom: 24px` → `margin-bottom: var(--space-6)` (`.page-title`)

- [ ] **Step 9: Update mobile responsive styles**

Remove mobile overrides for deleted CSS classes. Keep only layout adjustments.

- [ ] **Step 10: Commit**

```bash
git add web_frontend/src/views/LiftView.vue
git commit -m "refactor(lift): use shared UI components and design tokens"
```

---

### Task 9 (P2): Unify page title styles across all views

**Files:**
- Modify: `web_frontend/src/views/ChassisView.vue` (already done in Task 7)
- Modify: `web_frontend/src/views/LiftView.vue` (already done in Task 8)
- Modify: `web_frontend/src/views/GimbalView.vue`

GimbalView already has the best Apple-style header (`eyebrow` + `h1`). ChassisView and LiftView were updated in Tasks 7 and 8. This task ensures GimbalView's header matches the exact same structure.

- [ ] **Step 1: Verify GimbalView header**

GimbalView already uses:
```html
<section class="page-heading">
  <div>
    <p class="eyebrow">Gimbal</p>
    <h1>云台控制</h1>
  </div>
  ...
</section>
```

It's missing the subtitle `<p class="page-subtitle">`. The h1 has `font-size: 32px` but the unified standard is 34px (DashboardView) — or more precisely, `var(--text-3xl)` which is 34px. Add a subtitle and use `var(--text-3xl)`:

```html
<section class="page-heading">
  <div>
    <p class="eyebrow">GIMBAL</p>
    <h1>云台控制</h1>
    <p class="page-subtitle">三轴姿态控制与预设位置</p>
  </div>
  ...
</section>
```

Update h1 CSS: `font-size: 32px; font-weight: 750;` → `font-size: var(--text-3xl); font-weight: var(--weight-bold);`

Add `.page-subtitle` CSS (match DashboardView):
```css
.page-subtitle {
  font-size: 17px;
  color: var(--text-tertiary);
  font-family: var(--font-family);
  margin: var(--space-1) 0 0;
  font-weight: var(--weight-normal);
}
```

Also update the `.eyebrow` to be consistent: `text-transform: uppercase; letter-spacing: 0.08em;` (GimbalView already has these, good).

- [ ] **Step 2: Add page-subtitle styles to a shared location**

To avoid duplicating `.page-header`, `.page-title`, `.page-subtitle`, `.eyebrow` in 4 views, extract them to `mixins-v2.scss` as a `@mixin`:

```scss
@mixin page-heading {
  .page-header {
    margin-bottom: var(--space-2);
  }
  .page-title {
    font-size: var(--text-3xl);
    font-family: var(--font-heading);
    font-weight: var(--weight-bold);
    color: var(--text-primary);
    letter-spacing: -0.02em;
    margin: 0;
  }
  .page-subtitle {
    font-size: 17px;
    color: var(--text-tertiary);
    font-family: var(--font-family);
    margin: var(--space-1) 0 0;
    font-weight: var(--weight-normal);
  }
  .eyebrow {
    margin: 0 0 var(--space-1);
    color: var(--text-tertiary);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
}
```

Then in each view: `@include page-heading;`

But this is a bigger refactor that touches all 4 views. The incremental approach (each view has its own scoped styles) is fine for now. Skip the mixin extraction — just ensure ALL 4 views use the same header structure and values.

- [ ] **Step 3: Apply to SensorView and SequenceManageView**

These two views have their own unique headers (mode badge + node count for SensorView, brand header for SequenceManageView). They are not "page title" views in the same sense. Skip them — their headers serve different purposes.

- [ ] **Step 4: Commit**

```bash
git add web_frontend/src/views/GimbalView.vue
git commit -m "refactor(ui): unify page heading styles — add subtitle to GimbalView"
```

---

### Task 10 (P2): Unify button color semantics

**Files:**
- Modify: `web_frontend/src/views/LiftView.vue`

The key semantic issue: LiftView's enable button uses `--success` (green), disable uses `--warning` (orange). Per the design review rules, enable/disable should use `--accent` (primary action) and `--bg-tertiary`+`--text-secondary` (neutral action). The stop button stays red (`variant="danger"`).

- [ ] **Step 1: Update enable/disable button variants in LiftView**

Enable button: `variant="primary"` (accent/orange) — already set in Task 8.
Disable button: `variant="secondary"` (neutral white with border) — already set in Task 8.

Task 8 already applied the correct variants. No additional changes needed for LiftView.

- [ ] **Step 2: Update "移动到目标位置" button**

This was already changed to `variant="primary"` in Task 8. Correct.

- [ ] **Step 3: Verify color semantics across all views**

Run a quick audit:
- GimbalView: enable=secondary, disable=secondary, stop=danger — Correct (all Button variants)
- ChassisView: movement d-pad buttons — custom directional controls, not semantic buttons. Fine.
- SensorView: start=green custom (.btn-primary), stop=danger — Will be refactored later (P3). For now, acceptable.
- DashboardView: uses shared Button components correctly.

- [ ] **Step 4: Commit**

```bash
git add web_frontend/src/views/LiftView.vue
git commit -m "fix(ui): unify button color semantics — enable=accent, disable=secondary"
```

---

### Task 11 (P2): Replace remaining emoji in SensorView and SequenceManageView

**Files:**
- Modify: `web_frontend/src/views/SensorView.vue`
- Modify: `web_frontend/src/views/SequenceManageView.vue`

These two views have extensive emoji usage. Given their complexity, do a targeted sweep of the most visible emoji only.

- [ ] **Step 1: SensorView header emoji**

Replace:
- `▶️` (start) with `<Icon name="play" size="sm" />`
- `⏹️` (stop) with `<Icon name="stop" size="sm" />`  
- `⏺️` (record) with `<Icon name="record" size="sm" />`
- `🌐` (ROS node) with `<Icon name="sensors" size="sm" />`
- `📡` (topics) with `<Icon name="sensors" size="sm" />`
- `⏱️` (duration) with `<Icon name="clock" size="sm" />`

Import Icon in SensorView's script.

- [ ] **Step 2: SequenceManageView header emoji**

Replace:
- `🎬` (brand icon) with `<Icon name="sequence" size="lg" />`
- `📂` (empty folder) with `<Icon name="folder" size="lg" />`
- `📋` (sequence card) with `<Icon name="sequence" size="md" />`
- `▶` / `⏹` (run/stop) with `<Icon name="play" size="sm" />` / `<Icon name="stop" size="sm" />`
- `💾` (file size) — use `<Icon name="folder" size="sm" />` or just remove the emoji and keep text

Import Icon in SequenceManageView's script.

- [ ] **Step 3: Add Icon import to SensorView**

SensorView currently uses `<script setup>` (no lang="ts"). Add the import:

```ts
import { Icon } from '../components/ui'
```

- [ ] **Step 4: Add Icon import to SequenceManageView**

Same pattern — ensure Icon is imported from `../components/ui`.

- [ ] **Step 5: Verify no compilation errors**

Run: `cd F:/SimpleCar/web_frontend && npm run type-check 2>&1 | tail -20`
Expected: No NEW errors (may show pre-existing warnings).

- [ ] **Step 6: Commit**

```bash
git add web_frontend/src/views/SensorView.vue web_frontend/src/views/SequenceManageView.vue
git commit -m "refactor(ui): replace emoji with Icon components in SensorView and SequenceManageView"
```

---

### Task 12 (P2): Final verification — type check and dev server smoke test

**Files:** None (verification only)

- [ ] **Step 1: Run TypeScript type check**

```bash
cd F:/SimpleCar/web_frontend && npm run type-check
```
Expected: No new errors introduced.

- [ ] **Step 2: Run Vite build**

```bash
cd F:/SimpleCar/web_frontend && npm run build
```
Expected: Build succeeds with no errors.

- [ ] **Step 3: Audit for any remaining hardcoded spacing**

```bash
grep -rn "gap: [0-9]*px\|padding: [0-9]*px\|margin: [0-9]*px" F:/SimpleCar/web_frontend/src/views/ | grep -v "node_modules"
```
Expected: Some remaining (mobile breakpoints, edge cases). These are acceptable — not all need migration.

- [ ] **Step 4: Final commit (if any cleanup needed)**

```bash
git add web_frontend/
git commit -m "chore: final design system verification and cleanup"
```

---

## Implementation Order

```
P0 (parallel):  Task 1 ──┬── Task 3
                         └── Task 2

P1 (sequential, depends on P0):
  Task 4 → Task 5 → Task 6 → Task 7 → Task 8

P2 (depends on P1):
  Task 9 → Task 10 → Task 11 → Task 12
```

**Parallel opportunities:** Tasks 1, 2, and 3 can run in parallel (different files). Tasks 4, 5, 6 can also run in parallel (different files, no dependencies between them). Tasks 7 and 8 are independent of each other but both depend on Task 4 (Icon component needs new icons first).
