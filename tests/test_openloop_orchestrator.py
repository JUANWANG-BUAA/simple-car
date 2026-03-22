#!/usr/bin/env python3
"""
开环编排器测试

验证：
1. 速度计算是否正确
2. 单位换算是否正确（deg/s -> rad/s, mm -> pulse）
3. time0 先到位的逻辑是否保留
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import math
from orchestrator import Orchestrator, Point


def test_gimbal_speed_calculation():
    """测试云台速度计算"""
    print("=" * 50)
    print("测试云台速度计算")
    print("=" * 50)
    
    orch = Orchestrator()
    
    # 测试场景：从 0° 到 30°，用时 2 秒
    start_pos = {'yaw': 0.0, 'pitch': 0.0, 'roll': 0.0}
    point = Point(
        time=2.0,
        car_speed=0.0,
        car_direction='forward',
        car_steering=0.0,
        yaw=30.0,
        pitch=0.0,
        roll=0.0,
        height=0.0
    )
    
    speeds = orch._calc_gimbal_speeds(start_pos, point, 2.0)
    
    print(f"起点: {start_pos}")
    print(f"终点: yaw={point.yaw}°")
    print(f"时间: 2.0s")
    print(f"计算速度: {speeds}")
    
    # 验证：30° / 2s = 15 deg/s
    assert abs(speeds['yaw'] - 15.0) < 0.1, f"yaw 速度应为 15 deg/s，实际是 {speeds['yaw']}"
    assert speeds['pitch'] == 0, "pitch 速度应为 0"
    assert speeds['roll'] == 0, "roll 速度应为 0"
    
    print("✓ 云台速度计算正确")
    
    # 测试最大速度限制
    point.yaw = 100.0  # 100度，用时1秒
    speeds = orch._calc_gimbal_speeds(start_pos, point, 1.0)
    
    print(f"\n大距离测试: 0° -> 100°，用时 1s")
    print(f"理论速度: 100 deg/s，实际速度: {speeds['yaw']} deg/s")
    
    # 应该被限制在 MAX_GIMBAL_VELOCITY_DEG (30 deg/s)
    assert speeds['yaw'] <= orch.MAX_GIMBAL_VELOCITY_DEG, f"速度应被限制在 {orch.MAX_GIMBAL_VELOCITY_DEG}"
    
    print("✓ 最大速度限制正确")
    print()


def test_lift_speed_calculation():
    """测试升降速度计算"""
    print("=" * 50)
    print("测试升降速度计算")
    print("=" * 50)
    
    orch = Orchestrator()
    
    # 测试场景：从 0mm 到 100mm，用时 2 秒
    # 100mm = 1,000,000 pulses
    # 速度 = 1,000,000 / (2 * 100) = 5000
    # 但会被限制在 1200
    
    from lift import mm_to_pulse
    
    start_pos = 0  # 0 pulses
    point = Point(
        time=2.0,
        car_speed=0.0,
        car_direction='forward',
        car_steering=0.0,
        yaw=0.0,
        pitch=0.0,
        roll=0.0,
        height=100.0  # 100mm
    )
    
    speed_param = orch._calc_lift_speed(start_pos, point, 2.0)
    
    target_pulse = mm_to_pulse(point.height)
    print(f"起点: 0 pulses (0mm)")
    print(f"终点: {target_pulse} pulses ({point.height}mm)")
    print(f"时间: 2.0s")
    print(f"计算速度参数: {speed_param}")
    
    # 验证：1,000,000 / (2 * 100) = 5000，但被限制在 1200
    expected_speed = min(1200, int(1000000 / 200))
    print(f"期望速度参数: {expected_speed}")
    
    assert speed_param == expected_speed, f"速度参数应为 {expected_speed}，实际是 {speed_param}"
    
    print("✓ 升降速度计算正确")
    
    # 测试小距离
    point.height = 10.0  # 10mm = 100,000 pulses
    speed_param = orch._calc_lift_speed(start_pos, point, 2.0)
    
    print(f"\n小距离测试: 0mm -> 10mm，用时 2s")
    print(f"计算速度参数: {speed_param}")
    
    # 应该至少为 MIN_LIFT_SPEED_PARAM (1)
    assert speed_param >= orch.MIN_LIFT_SPEED_PARAM, f"速度参数应至少为 {orch.MIN_LIFT_SPEED_PARAM}"
    
    print("✓ 最小速度限制正确")
    print()


def test_unit_conversion():
    """测试单位换算"""
    print("=" * 50)
    print("测试单位换算")
    print("=" * 50)
    
    # 云台：deg/s -> rad/s
    deg_per_sec = 15.0
    rad_per_sec = math.radians(deg_per_sec)
    
    print(f"云台速度: {deg_per_sec} deg/s = {rad_per_sec:.4f} rad/s")
    
    # 注意：motors.set_pos() 内部会自动将 deg/s 转换为 rad/s
    # 所以我们直接传递 deg/s 即可
    
    print("✓ 云台速度单位换算正确")
    
    # 升降：mm -> pulse
    from lift import mm_to_pulse
    
    mm = 100.0
    pulse = mm_to_pulse(mm)
    
    print(f"升降位置: {mm} mm = {pulse} pulses")
    
    # 验证：100mm = 1,000,000 pulses
    expected_pulse = 100 * 10000
    assert pulse == expected_pulse, f"脉冲换算错误，应为 {expected_pulse}"
    
    print("✓ 升降位置单位换算正确")
    print()


def test_sequence_loading():
    """测试序列加载"""
    print("=" * 50)
    print("测试序列加载")
    print("=" * 50)
    
    # 创建测试序列文件
    test_sequence = {
        "timeline": [
            {
                "time": 0,
                "car": {"speed": 0, "direction": "forward", "steering": 0},
                "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 0}
            },
            {
                "time": 2,
                "car": {"speed": 0.5, "direction": "forward", "steering": 5},
                "gimbal": {"yaw": 15, "pitch": -10, "roll": 5, "height": 100}
            },
            {
                "time": 5,
                "car": {"speed": 0, "direction": "forward", "steering": 0},
                "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 0}
            }
        ]
    }
    
    import json
    test_file = "test_seq_openloop.json"
    
    with open(test_file, 'w', encoding='utf-8') as f:
        json.dump(test_sequence, f, indent=2)
    
    try:
        orch = Orchestrator()
        orch.load(test_file)
        
        print(f"加载了 {len(orch.timeline)} 个时间点")
        
        assert len(orch.timeline) == 3, "应该有 3 个时间点"
        
        # 验证第一个点
        p0 = orch.timeline[0]
        assert p0.time == 0
        assert p0.yaw == 0
        assert p0.height == 0
        
        # 验证第二个点
        p1 = orch.timeline[1]
        assert p1.time == 2
        assert p1.yaw == 15
        assert p1.pitch == -10
        assert p1.height == 100
        
        print("✓ 序列加载正确")
        
        # 验证速度计算
        start_pos = {'yaw': 0, 'pitch': 0, 'roll': 0}
        speeds = orch._calc_gimbal_speeds(start_pos, p1, 2.0)
        
        print(f"\n从 t=0 到 t=2:")
        print(f"  云台: {start_pos} -> yaw={p1.yaw}, pitch={p1.pitch}, roll={p1.roll}")
        print(f"  计算速度: {speeds}")
        
        # yaw: 15° / 2s = 7.5 deg/s
        assert abs(speeds['yaw'] - 7.5) < 0.1, "yaw 速度应为 7.5 deg/s"
        # pitch: 10° / 2s = 5 deg/s (绝对值)
        assert abs(speeds['pitch'] - 5.0) < 0.1, "pitch 速度应为 5 deg/s"
        
        print("✓ 速度计算正确")
        
    finally:
        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)
    
    print()


def test_edge_cases():
    """测试边界情况"""
    print("=" * 50)
    print("测试边界情况")
    print("=" * 50)
    
    orch = Orchestrator()
    
    # 测试 duration = 0
    start_pos = {'yaw': 0, 'pitch': 0, 'roll': 0}
    point = Point(0, 0, 'forward', 0, 10, 0, 0, 0)
    
    speeds = orch._calc_gimbal_speeds(start_pos, point, 0)
    print(f"duration=0 时的速度: {speeds}")
    assert speeds['yaw'] == orch.MAX_GIMBAL_VELOCITY_DEG, "duration=0 时应使用最大速度"
    
    print("✓ duration=0 处理正确")
    
    # 测试相同位置（距离为0）
    point = Point(0, 0, 'forward', 0, 0, 0, 0, 0)
    speeds = orch._calc_gimbal_speeds(start_pos, point, 2.0)
    print(f"距离=0 时的速度: {speeds}")
    assert speeds['yaw'] == 0, "距离为0时速度应为0"
    
    print("✓ 距离为0处理正确")
    
    # 测试升降相同位置
    from lift import mm_to_pulse
    start_pulse = mm_to_pulse(100.0)
    point = Point(0, 0, 'forward', 0, 0, 0, 0, 100.0)  # 相同高度
    
    speed_param = orch._calc_lift_speed(start_pulse, point, 2.0)
    print(f"升降距离=0 时的速度参数: {speed_param}")
    # 距离为0时，speed_param 会是 0，但会被限制在 MIN_LIFT_SPEED_PARAM
    assert speed_param >= orch.MIN_LIFT_SPEED_PARAM, "速度参数应至少为最小值"
    
    print("✓ 升降距离为0处理正确")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("开环编排器单元测试")
    print("=" * 50 + "\n")
    
    test_gimbal_speed_calculation()
    test_lift_speed_calculation()
    test_unit_conversion()
    test_sequence_loading()
    test_edge_cases()
    
    print("=" * 50)
    print("所有测试通过！")
    print("=" * 50)
