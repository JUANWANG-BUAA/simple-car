#!/usr/bin/env python3
"""
统一日志系统使用示例
Unified Logging System Usage Examples
"""

import os
import sys

def test_command_line_usage():
    """演示命令行使用方法"""
    print("🎯 统一日志系统 - 命令行使用示例")
    print("=" * 60)
    
    print("\n📖 基本命令:")
    print("python3 sequence_executor.py SequenceExample.json")
    
    print("\n🎛️ 单独控制各模块日志:")
    print("python3 sequence_executor.py SequenceExample.json --log-lift-off      # 关闭升降日志")
    print("python3 sequence_executor.py SequenceExample.json --log-gimbal-off    # 关闭云台日志")
    print("python3 sequence_executor.py SequenceExample.json --log-vehicle-off   # 关闭车辆日志")
    print("python3 sequence_executor.py SequenceExample.json --log-common-off    # 关闭通用日志")
    print("python3 sequence_executor.py SequenceExample.json --log-can-off       # 关闭CAN通信日志")
    print("python3 sequence_executor.py SequenceExample.json --log-motor-off     # 关闭电机控制日志")
    
    print("\n🔇 静默模式:")
    print("python3 sequence_executor.py SequenceExample.json --log-quiet         # 只显示错误/成功/警告")
    print("python3 sequence_executor.py SequenceExample.json --log-all-off       # 关闭所有模块日志")
    
    print("\n🔍 调试模式:")
    print("python3 sequence_executor.py SequenceExample.json --debug             # 开启详细调试日志")
    
    print("\n🎪 组合使用:")
    print("python3 sequence_executor.py SequenceExample.json --log-can-off --log-common-off --debug")
    print("python3 sequence_executor.py SequenceExample.json --log-vehicle-off --log-gimbal-off")
    print("python3 sequence_executor.py SequenceExample.json --log-all-off --debug  # 只显示调试和错误信息")

def test_environment_variables():
    """演示环境变量使用方法"""
    print("\n🌍 环境变量使用示例:")
    print("=" * 60)
    
    print("\n📝 设置环境变量:")
    print("export LOG_LIFT_OFF=1           # 关闭升降日志")
    print("export LOG_GIMBAL_OFF=1         # 关闭云台日志")
    print("export LOG_VEHICLE_OFF=1        # 关闭车辆日志")
    print("export LOG_COMMON_OFF=1         # 关闭通用日志")
    print("export LOG_CAN_OFF=1            # 关闭CAN通信日志")
    print("export LOG_MOTOR_OFF=1          # 关闭电机控制日志")
    print("export LOG_ALL_OFF=1            # 关闭所有模块日志")
    print("export LOG_QUIET=1              # 静默模式")
    print("export DEBUG=1                  # 调试模式")
    
    print("\n🏃 运行程序:")
    print("python3 sequence_executor.py SequenceExample.json")
    
    print("\n🧹 清除环境变量:")
    print("unset LOG_LIFT_OFF LOG_GIMBAL_OFF LOG_VEHICLE_OFF")
    print("unset LOG_COMMON_OFF LOG_CAN_OFF LOG_MOTOR_OFF")
    print("unset LOG_ALL_OFF LOG_QUIET DEBUG")

def test_scenarios():
    """演示实际使用场景"""
    print("\n🎬 实际使用场景:")
    print("=" * 60)
    
    scenarios = [
        {
            "name": "🔧 调试升降系统问题",
            "command": "python3 sequence_executor.py SequenceExample.json --log-gimbal-off --log-vehicle-off --log-can-off --debug",
            "description": "只显示升降、电机、通用和调试日志"
        },
        {
            "name": "🚗 调试车辆控制问题", 
            "command": "python3 sequence_executor.py SequenceExample.json --log-lift-off --log-gimbal-off --log-motor-off --debug",
            "description": "只显示车辆、CAN、通用和调试日志"
        },
        {
            "name": "🎭 调试云台问题",
            "command": "python3 sequence_executor.py SequenceExample.json --log-lift-off --log-vehicle-off --log-can-off --debug",
            "description": "只显示云台、电机、通用和调试日志"
        },
        {
            "name": "📡 调试CAN通信问题",
            "command": "python3 sequence_executor.py SequenceExample.json --log-all-off --log-can-off --debug",
            "description": "只显示CAN通信和调试日志（注意：--log-can-off 被 --log-all-off 覆盖后重新启用）"
        },
        {
            "name": "🏭 生产环境监控",
            "command": "python3 sequence_executor.py SequenceExample.json --log-quiet",
            "description": "只显示错误、成功、警告信息"
        },
        {
            "name": "📊 完整监控",
            "command": "python3 sequence_executor.py SequenceExample.json --debug",
            "description": "显示所有日志包括详细调试信息"
        },
        {
            "name": "🔇 最小化输出",
            "command": "python3 sequence_executor.py SequenceExample.json --log-all-off",
            "description": "只显示错误、成功、警告信息"
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{i}. {scenario['name']}")
        print(f"   命令: {scenario['command']}")
        print(f"   说明: {scenario['description']}")

def test_module_integration():
    """演示模块集成"""
    print("\n🔗 模块集成说明:")
    print("=" * 60)
    
    modules = [
        {
            "file": "upDown.py",
            "logs": "🏗️[升降] + 📡[CAN] + 🔍[调试]",
            "description": "升降机控制 + CAN通信"
        },
        {
            "file": "damiao.py", 
            "logs": "🎭[云台] + ⚙️[电机] + 📡[CAN] + 🔍[调试]",
            "description": "云台电机控制"
        },
        {
            "file": "vehicleCtl.py",
            "logs": "🚗[车辆] + 📡[CAN] + 🔍[调试]", 
            "description": "车辆运动控制"
        },
        {
            "file": "sequence_executor.py",
            "logs": "🎯[系统] + 所有模块日志",
            "description": "序列执行协调器"
        },
        {
            "file": "logging_system.py",
            "logs": "日志配置和管理",
            "description": "统一日志系统核心"
        }
    ]
    
    print("\n📂 各模块的日志类型:")
    for module in modules:
        print(f"   {module['file']:<20} → {module['logs']}")
        print(f"   {'描述:':<20}   {module['description']}")
        print()

def main():
    """主函数"""
    print("🎉 统一日志系统完整指南")
    print("=" * 60)
    print("所有模块 (upDown.py, damiao.py, vehicleCtl.py, sequence_executor.py)")
    print("现在都使用统一的日志系统，支持灵活的开关控制！")
    
    # 命令行使用示例
    test_command_line_usage()
    
    # 环境变量使用示例
    test_environment_variables()
    
    # 实际使用场景
    test_scenarios()
    
    # 模块集成说明
    test_module_integration()
    
    print("\n✨ 特性总结:")
    print("=" * 60)
    print("✅ 统一的日志接口 - 所有模块使用相同的日志函数")
    print("✅ 灵活的开关控制 - 可以精确控制每个模块的日志输出")
    print("✅ 命令行参数支持 - 通过参数动态控制日志")
    print("✅ 环境变量支持 - 通过环境变量配置默认行为")
    print("✅ 组合使用 - 可以任意组合不同的日志开关")
    print("✅ 调试友好 - 专门的调试日志级别")
    print("✅ 生产就绪 - 静默模式适合生产环境")
    
    print("\n🚀 开始使用:")
    print("python3 sequence_executor.py SequenceExample.json --help")

if __name__ == "__main__":
    main()