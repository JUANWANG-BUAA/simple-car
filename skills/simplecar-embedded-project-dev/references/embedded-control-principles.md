# Embedded Control Principles

Use this reference when designing or reviewing embedded or industrial-control software similar to `SimpleCar`.

## 1. Separate Control Flow from State Flow

Do not model the system as "send command and assume success."

- Control flow: user or automation command -> service layer -> device module -> physical interface
- State flow: hardware or process state -> aggregator -> broadcast or API -> UI or automation consumer

If these are mixed together, the UI becomes optimistic and untrustworthy.

## 2. Make Simulation a First-Class Runtime Mode

Simulation should be the default developer entrypoint, not a test-only patch.

- Let development machines run without hardware.
- Share service and API layers between simulation and real modes.
- Keep validation meaningful in simulation so tests can run on ordinary machines.

## 3. Define Runtime Modes Explicitly

Use explicit operating modes such as:

- simulation
- auto
- strict real-hardware mode

Runtime mode should answer:

- when fallback is allowed,
- when real hardware is mandatory,
- when missing auth or environment must fail startup.

## 4. Build Device Modules Before the Global Manager

For each device class, establish:

- init
- basic control
- state query
- stop/close
- enable/disable or equivalent
- simulation fallback

Only then add a system-level manager to unify orchestration and state snapshots.

## 5. Keep the Frontend Behind the Backend

The frontend should never own:

- hardware policy
- auth policy
- safety policy
- deployment policy

Frontend responsibilities are operator workflow, visibility, and fast feedback.

## 6. Choose Stable Control Strategies Before Optimal Ones

For mixed actuators with inconsistent feedback models:

- prefer a stable, explainable coordinator first,
- then upgrade to tighter control once the feedback path is trustworthy.

Do not rush into closed-loop coordination across subsystems that cannot yet support it coherently.

## 7. Validate in Layers

Minimum validation surfaces:

1. device behavior
2. service and orchestration behavior
3. API and WebSocket behavior
4. deployment and operator workflow

## 8. Distinguish Current-State Docs from Historical Reports

For long-lived projects, keep two classes of documents:

- current-state docs used for operation and onboarding
- historical snapshots used for evidence and retrospectives

Without this split, old reports will mislead future maintainers.
