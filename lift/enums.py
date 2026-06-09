"""Lift control mode enumeration."""
from __future__ import annotations
from enum import IntEnum


class ControlMode(IntEnum):
    """Control mode."""
    RELATIVE = 0
    ABSOLUTE = 1
