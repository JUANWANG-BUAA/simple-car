#!/usr/bin/env python3
"""
录制文件浏览模块
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from .utils import _log_warning


class RecordingFileBrowser:
    """录制文件浏览器"""

    def __init__(self, bag_path: str) -> None:
        self.bag_path: str = bag_path

    def _parse_folder_time(self, folder_name: str) -> tuple[float, str]:
        """从文件夹名解析时间，返回 (timestamp, time_str)"""
        try:
            dt = datetime.strptime(folder_name, '%Y-%m-%d_%H-%M')
            return dt.timestamp(), dt.strftime('%Y-%m-%d %H:%M')
        except ValueError:
            return 0.0, folder_name

    def get_recording_folders(self) -> list[dict[str, Any]]:
        """获取所有录制文件夹列表（按时间排序）"""
        try:
            base_path = Path(self.bag_path)
            if not base_path.exists():
                return []

            folders: list[dict[str, Any]] = []
            for folder in base_path.iterdir():
                if folder.is_dir() and '_' in folder.name:
                    try:
                        _ = folder.stat()
                        parsed_ts, parsed_str = self._parse_folder_time(folder.name)
                        folders.append({
                            'name': folder.name,
                            'path': str(folder),
                            'created': parsed_ts,
                            'created_str': parsed_str
                        })
                    except OSError:
                        continue

            folders.sort(key=lambda x: x['created'], reverse=True)
            return folders

        except Exception as e:
            _log_warning(f"Failed to get recording folders: {e}")
            return []

    def get_folder_contents(self, folder_name: str) -> dict[str, Any] | None:
        """获取指定文件夹的内容和大小信息"""
        try:
            base_path = Path(self.bag_path)
            folder_path = base_path / folder_name

            if not folder_path.resolve().is_relative_to(base_path.resolve()):
                _log_warning(f"Invalid folder path: {folder_name}")
                return None

            if not folder_path.exists() or not folder_path.is_dir():
                return None

            contents: list[dict[str, Any]] = []
            total_size = 0

            for item in sorted(folder_path.iterdir()):
                if item.is_dir():
                    size = self._calc_dir_size(item)
                    total_size += size

                    bag_files: list[dict[str, Any]] = []
                    if item.name == 'rosbag':
                        for bag in sorted(item.glob('*.bag*')):
                            bag_size = bag.stat().st_size
                            bag_files.append({
                                'name': bag.name,
                                'size': bag_size,
                                'size_str': self._format_size(bag_size),
                                'is_active': bag.name.endswith('.active')
                            })

                    contents.append({
                        'name': item.name,
                        'size': size,
                        'size_str': self._format_size(size),
                        'type': 'directory',
                        'bag_files': bag_files if bag_files else None
                    })

            return {
                'folder_name': folder_name,
                'path': str(folder_path),
                'total_size': total_size,
                'total_size_str': self._format_size(total_size),
                'contents': contents,
                'created': folder_path.stat().st_ctime
            }

        except Exception as e:
            _log_warning(f"Failed to get folder contents: {e}")
            return None

    def _calc_dir_size(self, path: Path) -> int:
        """计算目录总大小（字节）"""
        total = 0
        try:
            for item in path.rglob('*'):
                if item.is_file():
                    total += item.stat().st_size
        except OSError:
            pass
        return total

    def _format_size(self, size_bytes: int) -> str:
        """格式化文件大小显示"""
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f}K"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f}M"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.2f}G"

    def get_bag_files(self) -> list[str]:
        """获取bag文件列表"""
        try:
            base_path = Path(self.bag_path)
            files = sorted([f for f in base_path.rglob("*.bag") if f.is_file()])
            return [str(f) for f in files[-5:]]
        except OSError:
            return []
