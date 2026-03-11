#!/usr/bin/env python3
"""
测试第一个时间点云台强制移动功能
Test First Timepoint Gimbal Force Move Feature
"""

print("🎯 第一个时间点云台强制移动测试")
print("=" * 60)

print("\n🔍 问题分析:")
print("- 初始状态: yaw=0°, pitch=0°, roll=0°")
print("- 第一个时间点(t=0): yaw=0°, pitch=0°, roll=0°")
print("- 角度差值: Δyaw=0°, Δpitch=0°, Δroll=0°")
print("- 结果: 程序认为无需移动，跳过云台控制")

print("\n✅ 修复方案:")
print("1. 添加 force_move 参数到 move_gimbal_coordinated()")
print("2. 检测第一个时间点 (point.time == 0)")
print("3. 第一个时间点强制执行云台移动")
print("4. 即使角度差为0，也会发送控制命令到电机")

print("\n🎮 代码修改:")
print("- move_gimbal_coordinated(): 添加 force_move 参数和逻辑")
print("- execute_timeline_point(): 检测第一个时间点")
print("- move_gimbal_to(): 支持 force_move 参数传递")

print("\n📋 执行流程:")
print("1. 检测 point.time == 0 (第一个时间点)")
print("2. 设置 is_first_point = True")
print("3. 强制添加云台移动到 movements['gimbal']")
print("4. 调用 move_gimbal_coordinated() 时传递 force_move=True")
print("5. 即使角度差为0，也执行电机控制命令")

print("\n✅ 预期结果:")
print("- 第一个时间点: 云台电机会执行移动命令")
print("- 电机会移动到 yaw=0°, pitch=0°, roll=0° 位置")
print("- 后续时间点: 正常的角度差检测和移动")

print("\n🚀 测试命令:")
print("python3 sequence_executor.py SequenceExample.json --log-gimbal-on --log-motor-on")

print("\n📊 观察日志输出:")
print("🎯 检测到第一个时间点，强制执行云台移动")
print("🎭 [云台] 强制执行云台运动")
print("🎭 [云台] 协调移动: Δyaw=0.0°, Δpitch=0.0°, Δroll=0.0°")
print("🎭 [云台] 使用协调速度: yaw=X.XX°/s, pitch=X.XX°/s, roll=X.XX°/s")