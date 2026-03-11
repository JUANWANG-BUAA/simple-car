#!/usr/bin/env python3
"""
日志系统测试脚本
Test script for the logging system in sequence_executor.py
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入日志函数
from sequence_executor import (
    log_config, log_lift, log_gimbal, log_vehicle, log_common, 
    log_debug, log_error, log_success, log_warning, show_log_config
)

def test_all_logs():
    """测试所有类型的日志"""
    print("🧪 测试所有日志类型:")
    print("-" * 50)
    
    log_lift("这是升降系统日志")
    log_gimbal("这是云台系统日志")
    log_vehicle("这是车辆系统日志")
    log_common("这是通用系统日志")
    log_debug("这是调试日志")
    log_error("这是错误日志")
    log_success("这是成功日志")
    log_warning("这是警告日志")
    
    print("-" * 50)

def test_selective_logging():
    """测试选择性日志控制"""
    print("\n🎛️ 测试选择性日志控制:")
    
    # 测试1: 关闭升降日志
    print("\n1️⃣ 关闭升降系统日志:")
    log_config.set_lift(False)
    show_log_config()
    test_all_logs()
    
    # 测试2: 关闭车辆日志
    print("\n2️⃣ 关闭车辆系统日志:")
    log_config.set_lift(True)  # 重新开启升降日志
    log_config.set_vehicle(False)
    show_log_config()
    test_all_logs()
    
    # 测试3: 开启调试日志
    print("\n3️⃣ 开启调试日志:")
    log_config.set_vehicle(True)  # 重新开启车辆日志
    log_config.set_debug(True)
    show_log_config()
    test_all_logs()
    
    # 测试4: 静默模式
    print("\n4️⃣ 静默模式（关闭所有模块日志）:")
    log_config.set_all(False)
    log_config.set_debug(False)
    show_log_config()
    test_all_logs()
    
    # 恢复所有日志
    print("\n5️⃣ 恢复所有日志:")
    log_config.set_all(True)
    show_log_config()
    test_all_logs()

def test_command_line_args():
    """测试命令行参数解析"""
    print("\n📜 命令行参数使用示例:")
    print("python3 sequence_executor.py SequenceExample.json --log-lift-off     # 关闭升降日志")
    print("python3 sequence_executor.py SequenceExample.json --log-vehicle-off  # 关闭车辆日志")
    print("python3 sequence_executor.py SequenceExample.json --log-gimbal-off   # 关闭云台日志")
    print("python3 sequence_executor.py SequenceExample.json --log-common-off   # 关闭通用日志")
    print("python3 sequence_executor.py SequenceExample.json --log-all-off      # 关闭所有模块日志")
    print("python3 sequence_executor.py SequenceExample.json --log-quiet        # 静默模式")
    print("python3 sequence_executor.py SequenceExample.json --debug            # 开启调试日志")
    print("python3 sequence_executor.py SequenceExample.json --log-vehicle-off --debug  # 组合使用")

def main():
    """主测试函数"""
    print("🎯 序列执行器日志系统测试")
    print("=" * 60)
    
    # 显示初始配置
    print("📊 初始日志配置:")
    show_log_config()
    
    # 测试所有日志
    test_all_logs()
    
    # 测试选择性日志
    test_selective_logging()
    
    # 显示命令行使用方法
    test_command_line_args()
    
    print("\n✅ 日志系统测试完成!")
    print("\n💡 提示:")
    print("- 错误、成功、警告日志总是显示")
    print("- 调试日志默认关闭，需要用 --debug 参数开启")
    print("- 可以组合使用多个日志控制参数")

if __name__ == "__main__":
    main()