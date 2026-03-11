#!/usr/bin/env python3
"""
测试达妙电机速度单位
Test DaMiao Motor Speed Units
"""

import math

def analyze_motor_limits():
    """分析电机限制参数"""
    print("🔍 达妙电机DM10010L参数分析")
    print("=" * 50)
    
    # DM10010L 的限制参数
    limit_param = [12.5, 25, 200]  # [position, velocity, torque]
    
    print(f"位置范围: ±{limit_param[0]} (可能单位: rad)")
    print(f"速度范围: ±{limit_param[1]} (可能单位: rad/s)")
    print(f"力矩范围: ±{limit_param[2]} (可能单位: N·m)")
    
    print("\n🧮 单位转换分析:")
    print("=" * 50)
    
    # 如果位置是弧度
    position_degrees = math.degrees(limit_param[0])
    print(f"如果位置单位是弧度: ±{limit_param[0]:.2f} rad = ±{position_degrees:.1f}°")
    
    # 如果速度是弧度/秒
    velocity_degrees_per_sec = math.degrees(limit_param[1])
    print(f"如果速度单位是rad/s: ±{limit_param[1]:.2f} rad/s = ±{velocity_degrees_per_sec:.1f}°/s")
    
    print("\n🎯 SequenceExample.json 需求分析:")
    print("=" * 50)
    
    # 分析时间线需求
    timeline_analysis = [
        {"time_range": "0-10s", "yaw_change": 15, "pitch_change": 15, "roll_change": 15},
        {"time_range": "10-20s", "yaw_change": 30, "pitch_change": 30, "roll_change": 30}
    ]
    
    for segment in timeline_analysis:
        duration = 10  # 每段都是10秒
        yaw_speed_deg = segment["yaw_change"] / duration
        pitch_speed_deg = segment["pitch_change"] / duration  
        roll_speed_deg = segment["roll_change"] / duration
        
        yaw_speed_rad = math.radians(yaw_speed_deg)
        pitch_speed_rad = math.radians(pitch_speed_deg)
        roll_speed_rad = math.radians(roll_speed_deg)
        
        print(f"\n时间段 {segment['time_range']}:")
        print(f"  需要速度 (度/秒): yaw={yaw_speed_deg:.1f}°/s, pitch={pitch_speed_deg:.1f}°/s, roll={roll_speed_deg:.1f}°/s")
        print(f"  需要速度 (弧度/秒): yaw={yaw_speed_rad:.3f} rad/s, pitch={pitch_speed_rad:.3f} rad/s, roll={roll_speed_rad:.3f} rad/s")
        print(f"  电机能力检查: {'✅ 在范围内' if yaw_speed_rad <= limit_param[1] else '❌ 超出范围'}")

def analyze_current_code():
    """分析当前代码设置"""
    print("\n📋 当前代码速度设置分析:")
    print("=" * 50)
    
    # 分析之前的速度设置
    old_speeds = {
        "yaw": 0.15,    # rad/s
        "pitch": 0.12,  # rad/s  
        "roll": 0.1     # rad/s
    }
    
    new_speeds = {
        "yaw": 0.8,     # rad/s
        "pitch": 0.63,  # rad/s
        "roll": 0.52    # rad/s
    }
    
    print("之前的速度设置:")
    for axis, speed in old_speeds.items():
        deg_speed = math.degrees(speed)
        print(f"  {axis}: {speed:.3f} rad/s = {deg_speed:.1f}°/s")
    
    print("\n修改后的速度设置:")
    for axis, speed in new_speeds.items():
        deg_speed = math.degrees(speed)
        print(f"  {axis}: {speed:.3f} rad/s = {deg_speed:.1f}°/s")
    
    print("\n💡 建议:")
    print("=" * 50)
    print("1. control_pos_vel() 的速度参数应该使用 rad/s 单位")
    print("2. 需要的最大速度约为 0.52 rad/s (30°/s)")
    print("3. 电机最大速度 25 rad/s，完全够用")
    print("4. 当前的动态速度计算是正确的方向")

if __name__ == "__main__":
    analyze_motor_limits()
    analyze_current_code()