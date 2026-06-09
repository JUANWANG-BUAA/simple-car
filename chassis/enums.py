"""Chassis system enumerations."""

from __future__ import annotations

from enum import IntEnum


class Gear(IntEnum):
    """Gear position enumeration."""

    P = 0x01
    R = 0x02
    N = 0x03
    D = 0x04
