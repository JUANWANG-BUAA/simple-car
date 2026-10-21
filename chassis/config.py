"""Chassis system configuration."""

from __future__ import annotations

# CAN bus configuration
CAN_CHANNEL: str = "can2"
BITRATE: int = 500000


class CanId:
    """CAN ID definitions."""

    TX_CMD_ID: int = 0x98C4D2D0
    RX_BATTERY_INFO: int = 0x18C4E1EF
    RX_BATTERY_FLAG: int = 0x18C4E2EF
    RX_WHEEL_FL: int = 0x18C4D6EF
    RX_WHEEL_RL: int = 0x18C4D7EF
    RX_WHEEL_RR: int = 0x18C4D8EF
    RX_WHEEL_FR: int = 0x18C4D9EF


class ControlParams:
    """Control parameters."""

    SPEED_PRECISION: float = 0.001
    STEERING_PRECISION: float = 0.01
    STEERING_LIMIT: float = 32.0
    MAX_SPEED_VALUE: int = 65535
    ALIVE_COUNTER_MAX: int = 15


class Defaults:
    """Default parameters."""

    SPEED: float = 0.5
    SEND_INTERVAL: float = 0.01


class Watchdog:
    """Dead-man watchdog parameters for manual (web) chassis motion.

    Manual motion frames arm a lease that must be refreshed by
    ``heartbeat()`` before it expires; the watchdog thread otherwise
    auto-stops the chassis. Sequence/orchestrator motion (continuous
    10 ms re-send) does not arm the lease.
    """

    HEARTBEAT_TIMEOUT_S: float = 0.8
    POLL_INTERVAL_S: float = 0.2
