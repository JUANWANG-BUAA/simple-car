from __future__ import annotations
from typing import Any
"""Tests for LogService — log file listing, path traversal protection, file reading."""

import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.logs import LogService  # noqa: E402


@pytest.fixture
def log_dir() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        log_base = Path(tmp) / "log_file"
        session_dir = log_base / "20260430_001" / "chassis"
        session_dir.mkdir(parents=True)

        # Create a log file
        log_file = session_dir / "app.log"
        log_file.write_text("INFO: Test log line 1\nERROR: Test error\nWARN: Test warning\n")

        # Create another module's log
        lift_dir = log_base / "20260430_001" / "lift"
        lift_dir.mkdir(parents=True)
        (lift_dir / "state.log").write_text("LIFT: position=500\n")

        # Another date
        older_dir = log_base / "20260429_002" / "chassis"
        older_dir.mkdir(parents=True)
        (older_dir / "app.log").write_text("OLD: old log\n")

        yield log_base


@pytest.fixture
def service(log_dir: Path) -> Any:
    return LogService(log_dir.parent)


# --- get_log_files tests ---


def test_get_log_files_empty_when_no_log_dir(tmp_path: Path) -> None:
    svc = LogService(tmp_path)
    files = svc.get_log_files()
    assert files == []


def test_get_log_files_lists_all_logs(service: SequenceService) -> None:
    files = service.get_log_files()
    # 3 .log files across 2 dates
    assert len(files) == 3


def test_get_log_files_sorted_by_session_desc(service: SequenceService) -> None:
    files = service.get_log_files()
    sessions = [f["session"] for f in files]
    assert sessions[0] == "20260430_001"  # newest first


def test_get_log_files_has_required_keys(service: SequenceService) -> None:
    files = service.get_log_files()
    for f in files:
        assert "session" in f
        assert "module" in f
        assert "file" in f
        assert "path" in f
        assert "size" in f


def test_get_log_files_correct_module(service: SequenceService) -> None:
    files = service.get_log_files()
    modules = {f["module"] for f in files}
    assert "chassis" in modules
    assert "lift" in modules


# --- read_log_file tests ---


def test_read_log_file_returns_content(service: SequenceService) -> None:
    lines = service.read_log_file("20260430_001/chassis/app.log")
    assert len(lines) == 3
    assert "INFO: Test log line 1" in lines[0]


def test_read_log_file_respects_line_limit(service: SequenceService) -> None:
    (service.get_log_base() / "20260430_001" / "chassis" / "big.log").write_text(
        "\n".join(f"line {i}" for i in range(200))
    )
    lines = service.read_log_file("20260430_001/chassis/big.log", lines=50)
    assert len(lines) == 50
    assert lines[-1] == "line 199"  # deque keeps last N


def test_read_log_file_default_line_limit(service: SequenceService) -> None:
    lines = service.read_log_file("20260430_001/chassis/app.log")
    assert len(lines) == 3


def test_read_log_file_supports_tail_offset(service: SequenceService) -> None:
    (service.get_log_base() / "20260430_001" / "chassis" / "big.log").write_text(
        "\n".join(f"line {i}" for i in range(200))
    )
    lines = service.read_log_file(
        "20260430_001/chassis/big.log",
        lines=3,
        offset_from_tail=2,
    )
    assert lines == ["line 195", "line 196", "line 197"]


def test_read_log_file_nonexistent_file(service: SequenceService) -> None:
    lines = service.read_log_file("nonexistent.log")
    assert len(lines) == 1
    assert "not found" in lines[0].lower()


# --- Path traversal protection ---


def test_read_log_file_blocks_dot_dot(service: SequenceService) -> None:
    lines = service.read_log_file("../etc/passwd")
    assert len(lines) == 1
    assert "directory traversal" in lines[0].lower()


def test_read_log_file_blocks_absolute_windows(service: SequenceService) -> None:
    lines = service.read_log_file("C:/Windows/System32/config/SAM")
    assert len(lines) == 1
    assert "absolute" in lines[0].lower()


def test_read_log_file_blocks_absolute_unix(service: SequenceService) -> None:
    lines = service.read_log_file("/etc/passwd")
    assert len(lines) == 1
    assert "invalid" in lines[0].lower() or "absolute" in lines[0].lower()


def test_read_log_file_blocks_complex_traversal(service: SequenceService) -> None:
    lines = service.read_log_file("20260430_001/../../../etc/passwd")
    assert len(lines) == 1
    assert "denied" in lines[0].lower() or "traversal" in lines[0].lower()


def test_read_log_file_not_a_file(service: SequenceService) -> None:
    lines = service.read_log_file("20260430_001")
    assert len(lines) == 1
    assert "not a file" in lines[0].lower()


# --- get_log_base ---


def test_get_log_base_returns_correct_path(service: SequenceService, log_dir: Path) -> None:
    base = service.get_log_base()
    assert base == log_dir