"""
日志核心实现 - 彩色控制台输出
"""

import logging
import json
import re
from datetime import datetime
from pathlib import Path
from collections import deque
import threading
import time
import os
import sys
from typing import Optional


# 刷新间隔
FLUSH_INTERVAL = 20


# 尝试启用 Windows 虚拟终端处理
def _enable_windows_colors():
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


COLORS_ENABLED = _enable_windows_colors()


# ANSI 颜色代码
class Colors:
    RESET = "\033[0m"
    DIM = "\033[2m"
    BOLD = "\033[1m"

    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"


def colorize(text: str, color: str) -> str:
    if COLORS_ENABLED:
        return f"{color}{text}{Colors.RESET}"
    return text


class Logger:
    """独立日志会话"""

    _lock = threading.Lock()

    def __init__(
        self,
        name: Optional[str] = None,
        log_dir: str = "log_file",
        enable_can: bool = False,
        enable_sensor: bool = True,
    ):
        self._running = True

        if name is None:
            self.session_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        else:
            self.session_name = name

        with Logger._lock:
            root = Path(log_dir)
            root.mkdir(parents=True, exist_ok=True)

            self.session_dir = root / self.session_name
            counter = 1
            while self.session_dir.exists():
                self.session_dir = root / f"{self.session_name}_{counter}"
                counter += 1
            self.session_dir.mkdir(parents=True, exist_ok=True)

        self.enable_can = enable_can
        self.enable_sensor = enable_sensor

        self.meta = {
            "session_name": self.session_name,
            "created": datetime.now().isoformat(),
            "pid": os.getpid(),
            "enable_can": enable_can,
            "enable_sensor": enable_sensor,
        }
        with open(self.session_dir / "meta.json", "w") as f:
            json.dump(self.meta, f, indent=2)

        self._modules = {}
        self._print_startup()

    def _print_startup(self):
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

    def module(self, name: str) -> "ModuleInterface":
        if name not in self._modules:
            module_dir = self.session_dir / name
            # 如果同名文件存在（不是目录），先删除
            if module_dir.exists() and not module_dir.is_dir():
                module_dir.unlink()
            module_dir.mkdir(exist_ok=True)
            self._modules[name] = ModuleInterface(
                self, name, module_dir, self.enable_can, self.enable_sensor
            )
            # 如果创建了 backend 模块，设置它为汇总模块
            if name == "backend":
                self._backend_module = self._modules[name]
        return self._modules[name]

    def _log_to_backend(self, module_name: str, level: str, msg: str):
        """将日志同时写入 backend 模块（如果存在）"""
        if hasattr(self, "_backend_module") and module_name != "backend":
            self._backend_module._log_from_other(module_name, level, msg)

    def close(self):
        self._running = False
        for module in self._modules.values():
            module.close()

        self.meta["closed"] = datetime.now().isoformat()
        with open(self.session_dir / "meta.json", "w") as f:
            json.dump(self.meta, f, indent=2)

        print(colorize("=" * 60, Colors.BRIGHT_CYAN))
        print(colorize("[Logger] Session Closed", Colors.BRIGHT_YELLOW))
        print(colorize(f"  Path: {self.session_dir}", Colors.CYAN))
        print(colorize("=" * 60, Colors.BRIGHT_CYAN))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class ModuleInterface:
    """模块日志接口"""

    MODULE_COLORS = {
        "backend": Colors.BRIGHT_WHITE,
        "damiao": Colors.BRIGHT_MAGENTA,
        "lift": Colors.BRIGHT_BLUE,
        "chassis": Colors.BRIGHT_CYAN,
        "orchestrator": Colors.BRIGHT_YELLOW,
        "hardware": Colors.BRIGHT_GREEN,
        "sensor": Colors.BRIGHT_YELLOW,
        "default": Colors.WHITE,
    }

    LEVEL_COLORS = {
        "DEBUG": Colors.CYAN,
        "INFO": Colors.GREEN,
        "WARNING": Colors.YELLOW,
        "ERROR": Colors.RED,
        "CRITICAL": Colors.BRIGHT_RED,
    }

    def __init__(
        self,
        logger: Logger,
        name: str,
        module_dir: Path,
        enable_can: bool,
        enable_sensor: bool,
    ):
        self.logger = logger
        self.name = name
        self.module_dir = module_dir
        self.module_color = self.MODULE_COLORS.get(name, self.MODULE_COLORS["default"])

        self._init_app_log()
        self._init_state_log()

        self.sensor_enabled = enable_sensor
        if enable_sensor:
            self._init_sensor_log()

        self.can_enabled = enable_can
        if enable_can:
            self._init_can_log()

    def _init_app_log(self):
        self.app_log = logging.getLogger(f"{self.logger.session_name}.{self.name}")
        self.app_log.setLevel(logging.INFO)
        self.app_log.handlers = []

        # FileHandler - 文件输出（无颜色）
        fh = logging.FileHandler(self.module_dir / "app.log", encoding="utf-8")
        fh.setFormatter(
            logging.Formatter(
                "%(asctime)s [%(name)s] %(levelname)s %(message)s", datefmt="%H:%M:%S"
            )
        )
        fh.setLevel(logging.INFO)
        self.app_log.addHandler(fh)

        # backend 模块只写入文件（作为汇总日志），不输出到控制台
        if self.name != "backend":
            # 自定义控制台处理器 - 带颜色
            self._console_handler = ColoredConsoleHandler(self.name, self.module_color)
            self.app_log.addHandler(self._console_handler)

        self._app_count = 0
        self._app_lock = threading.Lock()

    def _init_state_log(self):
        try:
            self.state_file = open(self.module_dir / "state.log", "w", encoding="utf-8")
        except OSError as e:
            import logging

            logging.warning(f"Failed to open state log: {e}")
            self.state_file = None
        self.state_lock = threading.Lock()
        self._state_count = 0

    def _init_sensor_log(self):
        try:
            self.sensor_file = open(
                self.module_dir / "sensor.log", "w", encoding="utf-8"
            )
        except OSError as e:
            import logging

            logging.warning(f"Failed to open sensor log: {e}")
            self.sensor_file = None
        self.sensor_lock = threading.Lock()
        self._sensor_count = 0

    def _init_can_log(self):
        self.can_buffer = deque(maxlen=10000)
        self.can_lock = threading.Lock()
        self.can_count = 0
        self._can_flush_count = 0
        try:
            self.can_file = open(self.module_dir / "can.log", "w", encoding="utf-8")
        except OSError as e:
            import logging

            logging.warning(f"Failed to open can log: {e}")
            self.can_file = None
            return

        self._can_thread = threading.Thread(target=self._can_flush_loop, daemon=True)
        self._can_thread.start()

    def _can_flush_loop(self):
        while self.logger._running:
            time.sleep(0.5)
            try:
                self._flush_can()
            except Exception:
                # 文件可能已关闭，退出循环
                break

    def _flush_can(self):
        with self.can_lock:
            batch_count = 0
            while self.can_buffer:
                line = self.can_buffer.popleft()
                self.can_file.write(line + "\n")
                batch_count += 1
                self._can_flush_count += 1

                if batch_count >= FLUSH_INTERVAL:
                    self.can_file.flush()
                    batch_count = 0

            if batch_count > 0:
                self.can_file.flush()

    def flush(self):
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

    def close(self):
        # 先标记logger停止，让线程自然退出
        if self.can_enabled and hasattr(self, "_can_thread"):
            # 等待线程结束
            self._can_thread.join(timeout=1)

        self.flush()

        if self.can_enabled:
            try:
                self.can_file.close()
            except Exception:
                pass

        try:
            self.state_file.close()
        except Exception:
            pass

        if self.sensor_enabled:
            try:
                self.sensor_file.close()
            except Exception:
                pass

    def _log(self, level: str, msg: str):
        if level == "DEBUG":
            self.app_log.debug(msg)
        elif level == "INFO":
            self.app_log.info(msg)
        elif level == "WARNING":
            self.app_log.warning(msg)
        elif level == "ERROR":
            self.app_log.error(msg)

        # 同时写入 backend 模块（汇总日志）
        if self.logger and hasattr(self.logger, "_log_to_backend"):
            self.logger._log_to_backend(self.name, level, msg)

        with self._app_lock:
            self._app_count += 1
            if self._app_count >= FLUSH_INTERVAL:
                for handler in self.app_log.handlers:
                    if isinstance(handler, logging.FileHandler):
                        handler.flush()
                self._app_count = 0

    def _log_from_other(self, module_name: str, level: str, msg: str):
        """接收来自其他模块的日志（用于 backend 汇总）"""
        # 去掉 ANSI 颜色代码
        clean_msg = self._strip_ansi(msg)
        # 使用 logging 的 log 方法直接记录，避免递归
        log_func = getattr(self.app_log, level.lower(), self.app_log.info)
        log_func(f"[{module_name.upper()}] {clean_msg}")

    def _strip_ansi(self, text: str) -> str:
        """去除 ANSI 转义序列"""
        ansi_escape = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
        return ansi_escape.sub("", text)

    def info(self, msg: str):
        self._log("INFO", msg)

    def warning(self, msg: str):
        self._log("WARNING", msg)

    def error(self, msg: str):
        self.app_log.error(msg)
        for handler in self.app_log.handlers:
            if isinstance(handler, logging.FileHandler):
                handler.flush()

    def debug(self, msg: str):
        self._log("DEBUG", msg)

    def state(self, **kwargs):
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]

        def format_value(v):
            if isinstance(v, float):
                return f"{v:.3f}"
            elif isinstance(v, int):
                return f"{v}"
            else:
                return str(v)

        msg = " ".join(f"{k}={format_value(v)}" for k, v in kwargs.items())

        with self.state_lock:
            self.state_file.write(f"{ts} {msg}\n")
            self._state_count += 1
            if self._state_count >= FLUSH_INTERVAL:
                self.state_file.flush()
                self._state_count = 0

    def sensor(self, **kwargs):
        if not self.sensor_enabled:
            return

        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        parts = []
        for k, v in kwargs.items():
            if isinstance(v, float):
                parts.append(f"{k}={v:.6f}")
            else:
                parts.append(f"{k}={v}")

        with self.sensor_lock:
            self.sensor_file.write(f"{ts} {' '.join(parts)}\n")
            self._sensor_count += 1
            if self._sensor_count >= FLUSH_INTERVAL:
                self.sensor_file.flush()
                self._sensor_count = 0

    def can_tx(self, can_id: int, data: bytes):
        if not self.can_enabled:
            return
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        hex_data = data.hex().upper()

        with self.can_lock:
            self.can_buffer.append(f"{ts} TX 0x{can_id:03X} {hex_data}")

    def can_rx(self, can_id: int, data: bytes):
        if not self.can_enabled:
            return
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        hex_data = data.hex().upper()

        with self.can_lock:
            self.can_buffer.append(f"{ts} RX 0x{can_id:03X} {hex_data}")


class ColoredConsoleHandler(logging.Handler):
    """彩色控制台处理器 - 对消息内容进行着色"""

    LEVEL_COLORS = {
        "DEBUG": Colors.CYAN,
        "INFO": Colors.GREEN,
        "WARNING": Colors.YELLOW,
        "ERROR": Colors.RED,
        "CRITICAL": Colors.BRIGHT_RED,
    }

    # 数字颜色
    NUMBER_COLOR = Colors.BRIGHT_YELLOW
    # 字符串值颜色
    STRING_COLOR = Colors.BRIGHT_WHITE
    # 关键字颜色
    KEYWORD_COLOR = Colors.BRIGHT_CYAN

    def __init__(self, module_name: str, module_color: str):
        super().__init__()
        self.module_name = module_name
        self.module_color = module_color

    def emit(self, record):
        try:
            ts = datetime.now().strftime("%H:%M:%S")
            level_color = self.LEVEL_COLORS.get(record.levelname, Colors.RESET)

            # 获取原始消息
            msg = record.getMessage()

            # 对消息内容进行着色
            colored_msg = self._colorize_message(msg)

            # 构建输出
            colored_ts = colorize(ts, Colors.DIM)
            colored_module = colorize(
                f"[{self.module_name.upper()}]", self.module_color
            )
            colored_level = colorize(record.levelname, level_color)

            output = f"{colored_ts} {colored_module} {colored_level} {colored_msg}"
            print(output)

            # 广播到 WebSocket (保留 ANSI 颜色)
            self._broadcast_to_websocket(output)

        except Exception:
            self.handleError(record)

    def _broadcast_to_websocket(self, message: str):
        """广播到 WebSocket 客户端"""
        try:
            # 使用全局变量存储广播器，避免循环导入
            import sys

            if hasattr(sys, "_log_broadcaster"):
                broadcaster = sys._log_broadcaster
                if broadcaster and getattr(broadcaster, "_enabled", False):
                    broadcaster.broadcast(message)
        except Exception:
            pass  # 广播失败不影响正常日志

    def _colorize_message(self, msg: str) -> str:
        """对消息内容进行着色处理"""
        result = msg

        # 着色特定状态词（先处理，避免被数字着色覆盖）
        status_words = {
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

        # 着色 key=value 中的 key
        def keyword_replacer(match):
            key = match.group(1)
            return colorize(key, self.KEYWORD_COLOR) + "="

        result = re.sub(r"\b([a-zA-Z_][a-zA-Z0-9_]*)=", keyword_replacer, result)

        # 着色数字（包括整数、小数、负数）
        def number_replacer(match):
            num = match.group(0)
            return colorize(num, self.NUMBER_COLOR)

        # 匹配数字模式：可选的负号，数字，可选的小数部分
        result = re.sub(r"(?<![\w.])-?\d+\.?\d*(?![\w.])", number_replacer, result)

        return result
