# SimpleCar Frontend Design Spec

## Locked Direction

- Skill: Serif Editorial Console
- Archetype: `control-room`
- Color style: `cool`
- Density: `standard`
- Dark mode: enabled, using the Cool preset from `dark-tokens.md`
- Framework: Vue 3 + Vite

## Typography

SimpleCar is an operations console, so the interface uses sans and mono only.

- Sans: navigation, buttons, tabs, labels, forms, page copy
- Mono: telemetry values, status values, timestamps, logs
- Serif: not used in control regions

The type scale is presentation-oriented:

- `--text-xs`: 13px
- `--text-sm`: 15px
- `--text-base`: 17px
- `--text-lg`: 22px
- `--text-xl`: 29px
- `--text-2xl`: 38px
- `--text-3xl`: 50px

Hard-coded microcopy below 13px is avoided so projector and printed output remain readable.

## Layout

The console uses `standard` density instead of the default compact control-room density because this project is frequently reviewed on screen and in printed materials.

- Grid gap: 24px
- Card padding: 24px
- Section gap: 48px
- Page max width: 1360px
- Top bar: 58px
- Status bar: 44px

## Color And Surfaces

The light theme uses slate-backed cool surfaces:

- Background: `#edf1f4`
- Panel: `#fcfdfe`
- Accent: `#6b7d8f`
- Text: `#0f172a`

The page background uses a control-room grid texture:

- Minor grid: 26px
- Major grid: 104px, 2px line width
- Light grid color: low-saturation pale blue-gray
- Grid layers sit above the radial light so the pattern is visible across the full canvas

All cards and panels keep visible borders. Shadows are secondary and use warm brown in light mode, pure black in dark mode.
