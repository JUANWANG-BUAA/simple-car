#!/usr/bin/env python3
from __future__ import annotations
"""Unit tests for the log.core Logger session lifecycle."""

import builtins
import logging
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import log.core as log_core
from log.core import (
    ColoredConsoleHandler,
    Colors,
    FLUSH_INTERVAL,
    Logger,
    colorize,
)


def _build_logger(tmp_path: Path, name: str = "session") -> Logger:
    return Logger(name=name, log_dir=str(tmp_path), enable_can=False, enable_sensor=True)


def test_module_writes_app_log_file(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "write")
    module = logger.module("sensor")
    try:
        module.info("hello world")
        module.flush()

        content = (module.module_dir / "app.log").read_text(encoding="utf-8")
        assert "hello world" in content
    finally:
        logger.close()


def test_close_is_idempotent(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "idempotent")
    logger.module("sensor")

    logger.close()
    logger.close()

    assert logger._running is False


def test_close_detaches_and_closes_logging_handlers(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "handlers")
    module = logger.module("sensor")

    assert module.app_log.handlers != []

    logger.close()

    assert module.app_log.handlers == []


def test_error_counts_toward_throttle_and_mirrors(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "throttle")
    backend = logger.module("backend")
    module = logger.module("sensor")
    try:
        assert module._app_count == 0

        module.error("boom")

        assert module._app_count == 1
        backend.flush()
        mirrored = (backend.module_dir / "app.log").read_text(encoding="utf-8")
        assert "[SENSOR] boom" in mirrored
    finally:
        logger.close()


def test_state_and_sensor_tolerate_missing_files(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "missing_files")
    module = logger.module("sensor")
    try:
        module.state_file = None
        module.sensor_file = None

        module.state(speed=1.0)
        module.sensor(yaw=0.5)
    finally:
        logger.close()


# --- extra coverage: session lifecycle ---


def test_default_session_name_is_timestamp(tmp_path: Path) -> None:
    logger = Logger(log_dir=str(tmp_path))
    try:
        assert re.fullmatch(r"\d{8}_\d{6}", logger.session_name)
        assert logger.session_dir.name == logger.session_name
    finally:
        logger.close()


def test_session_dir_collision_appends_counter(tmp_path: Path) -> None:
    logger1 = _build_logger(tmp_path, "dup")
    logger2 = _build_logger(tmp_path, "dup")
    try:
        assert logger1.session_dir.name == "dup"
        assert logger2.session_dir.name == "dup_1"
    finally:
        logger1.close()
        logger2.close()


def test_context_manager_closes_session(tmp_path: Path) -> None:
    with Logger(name="ctx", log_dir=str(tmp_path)) as logger:
        assert logger._running is True
    assert logger._running is False


def test_module_unlinks_path_collision_file(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "collide")
    try:
        # A plain file sitting where the module directory should be
        module_file = logger.session_dir / "chassis"
        module_file.write_text("i am a file", encoding="utf-8")

        module = logger.module("chassis")
        assert module.module_dir.is_dir()
        assert not module_file.is_file()
    finally:
        logger.close()


def test_module_supports_multiple_names_and_backend_flag(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "multi")
    try:
        first = logger.module("chassis")
        second = logger.module("chassis")
        assert first is second  # cached

        backend = logger.module("backend")
        assert logger._backend_module is backend
    finally:
        logger.close()


def test_log_debug_warning_and_flush_throttle(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "levels")
    module = logger.module("chassis")
    try:
        module.debug("debug message")  # dropped at INFO level, must not raise
        module.warning("warning message")
        module.error("error message")
        module.flush()

        content = (module.module_dir / "app.log").read_text(encoding="utf-8")
        assert "WARNING warning message" in content
        assert "ERROR error message" in content

        # Force the FLUSH_INTERVAL counter to trigger an inline flush
        module._app_count = FLUSH_INTERVAL - 1
        module.info("trigger flush")
        assert module._app_count == 0
    finally:
        logger.close()


def test_state_format_variants_and_flush(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "state_fmt")
    module = logger.module("chassis")
    try:
        module.state(f=1.0, i=5, s="txt")
        module.flush()
        content = (module.module_dir / "state.log").read_text(encoding="utf-8")
        assert "f=1.000" in content
        assert "i=5" in content
        assert "s=txt" in content

        # Force inline flush via the state counter
        module._state_count = FLUSH_INTERVAL - 1
        module.state(speed=2.5)
        assert module._state_count == 0
    finally:
        logger.close()


def test_sensor_disabled_module_ignores_sensor_logs(tmp_path: Path) -> None:
    logger = Logger(name="no_sensor", log_dir=str(tmp_path), enable_can=False, enable_sensor=False)
    module = logger.module("chassis")
    try:
        assert module.sensor_enabled is False
        module.sensor(x=1.0)  # must be a no-op
    finally:
        logger.close()


def test_sensor_non_float_values_and_flush(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "sensor_fmt")
    module = logger.module("chassis")
    try:
        module.sensor(count=5, name="cam")
        module.flush()
        content = (module.module_dir / "sensor.log").read_text(encoding="utf-8")
        assert "count=5" in content
        assert "name=cam" in content

        module._sensor_count = FLUSH_INTERVAL - 1
        module.sensor(yaw=0.5)
        assert module._sensor_count == 0
    finally:
        logger.close()


def test_state_open_failure_falls_back_to_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    logger = _build_logger(tmp_path, "state_fail")
    try:
        real_open = builtins.open

        def failing_open(path: str, *args: str, **kwargs: str) -> object:
            if str(path).endswith("state.log"):
                raise OSError("permission denied")
            return real_open(path, *args, **kwargs)

        monkeypatch.setattr(builtins, "open", failing_open)
        module = logger.module("chassis")
        assert module.state_file is None
        module.state(speed=1.0)  # no-op with None file
    finally:
        logger.close()


def test_sensor_open_failure_falls_back_to_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    logger = _build_logger(tmp_path, "sensor_fail")
    try:
        real_open = builtins.open

        def failing_open(path: str, *args: str, **kwargs: str) -> object:
            if str(path).endswith("sensor.log"):
                raise OSError("permission denied")
            return real_open(path, *args, **kwargs)

        monkeypatch.setattr(builtins, "open", failing_open)
        module = logger.module("chassis")
        assert module.sensor_file is None
        module.sensor(x=1.0)  # no-op with None file
    finally:
        logger.close()


# --- extra coverage: CAN logging ---


def test_can_logging_enabled_and_disabled(tmp_path: Path) -> None:
    logger = Logger(name="can_on", log_dir=str(tmp_path), enable_can=True, enable_sensor=False)
    module = logger.module("chassis")
    try:
        assert module.can_enabled is True
        assert module.can_file is not None
        assert module._can_thread is not None

        module.can_tx(0x123, b"\xaa\xbb")
        module.can_rx(0x456, b"\x01")
        assert len(module.can_buffer) == 2
        assert "TX 0x123 AABB" in module.can_buffer[0]
        assert "RX 0x456 01" in module.can_buffer[1]
    finally:
        logger.close()

    # Disabled CAN: can_tx/can_rx are no-ops and no thread/file is created
    logger_off = Logger(name="can_off", log_dir=str(tmp_path), enable_can=False, enable_sensor=False)
    module_off = logger_off.module("chassis")
    try:
        module_off.can_tx(1, b"\x00")
        module_off.can_rx(1, b"\x00")
        assert not hasattr(module_off, "can_buffer")
    finally:
        logger_off.close()


def test_can_log_open_failure_skips_thread(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    logger = Logger(name="can_fail", log_dir=str(tmp_path), enable_can=True, enable_sensor=False)
    try:
        real_open = builtins.open

        def failing_open(path: str, *args: str, **kwargs: str) -> object:
            if str(path).endswith("can.log"):
                raise OSError("permission denied")
            return real_open(path, *args, **kwargs)

        monkeypatch.setattr(builtins, "open", failing_open)
        module = logger.module("chassis")
        assert module.can_file is None
        assert not hasattr(module, "_can_thread")
    finally:
        logger.close()


def test_flush_can_batch_and_tail(tmp_path: Path) -> None:
    logger = Logger(name="can_flush", log_dir=str(tmp_path), enable_can=True, enable_sensor=False)
    module = logger.module("chassis")
    try:
        # Tail-only flush: fewer than FLUSH_INTERVAL buffered lines
        for i in range(5):
            module.can_buffer.append(f"line {i}")
        module._flush_can()
        content = (module.module_dir / "can.log").read_text(encoding="utf-8")
        assert content.splitlines() == [f"line {i}" for i in range(5)]

        # Mid-loop flush: >= FLUSH_INTERVAL lines triggers an inline flush
        for i in range(FLUSH_INTERVAL + 1):
            module.can_buffer.append(f"batch {i}")
        module._flush_can()
        content = (module.module_dir / "can.log").read_text(encoding="utf-8")
        assert len(content.splitlines()) == 5 + FLUSH_INTERVAL + 1
        assert "batch 0" in content
        assert f"batch {FLUSH_INTERVAL}" in content
    finally:
        logger.close()


def test_flush_includes_can_channel(tmp_path: Path) -> None:
    logger = Logger(name="can_flush2", log_dir=str(tmp_path), enable_can=True, enable_sensor=False)
    module = logger.module("chassis")
    try:
        module.can_tx(0x001, b"\x01\x02")
        module.flush()  # flush() must drain the CAN buffer too
        content = (module.module_dir / "can.log").read_text(encoding="utf-8")
        assert "TX 0x001 0102" in content
    finally:
        logger.close()


def test_can_flush_loop_runs_and_exits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    logger = Logger(name="can_loop", log_dir=str(tmp_path), enable_can=True, enable_sensor=False)
    module = logger.module("chassis")
    monkeypatch.setattr(log_core, "time", SimpleNamespace(sleep=lambda _s: None))
    try:
        calls: list[str] = []

        def fake_flush() -> None:
            calls.append("flush")
            logger._running = False

        monkeypatch.setattr(module, "_flush_can", fake_flush)
        module._can_flush_loop()  # runs one iteration, then the flag stops it
        assert calls
    finally:
        logger.close()


def test_can_flush_loop_exception_breaks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    logger = Logger(name="can_loop2", log_dir=str(tmp_path), enable_can=True, enable_sensor=False)
    module = logger.module("chassis")
    monkeypatch.setattr(log_core, "time", SimpleNamespace(sleep=lambda _s: None))
    try:
        def raising_flush() -> None:
            raise OSError("boom")

        monkeypatch.setattr(module, "_flush_can", raising_flush)
        module._can_flush_loop()  # exception -> warning + break
    finally:
        monkeypatch.undo()  # restore real _flush_can before close() flushes
        logger.close()


def test_close_can_module_is_idempotent_and_tolerates_errors(tmp_path: Path) -> None:
    logger = Logger(name="can_close", log_dir=str(tmp_path), enable_can=True, enable_sensor=True)
    logger.module("chassis")  # 保留副作用：注册模块，覆盖 close() 的 CAN 关闭路径
    logger.close()
    logger.close()  # second close hits the None/closed paths (except branches)

    # Handler close failure is tolerated
    logger2 = _build_logger(tmp_path, "handler_fail")
    module2 = logger2.module("chassis")
    handler_with_error = module2.app_log.handlers[-1]

    def failing_close() -> None:
        raise OSError("handler boom")

    handler_with_error.close = failing_close  # type: ignore[method-assign]
    logger2.close()
    assert module2.app_log.handlers == []


# --- extra coverage: colorization & console handler ---


def test_colorize_respects_disabled_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    assert colorize("x", Colors.RED) == f"{Colors.RED}x{Colors.RESET}"
    monkeypatch.setattr(log_core, "COLORS_ENABLED", False)
    assert colorize("x", Colors.RED) == "x"


class _FakeKernel32:
    def __init__(self, success: bool) -> None:
        self._success = success

    def GetStdHandle(self, _n: int) -> int:
        return 7

    def GetConsoleMode(self, _h: int, _mode: object) -> int:
        if not self._success:
            raise OSError("no console")
        return 1

    def SetConsoleMode(self, _h: int, _mode: int) -> int:
        return 1


class _FakeCtypes:
    def __init__(self, success: bool) -> None:
        self.windll = SimpleNamespace(kernel32=_FakeKernel32(success))

    def c_ulong(self, _v: int = 0) -> SimpleNamespace:
        return SimpleNamespace(value=0)

    def byref(self, obj: object) -> object:
        return obj


@pytest.mark.parametrize("success", [True, False])
def test_enable_windows_colors_win32(
    success: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(sys.modules, "ctypes", _FakeCtypes(success))
    monkeypatch.setattr(sys, "platform", "win32")
    assert log_core._enable_windows_colors() is success


def _make_record(msg: str, level: int = logging.INFO) -> logging.LogRecord:
    return logging.LogRecord(
        name="chassis",
        level=level,
        pathname=__file__,
        lineno=1,
        msg=msg,
        args=(),
        exc_info=None,
    )


def test_console_handler_emit_colorizes_and_prints(capsys: pytest.CaptureFixture[str]) -> None:
    handler = ColoredConsoleHandler("chassis", Colors.BRIGHT_CYAN)
    handler.emit(_make_record("speed=10 ARRIVED"))
    out = capsys.readouterr().out
    assert "[CHASSIS]" in out
    # status word, keyword and number get wrapped in ANSI codes
    assert "\x1b[92mARRIVED\x1b[0m" in out
    assert "\x1b[96mspeed\x1b[0m=" in out
    assert "\x1b[93m10\x1b[0m" in out


def test_console_handler_emit_unknown_level(capsys: pytest.CaptureFixture[str]) -> None:
    handler = ColoredConsoleHandler("chassis", Colors.BRIGHT_CYAN)
    handler.emit(_make_record("plain message", level=logging.WARNING))
    out = capsys.readouterr().out
    assert "WARNING" in out


def test_console_handler_emit_returns_without_meta_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(sys, "meta_path", None)
    handler = ColoredConsoleHandler("chassis", Colors.BRIGHT_CYAN)
    handler.emit(_make_record("x"))  # must return without printing


def test_console_handler_emit_handles_internal_error(monkeypatch: pytest.MonkeyPatch) -> None:
    handler = ColoredConsoleHandler("chassis", Colors.BRIGHT_CYAN)
    handle_error = MagicMock()
    monkeypatch.setattr(handler, "handleError", handle_error)

    def boom(_msg: str) -> str:
        raise RuntimeError("colorizer boom")

    monkeypatch.setattr(handler, "_colorize_message", boom)
    handler.emit(_make_record("x"))
    handle_error.assert_called_once()


def test_console_handler_broadcasts_to_websocket(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    broadcaster = MagicMock()
    broadcaster._enabled = True
    monkeypatch.setattr(sys, "_log_broadcaster", broadcaster, raising=False)

    handler = ColoredConsoleHandler("chassis", Colors.BRIGHT_CYAN)
    handler.emit(_make_record("hello"))
    broadcaster.broadcast.assert_called_once()
    message = broadcaster.broadcast.call_args.args[0]
    assert "hello" in message


def test_console_handler_broadcast_exception_is_swallowed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    broadcaster = MagicMock()
    broadcaster._enabled = True
    broadcaster.broadcast.side_effect = RuntimeError("ws down")
    monkeypatch.setattr(sys, "_log_broadcaster", broadcaster, raising=False)

    handler = ColoredConsoleHandler("chassis", Colors.BRIGHT_CYAN)
    handler.emit(_make_record("hello"))  # must not raise


def test_strip_ansi_removes_color_codes(tmp_path: Path) -> None:
    logger = _build_logger(tmp_path, "strip_ansi")
    backend = logger.module("backend")
    module = logger.module("chassis")
    try:
        assert module._strip_ansi(f"{Colors.RED}red{Colors.RESET}") == "red"
        # Only the backend mirror path strips ANSI; direct info() does not
        backend._log_from_other("chassis", "INFO", f"{Colors.GREEN}mirrored{Colors.RESET}")
        backend.flush()
        mirrored = (backend.module_dir / "app.log").read_text(encoding="utf-8")
        assert "\x1b[" not in mirrored
        assert "[CHASSIS] mirrored" in mirrored
    finally:
        logger.close()


def test_close_tolerates_file_close_errors(tmp_path: Path) -> None:
    """close() 时文件句柄 close 抛异常必须被吞掉，且句柄仍被清空。"""
    logger = Logger(
        name="file_close_err",
        log_dir=str(tmp_path),
        enable_can=True,
        enable_sensor=True,
    )
    module = logger.module("chassis")

    class _BoomFile:
        def flush(self) -> None:
            pass

        def write(self, line: str) -> None:
            raise OSError("write boom")

        def close(self) -> None:
            raise OSError("file close boom")

    # 文件句柄挂在模块对象上：替换后 flush 阶段无缓冲可写，close 阶段必然抛异常
    module.can_file = _BoomFile()  # type: ignore[assignment]
    module.state_file = _BoomFile()  # type: ignore[assignment]
    module.sensor_file = _BoomFile()  # type: ignore[assignment]

    logger.close()  # 模块文件 close 异常被吞，句柄仍被清空
    assert module.can_file is None
    assert module.state_file is None
    assert module.sensor_file is None
    module._flush_can()  # can_file 已为 None：命中 284-285 守卫直接返回
