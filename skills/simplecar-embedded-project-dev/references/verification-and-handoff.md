# Verification and Handoff

Use this reference when finishing work on `SimpleCar` or a similar embedded control platform.

## 1. Minimum Verification Mindset

Do not stop at "the page opens."

At minimum, decide which of these layers changed and verify there:

1. device module behavior
2. service or orchestration behavior
3. API or WebSocket behavior
4. frontend feedback behavior
5. deployment or runtime-boundary behavior

## 2. SimpleCar Verification Commands

Windows or general local validation:

```powershell
python -m pytest tests -q
cd web_frontend
npm.cmd run type-check
npm.cmd run build
```

Linux or Jetson validation usually also needs:

```bash
cd web_backend
python run.py
```

## 3. Deployment Boundary Checks

Before calling deployment "good," confirm:

- runtime mode is intentional,
- auth boundary matches the mode,
- HTTP works,
- main WebSocket works,
- log-stream WebSocket works,
- at least one control path and one state-return path were exercised.

## 4. Operator-Trust Checks

For UI-facing control work, verify that the operator can tell the difference between:

- command sent,
- command rejected,
- backend error,
- timeout,
- disconnected transport.

Silent failure is unacceptable in this class of system.

## 5. Handoff Checklist

A good handoff leaves behind:

- startup entrypoints,
- runtime-mode requirements,
- auth expectations,
- verification commands,
- current high-ROI follow-up items,
- known repo-specific sharp edges.

## 6. Documentation Rule

If you changed runtime boundaries, verification steps, or operator-visible behavior, update current-state docs in the same round. Do not leave current docs behind and expect historical reports to cover for them.
