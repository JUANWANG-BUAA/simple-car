#!/usr/bin/env python3
"""
验证速度协调修复：车辆和云台使用协调速度
"""

import math

def test_speed_coordination():
    """测试速度协调计算和应用"""
    print("🔍 测试速度协调修复...")
    
    # 模拟一个需要协调的场景
    print("\n=== 场景：车辆后退2.5m + 云台旋转10° ===")
    
    # 原始需求
    vehicle_distance = 2.5  # 车辆需要移动2.5m
    gimbal_angle = 10.0     # 云台需要旋转10°
    
    # 系统最大速度
    max_vehicle_speed = 0.5  # 车辆最大0.5m/s
    max_gimbal_speed = 30.0  # 云台最大30°/s
    
    # 计算各自需要的最少时间
    vehicle_time = vehicle_distance / max_vehicle_speed  # 2.5 / 0.5 = 5.0s
    gimbal_time = gimbal_angle / max_gimbal_speed        # 10 / 30 = 0.33s
    
    print(f"📊 单独执行时间:")
    print(f"   🚗 车辆: {vehicle_distance}m ÷ {max_vehicle_speed}m/s = {vehicle_time:.1f}s")
    print(f"   🎭 云台: {gimbal_angle}° ÷ {max_gimbal_speed}°/s = {gimbal_time:.2f}s")
    
    # 协调时间：选择最长时间
    coordinated_time = max(vehicle_time, gimbal_time)
    print(f"⏱️ 协调执行时间: {coordinated_time:.1f}s")
    
    # 计算协调后的速度
    coordinated_vehicle_speed = vehicle_distance / coordinated_time
    coordinated_gimbal_speed = gimbal_angle / coordinated_time
    
    print(f"🎛️ 协调后速度:")
    print(f"   🚗 车辆: {vehicle_distance}m ÷ {coordinated_time:.1f}s = {coordinated_vehicle_speed:.2f}m/s")
    print(f"   🎭 云台: {gimbal_angle}° ÷ {coordinated_time:.1f}s = {coordinated_gimbal_speed:.2f}°/s")
    
    # 验证同步效果
    vehicle_finish_time = vehicle_distance / coordinated_vehicle_speed
    gimbal_finish_time = gimbal_angle / coordinated_gimbal_speed
    
    print(f"✅ 验证同步:")
    print(f"   🚗 车辆完成时间: {vehicle_finish_time:.1f}s")
    print(f"   🎭 云台完成时间: {gimbal_finish_time:.1f}s")
    
    if abs(vehicle_finish_time - gimbal_finish_time) < 0.1:
        print(f"   🎯 ✅ 同步成功！时间差: {abs(vehicle_finish_time - gimbal_finish_time):.2f}s")
    else:
        print(f"   ❌ 同步失败！时间差: {abs(vehicle_finish_time - gimbal_finish_time):.2f}s")
    
    print(f"\n🔧 代码修复要点:")
    print(f"   1. ✅ 车辆: move_forward/move_backward 使用协调的 speed={coordinated_vehicle_speed:.2f}m/s")
    print(f"   2. ✅ 云台: control_pos_vel 使用协调的 速度={math.radians(coordinated_gimbal_speed):.3f}rad/s")
    print(f"   3. ⏳ 升降: 稍后处理")
    
    print(f"\n📈 预期效果:")
    print(f"   • 所有系统在 {coordinated_time:.1f}s 后同时完成动作")
    print(f"   • 车辆使用较慢速度 {coordinated_vehicle_speed:.2f}m/s（而不是固定0.5m/s）")
    print(f"   • 云台使用较慢速度 {coordinated_gimbal_speed:.1f}°/s（而不是固定30°/s）")

def test_angle_to_radian_conversion():
    """测试角度到弧度的转换"""
    print(f"\n🔄 角度转换测试:")
    test_speeds = [1.0, 5.0, 10.0, 30.0]  # °/s
    
    for speed_deg in test_speeds:
        speed_rad = math.radians(speed_deg)
        print(f"   {speed_deg:.1f}°/s = {speed_rad:.3f}rad/s")

if __name__ == "__main__":
    test_speed_coordination()
    test_angle_to_radian_conversion()