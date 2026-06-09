"""Log file access service extracted from HardwareManager."""

from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Any


class LogService:
    """Provide safe access to backend log files."""

    def __init__(self, project_root: Path) -> None:
        self._project_root = project_root

    def get_log_base(self) -> Path:
        return self._project_root / "log_file"

    def get_log_files(self) -> list[dict[str, Any]]:
        log_base = self.get_log_base()
        if not log_base.exists():
            return []

        files: list[dict[str, Any]] = []
        for log_file in log_base.rglob("*.log"):
            rel_path = log_file.relative_to(log_base)
            parts = list(rel_path.parts)

            if len(parts) >= 2:
                session = parts[-3] if len(parts) >= 3 else parts[0]
                module = parts[-2]
                files.append(
                    {
                        "session": session,
                        "module": module,
                        "file": log_file.name,
                        "path": str(rel_path).replace("\\", "/"),
                        "size": log_file.stat().st_size,
                    }
                )

        files.sort(key=lambda x: x["session"], reverse=True)
        return files[:100]

    def read_log_file(
        self,
        path: str,
        lines: int = 100,
        offset_from_tail: int = 0,
    ) -> list[str]:
        if ".." in path or path.startswith("/") or path.startswith("\\"):
            return ["Error: Invalid path - directory traversal detected"]

        try:
            rel_path = Path(path)
            if rel_path.is_absolute():
                return ["Error: Absolute paths are not allowed"]
        except Exception as e:
            return [f"Error: Invalid path format - {e}"]

        log_base = self.get_log_base().resolve()
        full_path = (log_base / rel_path).resolve()

        try:
            full_path.relative_to(log_base)
        except ValueError:
            return ["Error: Access denied - path outside log directory"]

        if not full_path.exists():
            return ["Error: File not found"]

        if not full_path.is_file():
            return ["Error: Not a file"]

        try:
            safe_lines = max(1, min(int(lines), 5000))
            safe_offset = max(0, int(offset_from_tail))
            window = safe_lines + safe_offset
            result = deque(maxlen=window)
            with open(full_path, "r", encoding="utf-8") as f:
                for line in f:
                    result.append(line.rstrip("\n"))
            items = list(result)
            if safe_offset:
                end = max(0, len(items) - safe_offset)
                start = max(0, end - safe_lines)
                return items[start:end]
            return items[-safe_lines:]
        except Exception as e:
            return [f"Error reading log: {e}"]
