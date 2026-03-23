#!/usr/bin/env python3
"""
录制文件浏览模块
"""
import time
from pathlib import Path
from typing import List, Dict, Optional
from .utils import _log_warning


class RecordingFileBrowser:
    """录制文件浏览器"""
    
    def __init__(self, bag_path: str):
        self.bag_path = bag_path
    
    def _parse_folder_time(self, folder_name: str) -> tuple:
        """从文件夹名解析时间，返回 (timestamp, time_str)"""
        try:
            # 格式: 2025-11-04_15-00
            from datetime import datetime
            dt = datetime.strptime(folder_name, '%Y-%m-%d_%H-%M')
            return dt.timestamp(), dt.strftime('%Y-%m-%d %H:%M')
        except ValueError:
            # 解析失败，返回当前时间
            now = time.time()
            return now, time.strftime('%Y-%m-%d %H:%M', time.localtime(now))
    
    def get_recording_folders(self) -> List[Dict]:
        """获取所有录制文件夹列表（按时间排序）"""
        try:
            base_path = Path(self.bag_path)
            if not base_path.exists():
                return []
            
            folders = []
            for folder in base_path.iterdir():
                if folder.is_dir() and '_' in folder.name:
                    try:
                        stat = folder.stat()
                        # 从文件夹名解析时间
                        parsed_ts, parsed_str = self._parse_folder_time(folder.name)
                        folders.append({
                            'name': folder.name,
                            'path': str(folder),
                            'created': parsed_ts,  # 使用解析的时间戳用于排序
                            'created_str': parsed_str  # 使用解析的时间字符串
                        })
                    except OSError:
                        continue
            
            # 按解析的时间倒序（最新的在前）
            folders.sort(key=lambda x: x['created'], reverse=True)
            return folders
            
        except (OSError, RuntimeError) as e:
            _log_warning(f"Failed to get recording folders: {e}")
            return []
    
    def get_folder_contents(self, folder_name: str) -> Optional[Dict]:
        """获取指定文件夹的内容和大小信息"""
        try:
            base_path = Path(self.bag_path)
            folder_path = base_path / folder_name
            
            # 安全检查：确保路径在 bag_path 下
            if not str(folder_path.resolve()).startswith(str(base_path.resolve())):
                _log_warning(f"Invalid folder path: {folder_name}")
                return None
            
            if not folder_path.exists() or not folder_path.is_dir():
                return None
            
            # 获取子目录信息
            contents = []
            total_size = 0
            
            for item in sorted(folder_path.iterdir()):
                if item.is_dir():
                    # 计算目录大小
                    size = self._calc_dir_size(item)
                    total_size += size
                    
                    # 特殊处理 rosbag 目录，列出 bag 文件
                    bag_files = []
                    if item.name == 'rosbag':
                        for bag in sorted(item.glob('*.bag*')):  # 包括 .bag.active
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
            
        except (OSError, RuntimeError) as e:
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
    
    def get_bag_files(self) -> List[str]:
        """获取bag文件列表"""
        try:
            base_path = Path(self.bag_path)
            files = sorted([f for f in base_path.rglob("*.bag") if f.is_file()])
            return [str(f) for f in files[-5:]]  # 最近5个
        except OSError:
            return []
