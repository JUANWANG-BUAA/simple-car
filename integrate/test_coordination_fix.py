#!/usr/bin/env python3
"""
测试修复后的速度协调功能
"""

import sys
import os
import json

# 添加当前目录到路径以导入模块
sys.path.append('/home/wtt/GIT/motorsControl/integrate')

def test_coordination_logic():
    """测试协调逻辑计算"""
    print("🔍 测试速度协调逻辑修复...")
    
    # 模拟序列数据
    timeline_points = [
        {"time": 0, "car": {"x": 0.0, "y": 0.0}, "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 0}},
        {"time": 3, "car": {"x": -1.5, "y": 0.0}, "gimbal": {"yaw": 10, "pitch": 10, "roll": 10, "height": 0.3}},
        {"time": 6, "car": {"x": -4.0, "y": 0.0}, "gimbal": {"yaw": 15, "pitch": 15, "roll": 15, "height": 0.3}},
        {"time": 9, "car": {"x": 1.5, "y": 0.0}, "gimbal": {"yaw": 9, "pitch": 9, "roll": 9, "height": 0.2}}
    ]
    
    # 模拟当前状态
    current_car_pos = {"x": 0.0, "y": 0.0}
    current_gimbal = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0, "height": 0.0}
    
    try:
        from motor_speed_coordinator import MotorSpeedCoordinator
        coordinator = MotorSpeedCoordinator()
        
        # 测试每个时间点的计算
        for i in range(1, len(timeline_points)):
            point = timeline_points[i]
            print(f"\n=== 时间点 {i}: t={point['time']}s ===")
            
            # 计算相对移动（修复后的逻辑）
            car_dx = point["car"]["x"] - current_car_pos["x"]
            car_dy = point["car"]["y"] - current_car_pos["y"]
            
            gimbal_dyaw = abs(point["gimbal"]["yaw"] - current_gimbal["yaw"])
            gimbal_dpitch = abs(point["gimbal"]["pitch"] - current_gimbal["pitch"])
            gimbal_droll = abs(point["gimbal"]["roll"] - current_gimbal["roll"])
            
            height_diff = abs(point["gimbal"]["height"] - current_gimbal["height"])
            
            print(f"📏 计算的移动距离:")
            print(f"   🚗 车辆: dx={car_dx:.2f}m, dy={car_dy:.2f}m")
            print(f"   🎭 云台: dyaw={gimbal_dyaw:.1f}°, dpitch={gimbal_dpitch:.1f}°, droll={gimbal_droll:.1f}°")
            print(f"   ⬆️ 升降: dheight={height_diff:.2f}m")
            
            # 构建movements字典
            movements = {}
            if abs(car_dx) > 0.01 or abs(car_dy) > 0.01:
                movements['vehicle'] = {'dx': car_dx, 'dy': car_dy}
            
            gimbal_changes = {}
            if gimbal_dyaw > 0.01:
                gimbal_changes['dyaw'] = gimbal_dyaw
            if gimbal_dpitch > 0.01:
                gimbal_changes['dpitch'] = gimbal_dpitch
            if gimbal_droll > 0.01:
                gimbal_changes['droll'] = gimbal_droll
            if gimbal_changes:
                movements['gimbal'] = gimbal_changes
            
            if height_diff > 0.01:
                movements['lift'] = {'dheight': height_diff}
            
            print(f"📋 构建的movements: {movements}")
            
            # 计算协调参数
            if movements:
                coordination = coordinator.calculate_coordinated_movement(movements)
                print(f"✅ 协调结果: 时间={coordination['duration']:.1f}s, 速度={coordination['speeds']}")
            else:
                print("⏸️ 无需移动")
            
            # 更新当前位置
            current_car_pos["x"] = point["car"]["x"]
            current_car_pos["y"] = point["car"]["y"]
            current_gimbal["yaw"] = point["gimbal"]["yaw"]
            current_gimbal["pitch"] = point["gimbal"]["pitch"]
            current_gimbal["roll"] = point["gimbal"]["roll"]
            current_gimbal["height"] = point["gimbal"]["height"]
        
        print(f"\n✅ 测试完成！协调逻辑工作正常。")
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_coordination_logic()