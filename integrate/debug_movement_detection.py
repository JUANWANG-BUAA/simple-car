#!/usr/bin/env python3
"""
调试移动检测逻辑
Debug movement detection logic
"""

def debug_movement_detection():
    """调试移动检测逻辑"""
    
    # 模拟初始状态
    current_gimbal = {"yaw": 0.0, "pitch": 0.0, "roll": 0.0, "height": 0.0}
    
    # 第一个时间点 (t=0)
    print("=== 第一个时间点 (t=0) ===")
    point1_gimbal_yaw = 0
    point1_gimbal_pitch = 0 
    point1_gimbal_roll = 0
    point1_gimbal_height = -0.5
    
    print(f"目标: yaw={point1_gimbal_yaw}°, pitch={point1_gimbal_pitch}°, roll={point1_gimbal_roll}°, height={point1_gimbal_height}m")
    print(f"当前: yaw={current_gimbal['yaw']}°, pitch={current_gimbal['pitch']}°, roll={current_gimbal['roll']}°, height={current_gimbal['height']}m")
    
    # 云台移动检测
    gimbal_changes = {}
    if point1_gimbal_yaw != current_gimbal['yaw']:
        gimbal_changes['dyaw'] = abs(point1_gimbal_yaw - current_gimbal['yaw'])
    if point1_gimbal_pitch != current_gimbal['pitch']:
        gimbal_changes['dpitch'] = abs(point1_gimbal_pitch - current_gimbal['pitch'])
    if point1_gimbal_roll != current_gimbal['roll']:
        gimbal_changes['droll'] = abs(point1_gimbal_roll - current_gimbal['roll'])
    
    print(f"云台变化检测: {gimbal_changes}")
    print(f"云台需要移动: {'是' if gimbal_changes else '否'}")
    
    # 升降移动检测
    lift_needed = point1_gimbal_height != current_gimbal['height']
    height_diff = abs(point1_gimbal_height - current_gimbal['height'])
    
    print(f"升降变化检测: 高度差={height_diff:.2f}m")
    print(f"升降需要移动: {'是' if lift_needed else '否'}")
    
    # 更新状态为第一个点的状态
    current_gimbal = {
        "yaw": point1_gimbal_yaw, 
        "pitch": point1_gimbal_pitch, 
        "roll": point1_gimbal_roll, 
        "height": point1_gimbal_height
    }
    
    # 第二个时间点 (t=10)
    print("\n=== 第二个时间点 (t=10) ===")
    point2_gimbal_yaw = 15
    point2_gimbal_pitch = -15
    point2_gimbal_roll = 15
    point2_gimbal_height = 0.7
    
    print(f"目标: yaw={point2_gimbal_yaw}°, pitch={point2_gimbal_pitch}°, roll={point2_gimbal_roll}°, height={point2_gimbal_height}m")
    print(f"当前: yaw={current_gimbal['yaw']}°, pitch={current_gimbal['pitch']}°, roll={current_gimbal['roll']}°, height={current_gimbal['height']}m")
    
    # 云台移动检测
    gimbal_changes = {}
    if point2_gimbal_yaw != current_gimbal['yaw']:
        gimbal_changes['dyaw'] = abs(point2_gimbal_yaw - current_gimbal['yaw'])
    if point2_gimbal_pitch != current_gimbal['pitch']:
        gimbal_changes['dpitch'] = abs(point2_gimbal_pitch - current_gimbal['pitch'])
    if point2_gimbal_roll != current_gimbal['roll']:
        gimbal_changes['droll'] = abs(point2_gimbal_roll - current_gimbal['roll'])
    
    print(f"云台变化检测: {gimbal_changes}")
    print(f"云台需要移动: {'是' if gimbal_changes else '否'}")
    
    # 升降移动检测
    lift_needed = point2_gimbal_height != current_gimbal['height']
    height_diff = abs(point2_gimbal_height - current_gimbal['height'])
    
    print(f"升降变化检测: 高度差={height_diff:.2f}m")
    print(f"升降需要移动: {'是' if lift_needed else '否'}")
    
    # 更新状态为第二个点的状态
    current_gimbal = {
        "yaw": point2_gimbal_yaw, 
        "pitch": point2_gimbal_pitch, 
        "roll": point2_gimbal_roll, 
        "height": point2_gimbal_height
    }
    
    # 第三个时间点 (t=20)
    print("\n=== 第三个时间点 (t=20) ===")
    point3_gimbal_yaw = -15
    point3_gimbal_pitch = 15
    point3_gimbal_roll = -15
    point3_gimbal_height = 1.0
    
    print(f"目标: yaw={point3_gimbal_yaw}°, pitch={point3_gimbal_pitch}°, roll={point3_gimbal_roll}°, height={point3_gimbal_height}m")
    print(f"当前: yaw={current_gimbal['yaw']}°, pitch={current_gimbal['pitch']}°, roll={current_gimbal['roll']}°, height={current_gimbal['height']}m")
    
    # 云台移动检测
    gimbal_changes = {}
    if point3_gimbal_yaw != current_gimbal['yaw']:
        gimbal_changes['dyaw'] = abs(point3_gimbal_yaw - current_gimbal['yaw'])
    if point3_gimbal_pitch != current_gimbal['pitch']:
        gimbal_changes['dpitch'] = abs(point3_gimbal_pitch - current_gimbal['pitch'])
    if point3_gimbal_roll != current_gimbal['roll']:
        gimbal_changes['droll'] = abs(point3_gimbal_roll - current_gimbal['roll'])
    
    print(f"云台变化检测: {gimbal_changes}")
    print(f"云台需要移动: {'是' if gimbal_changes else '否'}")
    
    # 升降移动检测
    lift_needed = point3_gimbal_height != current_gimbal['height']
    height_diff = abs(point3_gimbal_height - current_gimbal['height'])
    
    print(f"升降变化检测: 高度差={height_diff:.2f}m")
    print(f"升降需要移动: {'是' if lift_needed else '否'}")

if __name__ == "__main__":
    debug_movement_detection()