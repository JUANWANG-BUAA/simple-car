"""传感器管理器模块 - 单例API"""

from sensor_manager_module.sensor_manager import SensorManager

# 全局单例（使用源代码原始路径）
manager = SensorManager(
    workspace="/home/nvidia/Documents/camera/src",
    bag_path="/home/nvidia/Documents/camera/kitti_data",
    ros_path="/opt/ros/melodic/setup.bash",
)

__all__ = ["manager"]
