#!/usr/bin/env python3
"""
序列执行器日志控制使用说明
Logging Control Usage Guide for Sequence Executor
"""

print("""
🎯 序列执行器日志控制系统使用指南
=====================================

📋 日志类型说明:
- 🏗️ [升降] : 升降系统相关日志
- 🎭 [云台] : 云台/平台系统相关日志  
- 🚗 [车辆] : 车辆系统相关日志
- 🎯 [系统] : 通用系统日志
- 🔍 [调试] : 详细调试信息
- ❌ [错误] : 错误信息（总是显示）
- ✅ [成功] : 成功信息（总是显示）
- ⚠️ [警告] : 警告信息（总是显示）

📜 命令行使用方法:

1️⃣ 基本运行（显示所有日志）:
   python3 sequence_executor.py SequenceExample.json

2️⃣ 关闭特定系统日志:
   python3 sequence_executor.py SequenceExample.json --log-lift-off
   python3 sequence_executor.py SequenceExample.json --log-gimbal-off
   python3 sequence_executor.py SequenceExample.json --log-vehicle-off
   python3 sequence_executor.py SequenceExample.json --log-common-off

3️⃣ 静默模式（只显示错误/成功/警告）:
   python3 sequence_executor.py SequenceExample.json --log-quiet
   # 或者
   python3 sequence_executor.py SequenceExample.json --log-all-off

4️⃣ 开启调试模式:
   python3 sequence_executor.py SequenceExample.json --debug

5️⃣ 组合使用（只看车辆和升降，开启调试）:
   python3 sequence_executor.py SequenceExample.json --log-gimbal-off --log-common-off --debug

6️⃣ 只看升降系统（关闭其他模块）:
   python3 sequence_executor.py SequenceExample.json --log-gimbal-off --log-vehicle-off --log-common-off

7️⃣ 只看车辆系统（关闭其他模块）:
   python3 sequence_executor.py SequenceExample.json --log-lift-off --log-gimbal-off --log-common-off

8️⃣ 只看云台系统（关闭其他模块）:
   python3 sequence_executor.py SequenceExample.json --log-lift-off --log-vehicle-off --log-common-off

🎛️ 实际使用场景:

🔧 调试升降系统问题:
   python3 sequence_executor.py SequenceExample.json --log-gimbal-off --log-vehicle-off --debug

🚗 调试车辆控制问题:
   python3 sequence_executor.py SequenceExample.json --log-lift-off --log-gimbal-off --debug

🎭 调试云台同步问题:
   python3 sequence_executor.py SequenceExample.json --log-lift-off --log-vehicle-off --debug

🏁 生产环境运行（最少日志）:
   python3 sequence_executor.py SequenceExample.json --log-quiet

📊 监控所有系统（详细日志）:
   python3 sequence_executor.py SequenceExample.json --debug

💡 提示:
- 错误、成功、警告日志始终显示，无法关闭
- 调试日志默认关闭，需要用 --debug 开启
- 可以组合多个日志控制参数
- 日志配置会在程序启动时显示

🚀 快速开始:
1. 正常运行: python3 sequence_executor.py SequenceExample.json
2. 静默运行: python3 sequence_executor.py SequenceExample.json --log-quiet  
3. 调试模式: python3 sequence_executor.py SequenceExample.json --debug
""")

# 展示日志输出示例
print("\n📝 日志输出示例:")
print("-" * 50)
print("🏗️ [升降] 开始移动: 0.00m → 0.50m")
print("🎭 [云台] 开始移动: yaw=0°, pitch=0°, roll=0°")
print("🚗 [车辆] 开始移动: 速度=2.0m/s, 方向=forward, 转向=0°")
print("🎯 [系统] 开始执行序列...")
print("🔍 [调试] 协调参数: 速度=800, 持续时间=10.0s")
print("✅ [成功] 车辆控制器初始化成功")
print("⚠️ [警告] 未找到upDown模块，升降功能将被禁用")
print("❌ [错误] 车辆移动失败: CAN总线连接错误")
print("-" * 50)

print("\n🎉 现在您可以根据需要选择显示哪些日志了！")