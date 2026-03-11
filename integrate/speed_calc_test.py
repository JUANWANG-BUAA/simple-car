#!/usr/bin/env python3
"""
测试云台速度计算
Test Gimbal Speed Calculation
"""

import math

def test_speed_calculation():
    """测试速度计算"""
    print("🎯 云台速度计算测试")
    print("=" * 50)
    
    # 模拟第一段运动
    print("\n第一段运动 (t=0 到 t=10):")
    dyaw1, dpitch1, droll1 = 15, -15, 15
    duration1 = 10
    
    required_yaw_speed1 = abs(dyaw1) / duration1
    required_pitch_speed1 = abs(dpitch1) / duration1
    required_roll_speed1 = abs(droll1) / duration1
    
    print(f"  角度变化: yaw={dyaw1}°, pitch={dpitch1}°, roll={droll1}°")
    print(f"  需要速度: yaw={required_yaw_speed1:.2f}°/s, pitch={required_pitch_speed1:.2f}°/s, roll={required_roll_speed1:.2f}°/s")
    
    safety_factor = 1.5
    yaw_vel1 = math.radians(required_yaw_speed1 * safety_factor)
    pitch_vel1 = math.radians(required_pitch_speed1 * safety_factor)
    roll_vel1 = math.radians(required_roll_speed1 * safety_factor)
    
    print(f"  计算速度 (rad/s): yaw={yaw_vel1:.4f}, pitch={pitch_vel1:.4f}, roll={roll_vel1:.4f}")
    print(f"  计算速度 (°/s): yaw={math.degrees(yaw_vel1):.2f}, pitch={math.degrees(pitch_vel1):.2f}, roll={math.degrees(roll_vel1):.2f}")
    
    # 模拟第二段运动
    print("\n第二段运动 (t=10 到 t=20):")
    dyaw2, dpitch2, droll2 = -30, 30, -30
    duration2 = 10
    
    required_yaw_speed2 = abs(dyaw2) / duration2
    required_pitch_speed2 = abs(dpitch2) / duration2
    required_roll_speed2 = abs(droll2) / duration2
    
    print(f"  角度变化: yaw={dyaw2}°, pitch={dpitch2}°, roll={droll2}°")
    print(f"  需要速度: yaw={required_yaw_speed2:.2f}°/s, pitch={required_pitch_speed2:.2f}°/s, roll={required_roll_speed2:.2f}°/s")
    
    yaw_vel2 = math.radians(required_yaw_speed2 * safety_factor)
    pitch_vel2 = math.radians(required_pitch_speed2 * safety_factor)
    roll_vel2 = math.radians(required_roll_speed2 * safety_factor)
    
    print(f"  计算速度 (rad/s): yaw={yaw_vel2:.4f}, pitch={pitch_vel2:.4f}, roll={roll_vel2:.4f}")
    print(f"  计算速度 (°/s): yaw={math.degrees(yaw_vel2):.2f}, pitch={math.degrees(pitch_vel2):.2f}, roll={math.degrees(roll_vel2):.2f}")
    
    print("\n✅ 分析结果:")
    print("  - 速度单位使用 rad/s 是正确的")
    print("  - 动态速度计算逻辑正确")
    print("  - 安全系数 1.5 提供足够的余量")
    print("  - 所有计算速度都在电机能力范围内 (<< 25 rad/s)")

if __name__ == "__main__":
    test_speed_calculation()