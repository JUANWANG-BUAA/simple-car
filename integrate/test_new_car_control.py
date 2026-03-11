#!/usr/bin/env python3
"""
新车辆控制系统测试程序
测试基于速度/方向/转向的车辆控制（而非坐标系统）
"""

import json
import time
from sequence_executor import SequenceExecutor, TimelinePoint

def test_new_json_format():
    """测试新的JSON格式"""
    print("🚀 测试新JSON格式的车辆控制系统")
    print("="*80)
    
    # 创建序列执行器
    executor = SequenceExecutor()
    
    # 测试加载新格式的JSON
    json_file = "./SequenceExample.json"
    
    try:
        sequence = executor.load_sequence(json_file)
        print(f"✅ 成功加载序列，包含 {len(sequence)} 个时间点")
        
        # 显示所有时间点的信息
        for i, point in enumerate(sequence):
            print(f"\n📍 时间点 {i+1}: t={point.time}s")
            print(f"   🚗 车辆: 速度={point.car_speed}m/s, 方向={point.car_direction}, 转向={point.car_steering}°")
            print(f"   🎭 云台: yaw={point.gimbal_yaw}°, pitch={point.gimbal_pitch}°, roll={point.gimbal_roll}°")
            print(f"   ⬆️ 升降: height={point.gimbal_height}m")
        
        return sequence
        
    except Exception as e:
        print(f"❌ 加载序列失败: {e}")
        return None

def test_single_timeline_point():
    """测试单个时间点的执行"""
    print("\n" + "="*80)
    print("🎯 测试单个时间点执行")
    print("="*80)
    
    executor = SequenceExecutor()
    
    # 创建一个测试时间点
    test_point = TimelinePoint(
        time=0.0,
        car_speed=1.5,
        car_direction="forward", 
        car_steering=15.0,
        gimbal_yaw=45.0,
        gimbal_pitch=10.0,
        gimbal_roll=0.0,
        gimbal_height=0.5
    )
    
    print("🎯 测试时间点:")
    print(f"   🚗 车辆: 速度={test_point.car_speed}m/s, 方向={test_point.car_direction}, 转向={test_point.car_steering}°")
    print(f"   🎭 云台: yaw={test_point.gimbal_yaw}°, pitch={test_point.gimbal_pitch}°, roll={test_point.gimbal_roll}°")
    print(f"   ⬆️ 升降: height={test_point.gimbal_height}m")
    
    try:
        executor.execute_timeline_point(test_point)
        print("✅ 单点执行完成")
    except Exception as e:
        print(f"❌ 单点执行失败: {e}")

def test_vehicle_command_execution():
    """测试车辆命令执行"""
    print("\n" + "="*80)
    print("🚗 测试车辆命令执行")
    print("="*80)
    
    executor = SequenceExecutor()
    
    # 测试不同的车辆命令
    test_commands = [
        {"speed": 1.0, "direction": "forward", "steering": 0, "duration": 2.0},
        {"speed": 0.5, "direction": "backward", "steering": -10, "duration": 1.5},
        {"speed": 1.2, "direction": "forward", "steering": 20, "duration": 3.0},
        {"speed": 0.0, "direction": "forward", "steering": 0, "duration": 1.0},  # 停车
    ]
    
    for i, cmd in enumerate(test_commands):
        print(f"\n🎯 测试命令 {i+1}:")
        print(f"   速度: {cmd['speed']}m/s")
        print(f"   方向: {cmd['direction']}")
        print(f"   转向: {cmd['steering']}°")
        print(f"   持续: {cmd['duration']}s")
        
        try:
            executor.vehicle_controller.execute_vehicle_command(
                cmd['speed'], 
                cmd['direction'], 
                cmd['steering'], 
                cmd['duration']
            )
            print(f"✅ 命令 {i+1} 执行完成")
            time.sleep(0.5)  # 短暂停顿
        except Exception as e:
            print(f"❌ 命令 {i+1} 执行失败: {e}")

def test_coordinate_mapping():
    """测试新控制系统与原有坐标系统的对应关系"""
    print("\n" + "="*80)
    print("📊 测试控制系统映射关系")
    print("="*80)
    
    # 显示不同方向和速度的含义
    print("🧭 方向映射:")
    directions = ["forward", "backward", "left", "right"]
    for direction in directions:
        print(f"   {direction}: 对应车辆{direction}移动")
    
    print("\n⚡ 速度范围:")
    print("   0.0 m/s: 停止")
    print("   0.1-2.0 m/s: 正常行驶速度")
    print("   >2.0 m/s: 高速行驶")
    
    print("\n🎯 转向角度:")
    print("   0°: 直行")
    print("   +15°: 右转")
    print("   -15°: 左转")
    print("   ±30°: 急转弯")

def main():
    """主测试函数"""
    print("🎉 新车辆控制系统综合测试")
    print("="*80)
    print("测试基于速度/方向/转向的车辆控制系统")
    print("替代原有的坐标定位系统")
    print("="*80)
    
    # 1. 测试JSON格式解析
    sequence = test_new_json_format()
    
    # 2. 测试单点执行
    test_single_timeline_point()
    
    # 3. 测试车辆命令
    test_vehicle_command_execution()
    
    # 4. 测试映射关系
    test_coordinate_mapping()
    
    # 5. 如果有完整序列，询问是否要执行
    if sequence and len(sequence) > 0:
        print("\n" + "="*80)
        print("🎬 序列执行选项")
        print("="*80)
        print(f"已加载包含 {len(sequence)} 个时间点的序列")
        print("是否要执行完整序列？(y/n): ", end="")
        
        try:
            choice = input().strip().lower()
            if choice == 'y':
                print("\n🚀 开始执行完整序列...")
                executor = SequenceExecutor()
                executor.execute_sequence(sequence)
                print("✅ 完整序列执行完成")
            else:
                print("⏸️ 跳过完整序列执行")
        except KeyboardInterrupt:
            print("\n⏸️ 用户中断")
    
    print("\n" + "="*80)
    print("🎉 测试完成")
    print("="*80)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n⏸️ 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试出现异常: {e}")
        import traceback
        traceback.print_exc()