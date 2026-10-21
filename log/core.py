"""Logging core with colored console output."""

from __future__ import annotations

import io
import logging
from logging.handlers import RotatingFileHandler
import json
import re
from datetime import datetime
from pathlib import Path
from collections import deque
import threading
import time
import os
import sys
from typing import Any, ClassVar

FLUSH_INTERVAL: int = 20

# Matches ANSI escape sequences; used to strip color codes before file logging
_ANSI_ESCAPE_RE: re.Pattern[str] = re.compile(r"\x1B(?:[@-Z\-_]|\[[0-?]*[ -/]*[@-~])")


def _enable_windows_colors() -> bool:
    if sys.platform == "win32":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            hStdOut = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(hStdOut, ctypes.byref(mode))
            ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            kernel32.SetConsoleMode(
                hStdOut, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING
            )
            return True
        except Exception:
            return False
    return True


COLORS_ENABLED: bool = _enable_windows_colors()


class Colors:
    RESET: ClassVar[str] = "\033[0m"
    DIM: ClassVar[str] = "\033[2m"
    BOLD: ClassVar[str] = "\033[1m"

    RED: ClassVar[str] = "\033[31m"
    GREEN: ClassVar[str] = "\033[32m"
    YELLOW: ClassVar[str] = "\033[33m"
    CYAN: ClassVar[str] = "\033[36m"
    WHITE: ClassVar[str] = "\033[37m"

    BRIGHT_RED: ClassVar[str] = "\033[91m"
    BRIGHT_GREEN: ClassVar[str] = "\033[92m"
    BRIGHT_YELLOW: ClassVar[str] = "\033[93m"
    BRIGHT_BLUE: ClassVar[str] = "\033[94m"
    BRIGHT_MAGENTA: ClassVar[str] = "\033[95m"
    BRIGHT_CYAN: ClassVar[str] = "\033[96m"
    BRIGHT_WHITE: ClassVar[str] = "\033[97m"


def colorize(text: str, color: str) -> str:
    if COLORS_ENABLED:
        return f"{color}{text}{Colors.RESET}"
    return text


class Logger:
    """Independent logging session."""

    _lock: ClassVar[threading.Lock] = threading.Lock()
    _backend_module: ModuleInterface | None

    def __init__(
        self,
        name: str | None = None,
        log_dir: str = "log_file",
        enable_can: bool = False,
        enable_sensor: bool = True,
    ) -> None:
        self._running: bool = True

        if name is None:
            self.session_name: str = datetime.now().strftime("%Y%m%d_%H%M%S")
        else:
            self.session_name: str = name

        with Logger._lock:
            root: Path = Path(log_dir)
            root.mkdir(parents=True, exist_ok=True)

            self.session_dir: Path = root / self.session_name
            counter: int = 1
            while self.session_dir.exists():
                self.session_dir = root / f"{self.session_name}_{counter}"
                counter += 1
            self.session_dir.mkdir(parents=True, exist_ok=True)

        self.enable_can: bool = enable_can
        self.enable_sensor: bool = enable_sensor

        self.meta: dict[str, Any] = {
            "session_name": self.session_name,
            "created": datetime.now().isoformat(),
            "pid": os.getpid(),
            "enable_can": enable_can,
            "enable_sensor": enable_sensor,
        }
        with open(self.session_dir / "meta.json", "w", encoding="utf-8") as f:
            json.dump(self.meta, f, indent=2)

        self._modules: dict[str, ModuleInterface] = {}
        self._backend_module: ModuleInterface | None = None
        self._print_startup()

    def _print_startup(self) -> None:
        print(colorize("=" * 60, Colors.BRIGHT_CYAN))
        print(colorize("[Logger] Session Created", Colors.BRIGHT_GREEN))
        print(colorize(f"  Path: {self.session_dir}", Colors.CYAN))
        print(
            colorize(
                f"  CAN: {'ON' if self.enable_can else 'OFF'} | Sensor: {'ON' if self.enable_sensor else 'OFF'}",
                Colors.DIM,
            )
        )
        print(colorize("=" * 60, Colors.BRIGHT_CYAN))

    def module(self, name: str) -> ModuleInterface:
        if name not in self._modules:
            module_dir: Path = self.session_dir / name
            if module_dir.exists() and not module_dir.is_dir():
                module_dir.unlink()
            module_dir.mkdir(exist_ok=True)
            self._modules[name] = ModuleInterface(
                self, name, module_dir, self.enable_can, self.enable_sensor
            )
            if name == "backend":
                self._backend_module = self._modules[name]
        return self._modules[name]

    def _log_to_backend(self, module_name: str, level: str, msg: str) -> None:
        if self._backend_module is not None and module_name != "backend":
            self._backend_module._log_from_other(module_name, level, msg)

    def close(self) -> None:
        self._running = False
        for module in self._modules.values():
            module.close()

        self.meta["closed"] = datetime.now().isoformat()
        with open(self.session_dir / "meta.json", "w", encoding="utf-8") as f:
            json.dump(self.meta, f, indent=2)

        print(colorize("=" * 60, Colors.BRIGHT_CYAN))
        print(colorize("[Logger] Session Closed", Colors.BRIGHT_YELLOW))
        print(colorize(f"  Path: {self.session_dir}", Colors.CYAN))
        print(colorize("=" * 60, Colors.BRIGHT_CYAN))

    def __enter__(self) -> Logger:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> None:
        self.close()


class ModuleInterface:
    """Per-module logging interface."""

    MODULE_COLORS: ClassVar[dict[str, str]] = {
        "backend": Colors.BRIGHT_WHITE,
        "damiao": Colors.BRIGHT_MAGENTA,
        "lift": Colors.BRIGHT_BLUE,
        "chassis": Colors.BRIGHT_CYAN,
        "orchestrator": Colors.BRIGHT_YELLOW,
        "hardware": Colors.BRIGHT_GREEN,
        "sensor": Colors.BRIGHT_YELLOW,
        "default": Colors.WHITE,
    }

    state_file: io.TextIOWrapper | None
    sensor_file: io.TextIOWrapper | None
    can_file: io.TextIOWrapper | None
    _can_thread: threading.Thread | None
    _console_handler: ColoredConsoleHandler | None

    def __init__(
        self,
        logger: Logger,
        name: str,
        module_dir: Path,
        enable_can: bool,
        enable_sensor: bool,
    ) -> None:
        self.logger: Logger = logger
        self.name: str = name
        self.module_dir: Path = module_dir
        self.module_color: str = self.MODULE_COLORS.get(name, self.MODULE_COLORS["default"])

        self._init_app_log()
        self._init_state_log()

        self.sensor_enabled: bool = enable_sensor
        if enable_sensor:
            self._init_sensor_log()

        self.can_enabled: bool = enable_can
        if enable_can:
            self._init_can_log()

    def _init_app_log(self) -> None:
        self.app_log: logging.Logger = logging.getLogger(f"{self.logger.session_name}.{self.name}")
        self.app_log.setLevel(logging.INFO)
        self.app_log.handlers = []

        fh: logging.Handler = RotatingFileHandler(
            self.module_dir / "app.log",
            encoding="utf-8",
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
        )
        fh.setFormatter(
            logging.Formatter(
                "%(asctime)s [%(name)s] %(levelname)s %(message)s", datefmt="%H:%M:%S"
            )
        )
        fh.setLevel(logging.INFO)
        self.app_log.addHandler(fh)

        if self.name != "backend":
            self._console_handler = ColoredConsoleHandler(self.name, self.module_color)
            self.app_log.addHandler(self._console_handler)

        self._app_count: int = 0
        self._app_lock: threading.Lock = threading.Lock()

    def _init_state_log(self) -> None:
        try:
            self.state_file = open(self.module_dir / "state.log", "w", encoding="utf-8")
        except OSError as e:
            logging.warning(f"Failed to open state log: {e}")
            self.state_file = None
        self.state_lock: threading.Lock = threading.Lock()
        self._state_count: int = 0

    def _init_sensor_log(self) -> None:
        try:
            self.sensor_file = open(
                self.module_dir / "sensor.log", "w", encoding="utf-8"
            )
        except OSError as e:
            logging.warning(f"Failed to open sensor log: {e}")
            self.sensor_file = None
        self.sensor_lock: threading.Lock = threading.Lock()
        self._sensor_count: int = 0

    def _init_can_log(self) -> None:
        self.can_buffer: deque[str] = deque(maxlen=10000)
        self.can_lock: threading.Lock = threading.Lock()
        try:
            self.can_file = open(self.module_dir / "can.log", "w", encoding="utf-8")
        except OSError as e:
            logging.warning(f"Failed to open can log: {e}")
            self.can_file = None
            return

        self._can_thread = threading.Thread(target=self._can_flush_loop, daemon=True)
        self._can_thread.start()

    def _can_flush_loop(self) -> None:
        while self.logger._running:
            time.sleep(0.5)
            try:
                self._flush_can()
            except Exception as e:
                logging.warning(f"CAN flush loop exiting after error: {e}")
                break

    def _flush_can(self) -> None:
        can_file = self.can_file
        if can_file is None:
            return
        with self.can_lock:
            batch_count: int = 0
            while self.can_buffer:
                line: str = self.can_buffer.popleft()
                can_file.write(line + "\n")
                batch_count += 1

                if batch_count >= FLUSH_INTERVAL:
                    can_file.flush()
                    batch_count = 0

            if batch_count > 0:
                can_file.flush()

    def flush(self) -> None:
        for handler in self.app_log.handlers:
            if isinstance(handler, logging.FileHandler):
                handler.flush()

        if self.state_file:
            with self.state_lock:
                self.state_file.flush()

        if self.sensor_enabled and self.sensor_file:
            with self.sensor_lock:
                self.sensor_file.flush()

        if self.can_enabled and self.can_file:
            self._flush_can()

    def close(self) -> None:
        if self.can_enabled:
            can_thread = getattr(self, "_can_thread", None)
            if can_thread is not None:
                can_thread.join(timeout=1)

        self.flush()

        if self.can_enabled:
            if self.can_file is not None:
                try:
                    self.can_file.close()
                except Exception:
                    pass
            self.can_file = None

        if self.state_file is not None:
            try:
                self.state_file.close()
            except Exception:
                pass
        self.state_file = None

        if self.sensor_enabled:
            if self.sensor_file is not None:
                try:
                    self.sensor_file.close()
                except Exception:
                    pass
            self.sensor_file = None

        for handler in list(self.app_log.handlers):
            try:
                handler.close()
            except Exception:
                pass
            self.app_log.removeHandler(handler)

    def _log(self, level: str, msg: str) -> None:
        if level == "DEBUG":
            self.app_log.debug(msg)
        elif level == "INFO":
            self.app_log.info(msg)
        elif level == "WARNING":
            self.app_log.warning(msg)
        elif level == "ERROR":
            self.app_log.error(msg)

        self.logger._log_to_backend(self.name, level, msg)

        with self._app_lock:
            self._app_count += 1
            if self._app_count >= FLUSH_INTERVAL:
                for handler in self.app_log.handlers:
                    if isinstance(handler, logging.FileHandler):
                        handler.flush()
                self._app_count = 0

    def _log_from_other(self, module_name: str, level: str, msg: str) -> None:
        clean_msg = self._strip_ansi(msg)
        log_func = getattr(self.app_log, level.lower(), self.app_log.info)
        log_func(f"[{module_name.upper()}] {clean_msg}")

    def _strip_ansi(self, text: str) -> str:
        return _ANSI_ESCAPE_RE.sub("", text)

    def info(self, msg: str) -> None:
        self._log("INFO", msg)

    def warning(self, msg: str) -> None:
        self._log("WARNING", msg)

    def error(self, msg: str) -> None:
        self._log("ERROR", msg)
        for handler in self.app_log.handlers:
            if isinstance(handler, logging.FileHandler):
                handler.flush()

    def debug(self, msg: str) -> None:
        self._log("DEBUG", msg)

    def state(self, **kwargs: Any) -> None:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]

        def format_value(v: Any) -> str:
            if isinstance(v, float):
                return f"{v:.3f}"
            elif isinstance(v, int):
                return f"{v}"
            else:
                return str(v)

        msg = " ".join(f"{k}={format_value(v)}" for k, v in kwargs.items())

        with self.state_lock:
            if self.state_file is None:
                return
            self.state_file.write(f"{ts} {msg}\n")
            self._state_count += 1
            if self._state_count >= FLUSH_INTERVAL:
                self.state_file.flush()
                self._state_count = 0

    def sensor(self, **kwargs: Any) -> None:
        if not self.sensor_enabled:
            return

        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        parts: list[str] = []
        for k, v in kwargs.items():
            if isinstance(v, float):
                parts.append(f"{k}={v:.6f}")
            else:
                parts.append(f"{k}={v}")

        with self.sensor_lock:
            if self.sensor_file is None:
                return
            self.sensor_file.write(f"{ts} {' '.join(parts)}\n")
            self._sensor_count += 1
            if self._sensor_count >= FLUSH_INTERVAL:
                self.sensor_file.flush()
                self._sensor_count = 0

    def can_tx(self, can_id: int, data: bytes) -> None:
        if not self.can_enabled:
            return
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        hex_data = data.hex().upper()

        with self.can_lock:
            self.can_buffer.append(f"{ts} TX 0x{can_id:03X} {hex_data}")

    def can_rx(self, can_id: int, data: bytes) -> None:
        if not self.can_enabled:
            return
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        hex_data = data.hex().upper()

        with self.can_lock:
            self.can_buffer.append(f"{ts} RX 0x{can_id:03X} {hex_data}")


class ColoredConsoleHandler(logging.Handler):
    """Colored console handler with content-aware highlighting."""

    LEVEL_COLORS: ClassVar[dict[str, str]] = {
        "DEBUG": Colors.CYAN,
        "INFO": Colors.GREEN,
        "WARNING": Colors.YELLOW,
        "ERROR": Colors.RED,
        "CRITICAL": Colors.BRIGHT_RED,
    }

    NUMBER_COLOR: ClassVar[str] = Colors.BRIGHT_YELLOW
    KEYWORD_COLOR: ClassVar[str] = Colors.BRIGHT_CYAN

    def __init__(self, module_name: str, module_color: str) -> None:
        super().__init__()
        self.module_name: str = module_name
        self.module_color: str = module_color

    def emit(self, record: logging.LogRecord) -> None:
        try:
            if sys.meta_path is None:
                return
            ts = datetime.now().strftime("%H:%M:%S")
            level_color = self.LEVEL_COLORS.get(record.levelname, Colors.RESET)

            msg = record.getMessage()
            colored_msg = self._colorize_message(msg)

            colored_ts = colorize(ts, Colors.DIM)
            colored_module = colorize(
                f"[{self.module_name.upper()}]", Colors.BOLD + self.module_color
            )
            colored_level = colorize(record.levelname, level_color)

            output = f"{colored_ts} {colored_module} {colored_level} {colored_msg}"
            print(output)

            self._broadcast_to_websocket(output)

        except Exception:
            self.handleError(record)

    def _broadcast_to_websocket(self, message: str) -> None:
        try:
            broadcaster: Any = getattr(sys, "_log_broadcaster", None)
            if broadcaster and getattr(broadcaster, "_enabled", False):
                broadcaster.broadcast(message)
        except Exception:
            pass

    def _colorize_message(self, msg: str) -> str:
        result: str = msg

        status_words: dict[str, str] = {
            "ARRIVED": Colors.BRIGHT_GREEN,
            "MOVING": Colors.BRIGHT_YELLOW,
            "IDLE": Colors.DIM,
            "UP": Colors.BRIGHT_GREEN,
            "DOWN": Colors.BRIGHT_GREEN,
            "STOP": Colors.BRIGHT_RED,
            "FWD": Colors.BRIGHT_GREEN,
            "REV": Colors.BRIGHT_YELLOW,
        }

        for word, color in status_words.items():
            pattern = r"\b" + word + r"\b"
            result = re.sub(pattern, colorize(word, color), result)

        def keyword_replacer(match: re.Match[str]) -> str:
            key = match.group(1)
            return colorize(key, self.KEYWORD_COLOR) + "="

        result = re.sub(r"\b([a-zA-Z_][a-zA-Z0-9_]*)=", keyword_replacer, result)

        def number_replacer(match: re.Match[str]) -> str:
            num = match.group(0)
            return colorize(num, self.NUMBER_COLOR)

        result = re.sub(r"(?<![\w.])-?\d+\.?\d*(?![\w.])", number_replacer, result)

        return result
