#!/usr/bin/env python3
"""
测试序列执行器的增强日志记录功能
Test sequence executor with enhanced logging
"""

import json
import time
from sequence_executor import SequenceExecutor, TimelinePoint

def create_test_sequence():
    """创建一个简单的测试序列"""
    timeline = [
        {
            "time": 0,
            "car": {"x": 0.0, "y": 0.0},
            "gimbal": {
                "yaw": 0.0,
                "pitch": 0.0,
                "roll": 0.0,
                "height": 0.5
            }
        },
        {
            "time": 3,
            "car": {"x": 1.0, "y": 0.5},
            "gimbal": {
                "yaw": 30.0,
                "pitch": 15.0,
                "roll": 0.0,
                "height": 0.8
            }
        },
        {
            "time": 6,
            "car": {"x": 2.0, "y": 1.0},
            "gimbal": {
                "yaw": 60.0,
                "pitch": 30.0,
                "roll": 10.0,
                "height": 1.2
            }
        }
    ]
    return timeline

def test_logging_with_simulation():
    """测试模拟模式下的日志记录"""
    print("🧪 开始测试序列执行器的日志记录功能")
    print("=" * 80)
    
    # 创建测试序列
    timeline = create_test_sequence()
    
    # 创建执行器（模拟模式）
    executor = SequenceExecutor()
    
    print("📋 测试序列内容:")
    for i, point in enumerate(timeline):
        print(f"  {i+1}. t={point['time']}s: "
              f"车辆({point['car']['x']}, {point['car']['y']}), "
              f"云台(yaw={point['gimbal']['yaw']}°, pitch={point['gimbal']['pitch']}°, "
              f"roll={point['gimbal']['roll']}°, height={point['gimbal']['height']}m)")
    
    print("\n🎬 开始执行序列...")
    
    # 逐点执行并观察日志
    for i, point_data in enumerate(timeline):
        point = TimelinePoint(
            time=point_data["time"],
            car_x=point_data["car"]["x"],
            car_y=point_data["car"]["y"],
            gimbal_yaw=point_data["gimbal"]["yaw"],
            gimbal_pitch=point_data["gimbal"]["pitch"],
            gimbal_roll=point_data["gimbal"]["roll"],
            gimbal_height=point_data["gimbal"]["height"]
        )
        
        print(f"\n⏰ 执行第 {i+1} 个时间点...")
        executor.execute_timeline_point(point)
        
        # 等待一下以便观察日志
        if i < len(timeline) - 1:
            print(f"\n⏳ 等待 2 秒后继续...")
            time.sleep(2)
    
    print(f"\n✅ 测试完成！")
    print("=" * 80)

def test_height_conversion():
    """测试高度转换和日志显示"""
    print("\n🔄 测试高度转换功能")
    print("-" * 50)
    
    test_heights = [0.1, 0.5, 0.8, 1.0, 1.5, 2.0]
    
    for height in test_heights:
        units = int(height * 1_000_000)
        print(f"高度 {height:.1f}m = {units:,} units")
    
    print("-" * 50)

if __name__ == "__main__":
    test_height_conversion()
    test_logging_with_simulation()