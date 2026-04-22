#!/usr/bin/env python3
"""
传感器管理器数据模型
"""
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict


@dataclass
class ProcessInfo:
    """进程信息"""
    pid: Optional[int] = None
    pgid: Optional[int] = None
    name: str = ""
    alive: bool = False
    start_time: Optional[float] = None
    
    def to_dict(self) -> dict:
        return {
            'pid': self.pid,
            'pgid': self.pgid,
            'name': self.name,
            'alive': self.alive,
            'start_time': self.start_time
        }


@dataclass
class SensorNodeInfo:
    """传感器节点信息"""
    name: str
    package: str
    launch: str
    status: 'SensorStatus'
    process: ProcessInfo
    topics: Optional[List[str]] = None
    
    def __post_init__(self):
        if self.topics is None:
            self.topics = []
    
    def to_dict(self) -> dict:
        return {
            'name': self.name,
            'package': self.package,
            'launch': self.launch,
            'status': self.status.value,
            'process': self.process.to_dict(),
            'topics': self.topics
        }


@dataclass
class SystemResources:
    """系统资源使用情况"""
    cpu_percent: float = 0.0
    memory_percent: float = 0.0
    memory_used_gb: float = 0.0
    memory_total_gb: float = 0.0
    disk_percent: float = 0.0
    disk_used_gb: float = 0.0
    disk_total_gb: float = 0.0
    
    def to_dict(self) -> dict:
        return {
            'cpu_percent': round(self.cpu_percent, 1),
            'memory_percent': round(self.memory_percent, 1),
            'memory_used_gb': round(self.memory_used_gb, 2),
            'memory_total_gb': round(self.memory_total_gb, 2),
            'disk_percent': round(self.disk_percent, 1),
            'disk_used_gb': round(self.disk_used_gb, 2),
            'disk_total_gb': round(self.disk_total_gb, 2)
        }


@dataclass
class SensorManagerState:
    """传感器管理器完整状态"""
    mode: str  # 'real' or 'simulation'
    available: bool  # 是否可用
    roscore: ProcessInfo
    nodes: Dict[str, SensorNodeInfo]
    record_status: str
    record_process: ProcessInfo
    replay_process: ProcessInfo
    bag_files: List[str]
    error_message: Optional[str] = None
    ros_nodes: List[Dict] = None  # ROS节点树形结构
    ros_topics: List[Dict] = None  # ROS话题列表
    system_resources: SystemResources = None  # 系统资源使用情况
    
    def to_dict(self) -> dict:
        return {
            'mode': self.mode,
            'available': self.available,
            'roscore': self.roscore.to_dict(),
            'nodes': {k: v.to_dict() for k, v in self.nodes.items()},
            'record_status': self.record_status,
            'record_process': self.record_process.to_dict(),
            'replay_process': self.replay_process.to_dict(),
            'bag_files': self.bag_files,
            'error_message': self.error_message,
            'ros_nodes': self.ros_nodes or [],
            'ros_topics': self.ros_topics or [],
            'system_resources': self.system_resources.to_dict() if self.system_resources else None
        }
