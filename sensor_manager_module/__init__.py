"""传感器管理器模块 - 单例API

使用示例:
    from sensor_manager_module import get_sensor_manager
    
    sensors = get_sensor_manager()
    sensors.start()  # 启动所有传感器
    sensors.record()  # 开始录制
    sensors.stop()  # 停止所有传感器
"""

from .sensor_manager_v2 import (
    SensorManagerV2,
    SensorStatus,
    RecordStatus,
    ProcessInfo,
    SensorNodeInfo,
    SensorManagerState,
    get_sensor_manager,
    reset_sensor_manager,
    set_sensor_logger,
)

# 全局单例
_manager: SensorManagerV2 | None = None


def get_manager() -> SensorManagerV2:
    """获取全局传感器管理器单例"""
    global _manager
    if _manager is None:
        _manager = SensorManagerV2()
    return _manager


# 向后兼容的导出
SensorManager = SensorManagerV2
manager = get_manager()

__all__ = [
    "SensorManagerV2",
    "SensorManager",
    "SensorStatus",
    "RecordStatus",
    "ProcessInfo",
    "SensorNodeInfo",
    "SensorManagerState",
    "get_sensor_manager",
    "get_manager",
    "reset_sensor_manager",
    "set_sensor_logger",
    "manager",
]
