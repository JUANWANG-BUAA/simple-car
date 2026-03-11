#!/usr/bin/env python3
"""
测试车辆前进和后退功能
"""

import time
import can
from vehicleCtl import init_can_bus, move_forward, move_backward, send_control_command, GEAR_D

def test_movement():
    """测试车辆移动功能"""
    print("🚗 开始测试车辆移动功能...")
    
    try:
        # 初始化CAN总线
        bus = init_can_bus()
        print("✅ CAN总线初始化成功")
        
        # 测试1: 前进
        print("\n=== 测试1: 前进 ===")
        print("🚗 前进 2 秒...")
        move_forward(bus, speed=0.3, duration=2.0)
        
        # 停车
        print("🛑 停车 1 秒...")
        send_control_command(bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=1)
        time.sleep(1.0)
        
        # 测试2: 后退
        print("\n=== 测试2: 后退 ===")
        print("🚗 后退 2 秒...")
        move_backward(bus, speed=0.3, duration=2.0)
        
        # 停车
        print("🛑 停车 1 秒...")
        send_control_command(bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=1)
        time.sleep(1.0)
        
        # 测试3: 再次前进
        print("\n=== 测试3: 再次前进 ===")
        print("🚗 前进 2 秒...")
        move_forward(bus, speed=0.3, duration=2.0)
        
        # 最终停车
        print("🛑 最终停车...")
        send_control_command(bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=1)
        
        print("✅ 测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    test_movement()