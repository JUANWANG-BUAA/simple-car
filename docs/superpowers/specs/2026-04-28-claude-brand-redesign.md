# SimpleCar Frontend Redesign: Anthropic Claude Brand

**Date:** 2026-04-28
**Status:** Approved
**Scope:** Full frontend visual redesign — color, typography, components, spacing, animation

---

## Goal

Replace the current Apple HIG monochrome design language with Anthropic's official Claude brand identity. The vehicle control console must retain full functional utility — this is a brand skin change, not an interaction model change.

## Color System

All design tokens in `design-system.scss` replaced:

| Token | Current (Apple) | New (Claude) |
|-------|-----------------|--------------|
| `--bg-primary` | `#ffffff` | `#ffffff` (unchanged — cards float on cream) |
| `--bg-secondary` | `#f5f5f7` | `#faf9f5` |
| `--bg-tertiary` | `#f0f0f2` | `#f3f1eb` |
| `--text-primary` | `#1d1d1f` | `#141413` |
| `--text-secondary` | `#3c3c43` | `#2d2d2b` |
| `--text-tertiary` | `#6e6e73` | `#b0aea5` |
| `--text-quaternary` | `#a1a1a6` | `#c5c3bb` |
| `--accent` | `#007aff` | `#d97757` |
| `--accent-hover` | `#0a84ff` | `#e08a6d` |
| `--accent-active` | `#006bd6` | `#c56a4a` |
| `--accent-subtle` | `rgba(0,122,255,0.08)` | `rgba(217,119,87,0.08)` |
| `--success` | `#34c759` | `#788c5d` |
| `--warning` | `#ff9500` | `#d97757` |
| `--danger` | `#ff3b30` | `#d93737` |
| `--separator` | `rgba(0,0,0,0.08)` | `#e8e6dc` |
| `--separator-strong` | `rgba(0,0,0,0.12)` | `#d5d2c8` |

Secondary accent colors (for badge/icon rotation):
- `--accent-blue`: `#6a9bcc`
- `--accent-green`: `#788c5d`

## Typography

| Token | Value |
|-------|-------|
| `--font-family` | `"Lora", Georgia, serif` |
| `--font-heading` | `"Poppins", Arial, sans-serif` |
| `--font-mono` | `"SF Mono", "Cascadia Code", "Consolas", monospace` (unchanged) |

Typography scale unchanged (12px–28px range). Headings use Poppins; body/labels use Lora.

Google Fonts import: `Poppins:wght@400;500;600;700` + `Lora:wght@400;500;600`

## Component Changes

### Card
- Border: `1px solid var(--separator)` replaces `box-shadow`
- Border-radius: `14px` (was `16px`)
- Hover: border darkens to `var(--separator-strong)` + `translateY(-1px)`

### Button
- Primary: `background: var(--accent)` (orange)
- Border-radius: `12px` (was `10px`)
- Secondary: `border: 1px solid var(--separator)`

### Nav
- Active state: `background: var(--accent-subtle)` + `color: var(--accent)` (orange instead of blue)
- Bottom border: `1px solid var(--separator)`

### Badge
- Accent variant: orange subtle background + orange text
- Success variant: green subtle background + `#788c5d` text
- Dot colors follow accent rotation

### Progress bars
- Fill: orange (`var(--accent)`) replaces blue-purple gradient
- Track: `var(--separator)` replaces `rgba(0,0,0,0.06)`

### Icons
- Keep existing single-color line style (already matching)
- Default color: `var(--text-tertiary)`
- Active color: `var(--accent)`

## Dashboard Stat Cards

Icon wrappers lose gradient backgrounds. Replace with flat circles:
- Purple gradient → orange subtle circle `rgba(217,119,87,0.1)`
- Blue gradient → orange subtle circle
- Green gradient → green subtle circle `rgba(120,140,93,0.1)`
- Orange gradient → orange subtle circle

Stat icons (emoji) replaced with SVG icons from the Icon component.

## What Does NOT Change

- Vue component structure and templates (no new components, no removed components)
- Router, stores, WebSocket logic
- All functional behavior, validation, error handling
- Mobile responsive breakpoints
- The `no-gradient`, `no-glass`, `no-glow` rules already in place (Apple v2.0 spec)
- Font size scale (12–28px range kept)
- Layout max-width, nav height, status bar height

## Files Changed

1. `web_frontend/src/styles/design-system.scss` — all CSS custom properties
2. `web_frontend/src/styles/mixins-v2.scss` — card shadow → border, button colors, badge colors
3. `web_frontend/src/styles/global.scss` — body font, link colors
4. `web_frontend/index.html` — Google Fonts link
5. `web_frontend/src/views/DashboardView.vue` — stat card gradients → flat, progress bar colors
6. `web_frontend/src/App.vue` — minor color references
7. All other views — search for hardcoded `#007aff` / `rgba(0,122,255` and replace

## Verification

- `npm run type-check` must pass (zero TS errors)
- `npm run build` must succeed
- Visual review of Dashboard at minimum
- All 8 views: no broken layouts, readable text, correct accent colors
