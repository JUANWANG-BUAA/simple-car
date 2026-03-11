#!/usr/bin/env python3
"""
详细日志控制测试和使用指南
Detailed Log Control Test and Usage Guide
"""

print("🎛️ 详细日志控制功能")
print("=" * 60)

print("\n✅ 新增功能:")
print("1. 升降详细日志控制 (--log-lift-detail-off)")
print("2. 车辆详细日志控制 (--log-vehicle-detail-off)")

print("\n🔍 问题解决:")
print("原始日志过于冗长:")
print("  📍 位置反馈: 460849 (原始: 31080700)")
print("  🔍 执行QUERY")
print("  当前: 460849，目标: -1203217")
print("  ↰ 左转 - 速度: 0.2 m/s, 转向角: 25°, 时间: 0.1秒")
print("  ...")

print("\n💡 解决方案:")
print("- 升降位置反馈 → log_lift_detail()")
print("- 车辆转向详情 → log_vehicle_detail()")
print("- 可通过命令行参数控制")

print("\n🎮 使用方法:")
print("=" * 60)

print("\n1. 默认行为（显示所有日志）:")
print("python3 sequence_executor.py SequenceExample.json")

print("\n2. 关闭升降详细日志:")
print("python3 sequence_executor.py SequenceExample.json --log-lift-detail-off")

print("\n3. 关闭车辆详细日志:")
print("python3 sequence_executor.py SequenceExample.json --log-vehicle-detail-off")

print("\n4. 关闭所有详细日志:")
print("python3 sequence_executor.py SequenceExample.json --log-lift-detail-off --log-vehicle-detail-off")

print("\n5. 只保留基本日志:")
print("python3 sequence_executor.py SequenceExample.json --log-lift-detail-off --log-vehicle-detail-off --log-can-off --log-debug-off")

print("\n6. 静默模式（只显示重要信息）:")
print("python3 sequence_executor.py SequenceExample.json --log-all-off")

print("\n📊 日志层级:")
print("=" * 60)
print("🏗️ [升降] - 升降系统基本日志")
print("📍 [升降详细] - 位置反馈、查询等详细信息")
print("🚗 [车辆] - 车辆系统基本日志") 
print("🎯 [车辆详细] - 转向、速度等详细信息")
print("🎭 [云台] - 云台系统日志")
print("⚙️ [电机] - 电机控制日志")
print("📡 [CAN] - CAN通信日志")

print("\n⚠️ 建议配置:")
print("=" * 60)
print("🎯 调试模式: python3 sequence_executor.py SequenceExample.json --debug")
print("🔇 安静模式: python3 sequence_executor.py SequenceExample.json --log-lift-detail-off --log-vehicle-detail-off")
print("🚀 生产模式: python3 sequence_executor.py SequenceExample.json --log-all-off")

print("\n✅ 效果预期:")
print("使用 --log-lift-detail-off 和 --log-vehicle-detail-off 后，")
print("冗长的位置反馈和转向详情将不再显示，")
print("只保留重要的状态变化和错误信息。")