#!/usr/bin/env python3
"""
统一日志系统 - 为所有模块提供可控的日志输出
Unified Logging System - Provides controllable logging output for all modules
"""

import sys
import os

class LogConfig:
    """日志配置类 - 控制不同模块的日志输出"""
    def __init__(self):
        self.lift_log = True      # 升降系统日志
        self.lift_detail_log = True  # 升降系统详细日志（位置反馈等）
        self.gimbal_log = True    # 云台/平台系统日志
        self.vehicle_log = True   # 车辆系统日志
        self.vehicle_detail_log = True  # 车辆系统详细日志（转向详情等）
        self.common_log = True    # 通用系统日志
        self.debug_log = False    # 调试详细日志
        self.can_log = True       # CAN通信日志
        self.motor_log = True     # 电机控制日志
    
    def set_all(self, enabled: bool):
        """设置所有日志开关"""
        self.lift_log = enabled
        self.lift_detail_log = enabled
        self.gimbal_log = enabled
        self.vehicle_log = enabled
        self.vehicle_detail_log = enabled
        self.common_log = enabled
        self.can_log = enabled
        self.motor_log = enabled
    
    def set_lift(self, enabled: bool):
        """设置升降系统日志"""
        self.lift_log = enabled
    
    def set_lift_detail(self, enabled: bool):
        """设置升降系统详细日志（位置反馈等）"""
        self.lift_detail_log = enabled
    
    def set_gimbal(self, enabled: bool):
        """设置云台系统日志"""
        self.gimbal_log = enabled
    
    def set_vehicle(self, enabled: bool):
        """设置车辆系统日志"""
        self.vehicle_log = enabled
    
    def set_vehicle_detail(self, enabled: bool):
        """设置车辆系统详细日志（转向详情等）"""
        self.vehicle_detail_log = enabled
    
    def set_common(self, enabled: bool):
        """设置通用系统日志"""
        self.common_log = enabled
    
    def set_debug(self, enabled: bool):
        """设置调试日志"""
        self.debug_log = enabled
    
    def set_can(self, enabled: bool):
        """设置CAN通信日志"""
        self.can_log = enabled
    
    def set_motor(self, enabled: bool):
        """设置电机控制日志"""
        self.motor_log = enabled

# 全局日志配置实例
log_config = LogConfig()

def log_lift(message: str):
    """升降系统日志"""
    if log_config.lift_log:
        print(f"🏗️ [升降] {message}")

def log_lift_detail(message: str):
    """升降系统详细日志（位置反馈等）"""
    if log_config.lift_detail_log:
        print(f"📍 [升降详细] {message}")

def log_gimbal(message: str):
    """云台/平台系统日志"""
    if log_config.gimbal_log:
        print(f"🎭 [云台] {message}")

def log_vehicle(message: str):
    """车辆系统日志"""
    if log_config.vehicle_log:
        print(f"🚗 [车辆] {message}")

def log_vehicle_detail(message: str):
    """车辆系统详细日志（转向详情等）"""
    if log_config.vehicle_detail_log:
        print(f"🎯 [车辆详细] {message}")

def log_common(message: str):
    """通用系统日志"""
    if log_config.common_log:
        print(f"🎯 [系统] {message}")

def log_debug(message: str):
    """调试日志"""
    if log_config.debug_log:
        print(f"🔍 [调试] {message}")

def log_can(message: str):
    """CAN通信日志"""
    if log_config.can_log:
        print(f"📡 [CAN] {message}")

def log_motor(message: str):
    """电机控制日志"""
    if log_config.motor_log:
        print(f"⚙️ [电机] {message}")

def log_error(message: str):
    """错误日志（总是显示）"""
    print(f"❌ [错误] {message}")

def log_success(message: str):
    """成功日志（总是显示）"""
    print(f"✅ [成功] {message}")

def log_warning(message: str):
    """警告日志（总是显示）"""
    print(f"⚠️ [警告] {message}")

def log_info(message: str):
    """信息日志（总是显示）"""
    print(f"ℹ️ [信息] {message}")

def show_log_config():
    """显示当前日志配置"""
    print("📊 当前日志配置:")
    print(f"   🏗️ 升降系统: {'✅ 开启' if log_config.lift_log else '❌ 关闭'}")
    print(f"   🎭 云台系统: {'✅ 开启' if log_config.gimbal_log else '❌ 关闭'}")
    print(f"   🚗 车辆系统: {'✅ 开启' if log_config.vehicle_log else '❌ 关闭'}")
    print(f"   🎯 通用系统: {'✅ 开启' if log_config.common_log else '❌ 关闭'}")
    print(f"   📡 CAN通信: {'✅ 开启' if log_config.can_log else '❌ 关闭'}")
    print(f"   ⚙️ 电机控制: {'✅ 开启' if log_config.motor_log else '❌ 关闭'}")
    print(f"   🔍 调试信息: {'✅ 开启' if log_config.debug_log else '❌ 关闭'}")

def configure_logs_from_args():
    """从命令行参数配置日志"""
    # 检查命令行参数中的日志控制选项
    if '--log-lift-off' in sys.argv:
        log_config.set_lift(False)
    if '--log-lift-detail-off' in sys.argv:
        log_config.set_lift_detail(False)
    if '--log-gimbal-off' in sys.argv:
        log_config.set_gimbal(False)
    if '--log-vehicle-off' in sys.argv:
        log_config.set_vehicle(False)
    if '--log-vehicle-detail-off' in sys.argv:
        log_config.set_vehicle_detail(False)
    if '--log-common-off' in sys.argv:
        log_config.set_common(False)
    if '--log-can-off' in sys.argv:
        log_config.set_can(False)
    if '--log-motor-off' in sys.argv:
        log_config.set_motor(False)
    if '--log-all-off' in sys.argv:
        log_config.set_all(False)
    if '--debug' in sys.argv:
        log_config.set_debug(True)
    if '--log-quiet' in sys.argv:
        # 静默模式：只显示错误和成功信息
        log_config.set_all(False)

def configure_logs_from_env():
    """从环境变量配置日志"""
    if os.getenv('LOG_LIFT_OFF'):
        log_config.set_lift(False)
    if os.getenv('LOG_GIMBAL_OFF'):
        log_config.set_gimbal(False)
    if os.getenv('LOG_VEHICLE_OFF'):
        log_config.set_vehicle(False)
    if os.getenv('LOG_COMMON_OFF'):
        log_config.set_common(False)
    if os.getenv('LOG_CAN_OFF'):
        log_config.set_can(False)
    if os.getenv('LOG_MOTOR_OFF'):
        log_config.set_motor(False)
    if os.getenv('LOG_ALL_OFF'):
        log_config.set_all(False)
    if os.getenv('DEBUG'):
        log_config.set_debug(True)
    if os.getenv('LOG_QUIET'):
        log_config.set_all(False)

# 自动配置日志（如果是直接运行或导入时）
def auto_configure_logs():
    """自动配置日志系统"""
    # 首先从环境变量配置
    configure_logs_from_env()
    # 然后从命令行参数配置（优先级更高）
    configure_logs_from_args()

# 当模块被导入时自动配置
auto_configure_logs()

if __name__ == "__main__":
    # 测试日志系统
    print("🧪 测试统一日志系统")
    print("=" * 50)
    
    # 显示当前配置
    show_log_config()
    print()
    
    # 测试所有日志类型
    log_lift("这是升降系统测试消息")
    log_gimbal("这是云台系统测试消息")
    log_vehicle("这是车辆系统测试消息")
    log_common("这是通用系统测试消息")
    log_can("这是CAN通信测试消息")
    log_motor("这是电机控制测试消息")
    log_debug("这是调试测试消息")
    log_error("这是错误测试消息")
    log_success("这是成功测试消息")
    log_warning("这是警告测试消息")
    log_info("这是信息测试消息")
    
    print("\n✅ 日志系统测试完成")