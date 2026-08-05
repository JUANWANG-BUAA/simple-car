# SimpleCar Frontend Design Spec

## Locked Direction

- Style: **Ink + Serif Editorial** — adapted from `serif-editorial-console`
  (control-room page grammar: summary strip / system cards / event log) with a
  user-requested serif display tier. Print-inspired near-monochrome neutrals,
  subdued charcoal-blue accent, thin 1px borders, soft rounded corners,
  near-flat shadows, subtle paper atmosphere, blue-black dark mode.
- Density: `standard` (classroom projection tuned)
- Dark mode: enabled, ink blue-black palette (`#0f1419` — never pure black)
- Framework: Vue 3 + Vite
- Token source of truth: `src/styles/design-system.scss`
- `data-theme-style="ink"` on `<html>` (set in `index.html` FOUC script and
  `utils/theme.ts`)

## Color And Surfaces

Ink neutrals with a charcoal-blue accent. Two of the surface tokens are
semi-transparent (`--surface-card` 92%, `--surface-soft` 64%) so the paper
atmosphere breathes through; all other surfaces stay opaque for contrast.

Light theme:

- Background: `#f4f6f8` (soft slate-tinted off-white — glare-reduced)
- Panel / card: `#fdfdfd` (near-white, never `#ffffff`), soft panel `#eef1f4`
- Text: `#1a1a1a`, soft `#4d4d4d`, faint `#757575`
- Line: `#e3e7ec`, strong `#cfd5dd`
- Accent: `#36454f` (strong `#2b3941`, active `#232f36`, soft 10% tint)

Dark theme:

- Background: `#0f1419` (ink blue-black)
- Panel: `#161d24`, elevated / soft `#1c252e`
- Text: `#e8e8e8`, soft `#a9b4bd`, faint `#6f7c87`
- Line: `#26323c`, strong `#34424e`
- Accent: `#8899a6` (strong `#a5b3bf`, active `#bcc8d2`, soft 14% tint)

Semantic signal colors are desaturated and keep their existing token names
(`--signal-green/amber/red` family, `--success`, `--warning`, `--danger`).
Per-axis tokens (`--accent-blue`, `--accent-green`) are kept for the Gimbal
three-axis color coding, also desaturated. ANSI log tokens keep the magenta /
cyan family (log evidence, not accent).

## Texture, Borders, Shadows

- The page background is a paper atmosphere: a 26px grid (opacity 0.018,
  felt-not-seen) plus a top-right accent radial (6%). Dark mode keeps dark
  grid lines (never inverted) and lets the radial fade further.
- Cards and panels use thin 1px borders (`--line`); hover strengthens the
  border (`--line-strong`).
- Shadow policy: near-flat, cool-neutral tint. Card default shadow
  (`0 1px 2px rgba(24,28,33,0.05)`); hover/overlay shadow
  (`0 4px 14px rgba(24,28,33,0.10)`) for hover states, popovers, toasts and
  drawers. Dark mode shadows deepen (`rgba(0,0,0,0.4–0.5)`).
- Buttons lift on hover (`translateY(-1px)` + shadow) and press on active
  (`translateY(1px) scale(0.975)`) — three-state system with the paper
  highlight inset (`inset 0 1px 0` white line).

## Radius Scale

- `--radius-xs`: 8px
- `--radius-sm`: 12px
- `--radius`: 16px
- `--radius-full`: 9999px (pills, dots)

Hard-coded 4/6/7px radii are migrated to this scale.

## Typography

Three roles, strictly separated (per `serif-editorial-console` discipline):

- Sans controls: navigation, buttons, tabs, filters, form controls, dense
  table rows (`Instrument Sans` + `Noto Sans SC`)
- Serif displays: page titles (`h1`), brand mark, summary stat numbers —
  display tier ≥22px, weight 400, `font-variant-numeric: lining-nums`
  (`Instrument Serif` + `Noto Serif SC`)
- Mono proves: telemetry values, status values, timestamps, logs
  (`JetBrains Mono`)

Serif is never used in nav, buttons, tabs, dense table rows, or control
labels. Panel-internal `h2` section titles (17px) stay sans.

The type scale is presentation-oriented:

- `--text-xs`: 13px
- `--text-sm`: 15px
- `--text-base`: 17px
- `--text-lg`: 22px
- `--text-xl`: 29px
- `--text-2xl`: 38px
- `--text-3xl`: 50px

Hard-coded microcopy below 13px is avoided so projector and printed output
remain readable.

## Layout

Unchanged skeleton — only the visual layer was refreshed.

- Grid gap: 24px
- Card padding: 24px
- Section gap: 48px
- Page max width: 1360px
- Top bar: 58px
- Status bar: 44px

## Compatibility

The ~50-alias backwards-compat token layer (`--bg-primary`, `--text-primary`,
`--radius-md`, `--shadow-card`, …) is preserved; aliases point at the new
values so existing components pick up the ink palette without per-file
renames. `--font-heading` now resolves to `--serif` (previously `--sans`);
`--font-mono` stays `--mono`.
