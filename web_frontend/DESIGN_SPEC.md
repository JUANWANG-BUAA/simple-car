# SimpleCar Apple Design Language v2.0

## 设计哲学

**"白色即产品，留白即说服力"**

SimpleCar 控制台不是消费 App——它是一台工业设备的操作面板。
Apple 设计语言在这里意味着：极致的克制、绝对的秩序、让信息自己说话。
界面不是被"设计"出来的，是被"约束"出来的。

## 核心原则

### 1. 黑白几何 (Monochrome Geometric)
- 底色：纯白 `#ffffff`，浅灰 `#f5f5f7`
- 文本：黑 `#1d1d1f`，深灰 `#6e6e73`，浅灰 `#a1a1a6`
- 线条：`0.5px solid rgba(0,0,0,0.08)` — 几乎不可见但存在
- 颜色只出现在：
  - 选中态/激活态（accent blue `#007aff`）
  - 急停按钮（red `#ff3b30`）
  - 状态指示器（green/orange/red 圆点）
- **没有**：渐变填充、彩色背景、装饰性颜色

### 2. 空间呼吸 (Breathing Space)
- 内容区 padding：`24px`（当前 `16px` → 改）
- 卡片间距：`20px`（当前 `12px` → 改）
- 节间距：`48px`
- 页面最大宽度：`1020px`（当前 `1200px` → 改，更紧凑更聚焦）
- 任何两个相邻元素之间至少 `8px`

### 3. 字体层级 (Typography Hierarchy)
- 全局字体栈：`-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- 只用一个字体族，靠 weight 和 size 区分层级
- Title: 28px / 700（页面标题）
- Section: 20px / 600（区域标题）  
- Body: 14px / 400（正文/标签）
- Caption: 12px / 500（辅助信息）
- Mono: 13px / 500 "SF Mono"（数值显示）
- 行高：1.4（标题），1.5（正文）
- 禁止使用：300/light/ultralight weight

### 4. 卡片系统 (Card System)
- 白色卡片：`background: #fff`，无 border
- 极浅阴影：`box-shadow: 0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.06)`
- 圆角：`16px`（统一，当前混用多个圆角值）
- 卡片内 padding：`24px`
- Hover 态：阴影微微加深 + `translateY(-1px)`，禁止颜色变化
- 一张卡片传达一个信息

### 5. 图标系统 (Icon System)
- 全部改为单色线条风格（SF Symbols 风格）
- 统一 stroke-width: `1.5px`
- 默认颜色：`#6e6e73`（text-tertiary）
- 激活颜色：`#007aff`（accent）
- 尺寸：16px（内联）/ 20px（导航）/ 24px（操作按钮）
- 去掉所有填充色、多色图标

### 6. 交互与动画
- Hover: `200ms ease-out` 阴影变化
- 页面切换: `250ms ease-out`，只做 opacity + translateY(4px)
- 选中态: 蓝色左边框（4px）+ 背景变为 accent-subtle
- 按钮点击: `transform: scale(0.97)` + `150ms`
- 禁止：弹跳、旋转、过度动画
- **不做** Liquid Glass 效果（backdrop-filter blur / saturate）
- **不做** 彩色阴影、发光效果

### 7. 导航栏 (Top Bar)
- 高度：`52px`（当前 `56px` → 改）
- 纯白背景 + `0.5px` 底部边框
- 左侧：品牌名称 "SimpleCar"（17px / 700，黑色）
- 中间：导航链接（14px / 500，灰色 → 蓝色激活态）
- 右侧：急停按钮（唯一红色）
- **去掉** backdrop-filter blur 液态玻璃效果
- **去掉** 品牌图标（logo mark），只留文字

### 8. 状态栏 (Status Bar)
- 高度：`40px`（当前 `44px` → 改）
- 纯白背景 + `0.5px` 顶部边框
- 信息项之间用 `·` 分隔（而不是彩色标签）
- 电池：simple 进度条，绿色/橙色/红色
- 连接状态：绿色圆点 + "已连接" / 红色圆点 + "未连接"

### 9. 控件系统
- 输入框：白色背景 + `1px solid rgba(0,0,0,0.12)` + `8px` 圆角
- 按钮：统一圆角 `10px`
  - 主按钮：蓝底白字 `#007aff`，高度 40px
  - 次按钮：白底灰字 + 0.5px 灰边框
  - 危险按钮：红底白字 `#ff3b30`
- 滑块：蓝色轨道 + 白色 thumb（带 0.5px 灰边）
- 所有可交互元素最小 `40px` 点击区域

### 10. 移动端
- 断点：`768px`（平板以下）
- 导航改为底部 tab bar（白色 + 顶部 0.5px 灰线）
- 卡片 padding 缩至 `16px`
- 页面无水平滚动
- 急停按钮固定右下角（`position: fixed`）

## 与当前设计的差异清单

| 改动项 | 当前 | 目标 |
|--------|------|------|
| 液态玻璃效果 | `backdrop-filter blur` everywhere | 移除，纯白色 |
| 彩色 accent 使用 | 大量散布 | 仅交互态 |
| 卡片阴影 | `0 12px 36px` | `0 1px 3px` |
| 导航栏高度 | 56px | 52px |
| 内容区 padding | 16px | 24px |
| 页面最大宽度 | 1200px | 1020px |
| 品牌区 | 图标 + 文字 | 仅文字 |
| 圆角系统 | 多值混用 | 统一 16px（卡片）/ 10px（按钮）/ 8px（输入） |
| 图标 | 彩色 SVG | 单色线条 stroke-1.5 |
| 颜色策略 | 多色 accent | 仅蓝/红/绿三点 |
| 动画 | ease-out 混用 | 统一 200ms/250ms ease-out |
| 状态栏项目分隔 | 彩色标签 | 文字 + `·` 分隔 |
