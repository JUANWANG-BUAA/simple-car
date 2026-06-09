"""Application-level hardware mode policy resolution."""

from __future__ import annotations

from dataclasses import dataclass
import os
import platform

HARDWARE_MODE_ENV = "SIMPLECAR_HARDWARE_MODE"
HARDWARE_MODE_SIMULATION = "simulation"
HARDWARE_MODE_AUTO = "auto"
HARDWARE_MODE_REAL_STRICT = "real-strict"
_VALID_MODES = {
    HARDWARE_MODE_SIMULATION,
    HARDWARE_MODE_AUTO,
    HARDWARE_MODE_REAL_STRICT,
}


@dataclass(frozen=True)
class HardwareModePolicy:
    mode: str
    force_simulation: bool | None
    auto_sim_fallback: bool


def resolve_hardware_mode_policy() -> HardwareModePolicy:
    """Resolve runtime hardware mode from environment and platform."""
    raw = (os.getenv(HARDWARE_MODE_ENV, "") or "").strip().lower()
    if not raw:
        # Platform default:
        # - Windows/macOS: simulation
        # - Linux/Jetson: auto
        host_platform = platform.system()
        mode = (
            HARDWARE_MODE_SIMULATION
            if host_platform in {"Windows", "Darwin"}
            else HARDWARE_MODE_AUTO
        )
    else:
        mode = raw

    if mode not in _VALID_MODES:
        raise ValueError(
            f"Invalid {HARDWARE_MODE_ENV}: {mode}. "
            f"Expected one of: simulation, auto, real-strict"
        )

    if mode == HARDWARE_MODE_SIMULATION:
        return HardwareModePolicy(
            mode=mode,
            force_simulation=True,
            auto_sim_fallback=True,
        )
    if mode == HARDWARE_MODE_REAL_STRICT:
        return HardwareModePolicy(
            mode=mode,
            force_simulation=False,
            auto_sim_fallback=False,
        )
    return HardwareModePolicy(
        mode=mode,
        force_simulation=False,
        auto_sim_fallback=True,
    )
