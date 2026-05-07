---
name: simplecar-embedded-project-dev
description: "Develop, review, extend, or take over Linux embedded or industrial-control software projects like SimpleCar that combine hardware abstraction, simulation fallback, service orchestration, web control planes, deployment boundaries, and verification workflows. Use when the task involves multi-device control platforms using CAN, serial, ROS, or subprocess-managed sensors, especially when you need to separate control flow and state flow, define runtime modes, preserve hardware/service/API/frontend boundaries, or produce practical handoff and deployment guidance."
---

# SimpleCar Embedded Project Dev

Use this skill to continue `SimpleCar` or similar embedded control platforms without collapsing hardware boundaries, simulation strategy, or deployment discipline.

## Workflow
1. Classify the task before editing.
   - Architecture or subsystem design: read `references/embedded-control-principles.md`.
   - Runtime, API, or module changes in `SimpleCar`: read `references/simplecar-runtime-map.md`.
   - Testing, deployment, auth, docs, or handoff work: read `references/verification-and-handoff.md`.
2. Reconstruct the control path and the state path separately before proposing changes.
3. Keep hardware modules narrow, keep frontends behind the backend boundary, and keep simulation and real modes on one mainline.
4. Prefer small, validated changes over broad rewrites. For this class of project, "more advanced" is often lower ROI.
5. Update current-state docs whenever runtime boundaries, verification steps, or operator-visible behavior change.

## Core Rules
- Treat runtime modes as first-class policy, not scattered `if/else` fallback.
- Do not split simulation and real hardware into separate product paths unless the user explicitly wants that tradeoff.
- Keep operator feedback trustworthy: send failures, backend errors, timeouts, and stop semantics must be visible.
- Do not let the frontend own hardware policy, auth policy, or safety policy.
- Preserve the distinction between current-state docs and historical reports.

## For SimpleCar
- Read `SIMPLECAR_DEVELOPMENT_SKILL.md` at repo root for the long-form handoff narrative.
- Use `references/simplecar-runtime-map.md` when locating the current FastAPI, hardware, sequence, sensor, and frontend boundaries.
- Use `references/verification-and-handoff.md` before declaring work complete.

## Deliverables
- For design work: produce boundaries, runtime-mode impact, validation plan, and operator impact.
- For code work: change the smallest stable layer, verify at the affected layer, and sync current-state docs if behavior changed.
- For handoff work: leave a reader with startup entrypoints, runtime requirements, verification commands, and known sharp edges.
