"""Shared base classes and utilities for SimpleCar hardware modules.

Provides:
  - BaseDummyLog: ANSI-color console fallback logger (parameterized by module name)
  - HardwareSingleton: Generic double-checked-locking singleton for CAN bus modules
"""

from __future__ import annotations

import platform
import threading
import time
from typing import Any, ClassVar


class HardwareSingleton:
    """Generic singleton wrapper for CAN bus controllers with double-checked locking.

    Subclasses **must** override ``_create_controller()`` to instantiate their
    specific controller class.  Subclasses may add public convenience methods
    that delegate to the controller returned by ``_get_instance()``.
    """

    _instance: ClassVar[Any | None] = None
    _lock: ClassVar[threading.Lock] = threading.Lock()
    _logger: ClassVar[Any | None] = None
    _force_simulation: ClassVar[bool | None] = None
    _auto_sim_fallback: ClassVar[bool] = True

    # ---- subclasses MUST override ----

    @classmethod
    def _create_controller(cls, simulation: bool) -> Any:
        """Instantiate the concrete controller. Subclasses MUST override."""
        raise NotImplementedError

    # ---- singleton lifecycle (shared) ----

    @classmethod
    def set_logger(cls, logger: Any) -> None:
        """Set the logger interface for this singleton."""
        cls._logger = logger
        if cls._instance:
            cls._instance.log = logger

    @classmethod
    def _get_instance(cls) -> Any:
        """Double-checked-locking singleton getter."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    sim = (
                        cls._force_simulation
                        if cls._force_simulation is not None
                        else platform.system() in {"Windows", "Darwin"}
                    )
                    cls._instance = cls._create_controller(simulation=sim)
        return cls._instance

    @classmethod
    def configure_runtime(
        cls,
        *,
        force_simulation: bool | None,
        auto_sim_fallback: bool,
    ) -> None:
        """Configure runtime mode. Must be called before first ``_get_instance()`` ."""
        with cls._lock:
            if cls._instance is not None:
                raise RuntimeError(
                    f"Cannot configure {cls.__name__} runtime after initialization"
                )
            cls._force_simulation = force_simulation
            cls._auto_sim_fallback = auto_sim_fallback

    @classmethod
    def close(cls) -> None:
        """Close the controller (thread-safe).

        The instance reference is cleared even if ``close()`` raises, so a
        later ``_get_instance()`` rebuilds a fresh controller instead of
        returning a half-closed one.
        """
        with cls._lock:
            if cls._instance:
                try:
                    cls._instance.close()
                finally:
                    cls._instance = None


class BaseDummyLog:
    """ANSI-color console logger used as fallback when no Logger is provided.

    Each hardware module instantiates this with its own prefix (e.g. "[Chassis]").
    Subclasses can override ``state()`` for module-specific state formatting.
    """

    # ANSI color codes
    CYAN: ClassVar[str] = "\033[96m"
    GREEN: ClassVar[str] = "\033[92m"
    YELLOW: ClassVar[str] = "\033[93m"
    RED: ClassVar[str] = "\033[91m"
    MAGENTA: ClassVar[str] = "\033[95m"
    BLUE: ClassVar[str] = "\033[94m"
    DIM: ClassVar[str] = "\033[2m"
    RESET: ClassVar[str] = "\033[0m"
    BRIGHT_CYAN: ClassVar[str] = "\033[96m"

    def __init__(self, prefix: str = "") -> None:
        self._prefix = prefix

    def info(self, msg: str) -> None:
        print(f"{self.CYAN}{self._prefix} {self.RESET}{msg}")

    def debug(self, msg: str) -> None:
        print(f"{self.DIM}{self._prefix} {msg}{self.RESET}")

    def warning(self, msg: str) -> None:
        print(f"{self.YELLOW}{self._prefix} WARN {self.RESET}{msg}")

    def error(self, msg: str) -> None:
        print(f"{self.RED}{self._prefix} ERR {self.RESET}{msg}")

    def state(self, **kwargs: Any) -> None:
        """Override in subclass for module-specific state formatting."""
        pass

    def sensor(self, **kwargs: Any) -> None:
        pass

    def can_tx(self, can_id: int, data: bytes) -> None:
        print(f"{self.DIM}{self._prefix} TX 0x{can_id:03X} {data.hex().upper()}{self.RESET}")

    def can_rx(self, can_id: int, data: bytes) -> None:
        print(f"{self.DIM}{self._prefix} RX 0x{can_id:03X} {data.hex().upper()}{self.RESET}")


class RepeatedLogLimiter:
    """Rate-limit repeated operational logs without hiding state changes."""

    def __init__(self, interval: float = 1.0) -> None:
        self.interval = interval
        self._lock = threading.Lock()
        self._slots: dict[str, dict[str, Any]] = {}

    def check(self, name: str, key: Any) -> tuple[bool, int]:
        """Return ``(should_log, suppressed_count)`` for a repeated log key."""
        now = time.monotonic()
        with self._lock:
            slot = self._slots.get(name)
            if slot is None or slot["key"] != key:
                self._slots[name] = {"key": key, "last": now, "suppressed": 0}
                return True, 0

            if now - slot["last"] >= self.interval:
                suppressed = int(slot["suppressed"])
                slot["last"] = now
                slot["suppressed"] = 0
                return True, suppressed

            slot["suppressed"] += 1
            return False, 0
