"""
Shared base classes and utilities for SimpleCar hardware modules.

Provides:
  - BaseDummyLog: ANSI-color console fallback logger (parameterized by module name)
  - HardwareSingleton: Generic double-checked-locking singleton for CAN bus modules
"""

import platform
import threading
import time
from typing import Optional, Any, ClassVar, TypeVar

T = TypeVar('T')


class HardwareSingleton:
    """Generic singleton wrapper for CAN bus controllers with double-checked locking.

    Subclasses **must** override ``_create_controller()`` to instantiate their
    specific controller class.  Subclasses may add public convenience methods
    that delegate to the controller returned by ``_get_instance()``.

    Usage::

        class _ChassisSingleton(HardwareSingleton):
            _instance: Optional[ChassisController] = None
            _lock = threading.Lock()
            _logger: Optional[Any] = None
            _force_simulation: Optional[bool] = None
            _auto_sim_fallback: bool = True

            @classmethod
            def _create_controller(cls, simulation: bool) -> Any:
                return ChassisController(
                    simulation=simulation,
                    auto_sim_fallback=cls._auto_sim_fallback,
                    logger=cls._logger,
                )

        chassis = _ChassisSingleton
    """

    _instance: ClassVar[Optional[Any]] = None
    _lock: ClassVar = threading.Lock()
    _logger: ClassVar[Optional[Any]] = None
    _force_simulation: ClassVar[Optional[bool]] = None
    _auto_sim_fallback: ClassVar[bool] = True

    # ---- subclasses MUST override ----

    @classmethod
    def _create_controller(cls, simulation: bool) -> Any:
        """Instantiate the concrete controller. Subclasses MUST override."""
        raise NotImplementedError

    # ---- singleton lifecycle (shared) ----

    @classmethod
    def set_logger(cls, logger):
        """Set the logger interface for this singleton."""
        cls._logger = logger
        if cls._instance:
            cls._instance.log = logger

    @classmethod
    def _get_instance(cls):
        """Double-checked-locking singleton getter."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    sim = (
                        cls._force_simulation
                        if cls._force_simulation is not None
                        else platform.system() in {'Windows', 'Darwin'}
                    )
                    cls._instance = cls._create_controller(simulation=sim)
        return cls._instance

    @classmethod
    def configure_runtime(
        cls,
        *,
        force_simulation: Optional[bool],
        auto_sim_fallback: bool,
    ):
        """Configure runtime mode. Must be called before first ``_get_instance()``."""
        with cls._lock:
            if cls._instance is not None:
                raise RuntimeError(
                    f"Cannot configure {cls.__name__} runtime after initialization"
                )
            cls._force_simulation = force_simulation
            cls._auto_sim_fallback = auto_sim_fallback

    @classmethod
    def close(cls):
        """Close the controller (thread-safe)."""
        with cls._lock:
            if cls._instance:
                cls._instance.close()
                cls._instance = None


class BaseDummyLog:
    """ANSI-color console logger used as fallback when no Logger is provided.

    Each hardware module instantiates this with its own prefix (e.g. "[Chassis]").
    Subclasses can override ``state()`` for module-specific state formatting.
    """

    # ANSI color codes
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"
    DIM = "\033[2m"
    RESET = "\033[0m"
    BRIGHT_CYAN = "\033[96m"

    def __init__(self, prefix: str = ""):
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

    def __init__(self, interval: float = 1.0):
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
