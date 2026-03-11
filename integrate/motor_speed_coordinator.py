#!/usr/bin/env python3
"""
协调速度控制系统 - 让所有电机同步完成动作
"""

import math
import time
import threading
from typing import Dict, Tuple

class MotorSpeedCoordinator:
    """电机速度协调器 - 计算各电机速度使所有动作同时完成"""
    
    def __init__(self):
        # 各系统的最大速度限制 (根据SequenceExample.json时间要求调整)
        self.max_speeds = {
            'vehicle': 0.5,      # 车辆最大速度 m/s
            'gimbal_yaw': 30.0,   # 云台Yaw最大速度 deg/s
            'gimbal_pitch': 30.0, # 云台Pitch最大速度 deg/s
            'gimbal_roll': 30.0,  # 云台Roll最大速度 deg/s
            'lift': 1200         # 升降机最大速度（升降机单位，最大1200）
        }
        
        # 各系统的最小移动时间
        self.min_times = {
            'vehicle': 0.5,  # 车辆最少0.5秒 (缩短以适应3秒间隔)
            'gimbal': 0.3,   # 云台最少0.3秒 (缩短以适应快速动作)
            'lift': 0.5      # 升降机最少0.5秒 (缩短以适应3秒间隔)
        }
        
        # 根据SequenceExample.json分析的预设速度
        self.recommended_speeds = {
            'vehicle': 0.5,      # 1.5m/3s = 0.5m/s
            'gimbal_yaw': 10.0,   # 约10°/s 适合序列要求
            'gimbal_pitch': 10.0, # 约10°/s 适合序列要求
            'gimbal_roll': 10.0,  # 约10°/s 适合序列要求
            'lift': 800          # 中等速度确保平稳运行
        }
    
    def calculate_coordinated_movement(self, movements: Dict, available_time: float = None) -> Dict:
        """
        计算协调的移动参数
        
        movements格式 (新版本 - 基于速度/方向/转向):
        {
            'vehicle': {'speed': 2.0, 'direction': 'forward', 'steering': 15.0},
            'gimbal': {'dyaw': 10, 'dpitch': 5, 'droll': -2},
            'lift': {'dheight': 0.2}
        }
        
        返回:
        {
            'duration': 3.5,  # 统一的执行时间
            'speeds': {
                'vehicle': 2.0,  # 目标速度 (直接使用)
                'gimbal_yaw': 2.86,
                'gimbal_pitch': 1.43,
                'gimbal_roll': 0.57,
                'lift': 800
            }
        }
        """
        
        # 如果提供了序列时间，优先使用
        if available_time and available_time > 0:
            duration = available_time
            print(f"⏰ 使用序列指定时间: {duration:.1f}s")
        else:
            # 原有的计算逻辑作为备用
            required_times = []
            
            # 车辆：新的控制模式不需要计算时间（直接使用目标速度）
            if 'vehicle' in movements:
                # 新模式：车辆参数直接指定速度，无需计算移动时间
                # 使用最小时间作为基准
                required_times.append(self.min_times['vehicle'])
                print(f"🚗 车辆: 新控制模式，使用最小时间={self.min_times['vehicle']:.1f}s")
            
            # 计算云台所需时间
            if 'gimbal' in movements:
                gimbal_times = []
                for axis in ['yaw', 'pitch', 'roll']:
                    angle_key = f'd{axis}'
                    if angle_key in movements['gimbal']:
                        angle = abs(movements['gimbal'][angle_key])
                        if angle > 0:
                            axis_time = max(angle / self.max_speeds[f'gimbal_{axis}'], self.min_times['gimbal'])
                            gimbal_times.append(axis_time)
                            print(f"🎭 云台{axis}: 角度={angle:.1f}°, 需要时间={axis_time:.1f}s")
                
                if gimbal_times:
                    max_gimbal_time = max(gimbal_times)
                    required_times.append(max_gimbal_time)
            
            # 计算升降机所需时间
            if 'lift' in movements:
                height_change = abs(movements['lift']['dheight'])
                if height_change > 0:
                    # 使用更实际的时间估算
                    estimated_time = max(
                        height_change * 5,        # 每米约5秒的保守估算
                        self.min_times['lift']    # 最小时间0.5秒
                    )
                    required_times.append(estimated_time)
                    print(f"🏗️ 升降: 高度={height_change:.2f}m, 估算时间={estimated_time:.1f}s")
            
            # 选择最长时间作为统一执行时间，但添加合理性检查
            if not required_times:
                return {'duration': 0, 'speeds': {}}
            
            duration = max(required_times)
            
            # 限制协调时间在合理范围内
            max_coordination_time = 30.0  # 最大协调时间30秒
            min_coordination_time = 0.5   # 最小协调时间0.5秒
            
            if duration > max_coordination_time:
                print(f"⚠️ 计算的协调时间过长({duration:.1f}s)，限制为{max_coordination_time}s")
                duration = max_coordination_time
            elif duration < min_coordination_time:
                duration = min_coordination_time
                
        print(f"⏱️ 协调时间: {duration:.1f}s (所有动作将在此时间内完成)")
        
        # 计算各系统的实际速度 - 基于序列时间要求
        speeds = {}
        
        # 车辆速度 (新模式：直接使用目标速度，不需要计算)
        if 'vehicle' in movements:
            # 新模式：直接使用JSON中指定的目标速度
            target_speed = movements['vehicle'].get('speed', 0.0)
            speeds['vehicle'] = min(target_speed, self.max_speeds['vehicle'])
            if target_speed > self.max_speeds['vehicle']:
                print(f"⚠️ 车辆目标速度({target_speed:.2f}m/s)超过最大值，限制为{speeds['vehicle']:.2f}m/s")
            else:
                print(f"🚗 车辆速度: {speeds['vehicle']:.2f}m/s (直接使用目标值)")
        
        # 云台速度 - 基于序列时间精确计算
        if 'gimbal' in movements:
            for axis in ['yaw', 'pitch', 'roll']:
                angle_key = f'd{axis}'
                if angle_key in movements['gimbal']:
                    angle = abs(movements['gimbal'][angle_key])
                    if angle > 0:
                        required_speed = angle / duration
                        # 限制在最大速度范围内
                        speeds[f'gimbal_{axis}'] = min(required_speed, self.max_speeds[f'gimbal_{axis}'])
                        if required_speed > self.max_speeds[f'gimbal_{axis}']:
                            print(f"⚠️ 云台{axis}所需速度({required_speed:.1f}°/s)超过最大值，使用{speeds[f'gimbal_{axis}']:.1f}°/s")
        
        # 升降机速度 - 基于序列时间和距离计算
        if 'lift' in movements:
            height_change = abs(movements['lift']['dheight'])
            if height_change > 0:
                # 转换高度差到升降机距离单位
                distance_units = height_change * 1000000
                # 根据时间计算所需速度
                required_speed = distance_units / duration
                # 限制在合理范围内 (200-1200)
                speeds['lift'] = max(200, min(1200, int(required_speed)))
                print(f"🏗️ 升降机: 高度={height_change:.3f}m, 距离={distance_units:.0f}units, 时间={duration:.1f}s, 速度={speeds['lift']}")
        
        return {
            'duration': duration,
            'speeds': speeds
        }

def test_speed_coordination():
    """测试速度协调功能"""
    
    coordinator = MotorSpeedCoordinator()
    
    # 测试场景1: 车辆前进 + 云台旋转 + 升降上升 (新模式)
    print("=== 测试场景1: 复合动作 (新车辆控制模式) ===")
    movements1 = {
        'vehicle': {'speed': 2.0, 'direction': 'forward', 'steering': 15.0},  # 新模式：速度/方向/转向
        'gimbal': {'dyaw': 15, 'dpitch': 10, 'droll': 5},  # 云台各轴旋转
        'lift': {'dheight': 0.1}              # 上升10cm
    }
    
    result1 = coordinator.calculate_coordinated_movement(movements1)
    print(f"结果: 持续时间={result1['duration']:.1f}s")
    print(f"速度: {result1['speeds']}")
    
    # 测试场景2: 只有云台快速移动
    print(f"\n=== 测试场景2: 云台快速动作 ===")
    movements2 = {
        'gimbal': {'dyaw': 45, 'dpitch': 30, 'droll': 0}  # 大角度快速旋转
    }
    
    result2 = coordinator.calculate_coordinated_movement(movements2)
    print(f"结果: 持续时间={result2['duration']:.1f}s")
    print(f"速度: {result2['speeds']}")
    
    # 测试场景3: 使用指定时间的协调 (模拟JSON序列)
    print(f"\n=== 测试场景3: 指定时间协调 (10秒间隔) ===")
    movements3 = {
        'vehicle': {'speed': 1.5, 'direction': 'backward', 'steering': -20.0},
        'gimbal': {'dyaw': 12, 'dpitch': -6, 'droll': 2},
        'lift': {'dheight': 0.3}
    }
    
    result3 = coordinator.calculate_coordinated_movement(movements3, available_time=10.0)
    print(f"结果: 持续时间={result3['duration']:.1f}s")
    print(f"速度: {result3['speeds']}")

if __name__ == "__main__":
    test_speed_coordination()