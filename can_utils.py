"""CAN bus utility functions shared across chassis/damiao/lift controllers.

Consolidates repeated ip-link setup, Bus creation, and auto-simulation fallback.
"""

from __future__ import annotations

import time
import subprocess
from typing import Any
from can import Bus, BusABC, Message


def bring_up_can_interface(
    channel: str, bitrate: int, check: bool = False
) -> BusABC:
    """Bring up a SocketCAN interface and return a ``can.Bus`` connected to it.

    Args:
        channel: CAN interface name (e.g. ``"can1"``).
        bitrate: Bitrate in bps (e.g. ``250000``).
        check: If True, subprocess ``check=True`` is used (raises on non-zero exit).

    Returns:
        A ``can.Bus`` instance ready for send/recv.

    Raises:
        RuntimeError: If the interface doesn't exist or bring-up fails.
    """
    result = subprocess.run(
        ["ip", "link", "show", channel], capture_output=True, text=True, timeout=5
    )
    if result.returncode != 0:
        raise RuntimeError(f"CAN interface {channel} not found")

    subprocess.run(
        ["sudo", "ip", "link", "set", channel, "down"],
        capture_output=True,
        timeout=5,
        check=check,
    )
    time.sleep(0.1)
    subprocess.run(
        [
            "sudo", "ip", "link", "set", channel,
            "type", "can", "bitrate", str(bitrate),
        ],
        capture_output=True,
        timeout=5,
        check=check,
    )
    time.sleep(0.1)
    subprocess.run(
        ["sudo", "ip", "link", "set", channel, "up"],
        capture_output=True,
        timeout=5,
        check=check,
    )
    time.sleep(0.3)

    # python-can >= 4.2 推荐 interface=（bustype= 已弃用）
    return Bus(channel=channel, bitrate=bitrate, interface="socketcan")


def init_can_with_fallback(
    channel: str,
    bitrate: int,
    auto_sim_fallback: bool,
    log: Any,
    check: bool = False,
) -> tuple[BusABC | None, bool]:
    """Initialize CAN bus with automatic simulation fallback.

    Returns:
        ``(bus, switched_to_simulation)`` tuple.
        - ``bus`` is the ``can.Bus`` or ``None`` if in simulation.
        - ``switched_to_simulation`` is ``True`` when fallback activated.
    """
    try:
        bus = bring_up_can_interface(channel, bitrate, check=check)
        log.info(f"CAN {channel} @ {bitrate}bps")
        return bus, False
    except Exception as e:
        if not auto_sim_fallback:
            raise RuntimeError(f"CAN initialization failed: {e}") from e
        log.warning(f"CAN initialization failed: {e}")
        log.info("Auto-switching to simulation mode")
        return None, True


def throttle_error_log(
    log: Any, last_log_time: float, message: str, interval: float = 1.0
) -> float:
    """Rate-limit error/warning log messages to at most once per ``interval`` seconds.

    Returns the updated ``last_log_time`` (or the original value if throttled).
    Callers should persist the returned float for the next call.
    """
    now = time.monotonic()
    if now - last_log_time >= interval:
        log.warning(message)
        return now
    return last_log_time


def send_can_frame(
    bus: BusABC | None,
    log: Any,
    can_id: int,
    data: list[int] | bytes | bytearray,
    extended: bool = False,
) -> bool:
    """Send a CAN frame via ``bus``.  In simulation mode (bus is None) just logs and
    returns True.  Returns ``True`` on success, ``False`` on send failure.
    """
    try:
        log.can_tx(can_id, bytes(data))
        if bus is None:
            return True
        msg = Message(arbitration_id=can_id, data=data, is_extended_id=extended)
        bus.send(msg)
        return True
    except Exception as e:
        log.error(f"Send failed: {e}")
        return False
