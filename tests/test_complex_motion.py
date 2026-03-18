#!/usr/bin/env python3
"""
test_complex_motion.py - 复杂运动测试（damiao + lift）
模拟数据采集场景的多轴联动
"""

import time
import platform
import math

from log import Logger
from damiao import set_damiao_logger
from lift import set_lift_logger, lift, mm_to_pulse, pulse_to_mm

# 创建日志
log = Logger(log_dir="log_file/test", enable_can=True)
set_damiao_logger(log.module('damiao'))
set_lift_logger(log.module('lift'))

from damiao import motors


def scan_line():
    """模拟扫描一条线：升降逐步上升，云台左右摆动"""
    print("\n  [扫描线] 升降逐步上升，Yaw左右摆动")
    
    # 初始位置
    start_height = lift.query()
    if start_height is None:
        return
    
    # 分5步上升，每步Yaw摆动
    for i in range(5):
        # 上升 10mm
        target_height = start_height + mm_to_pulse((i + 1) * 10)
        lift.move_to(target_height, speed=300)
        
        # Yaw 左右摆动
        yaw_angle = 15 if i % 2 == 0 else -15
        motors.set_pos('yaw', yaw_angle, velocity=15)
        
        # Pitch 微调
        pitch_angle = -5 + i * 2
        motors.set_pos('pitch', pitch_angle, velocity=10)
        
        time.sleep(2)
        
        # 显示当前位置
        h = lift.query()
        pos = motors.get_all_pos()
        print(f"    Step {i+1}: 高度={pulse_to_mm(h):.1f}mm, "
              f"Yaw={pos['yaw']:.1f}°, Pitch={pos['pitch']:.1f}°")


def circular_scan():
    """圆形扫描：固定高度，云台画圆"""
    print("\n  [圆形扫描] 固定高度，云台画圆运动")
    
    # 固定高度
    lift.move_to(mm_to_pulse(50), speed=500)
    time.sleep(3)
    
    # 画圆：Yaw和Roll配合
    radius = 10  # 圆半径角度
    steps = 8
    
    for i in range(steps):
        angle = 2 * math.pi * i / steps
        yaw = radius * math.cos(angle)
        roll = radius * math.sin(angle)
        
        motors.set_multi({
            'yaw': yaw,
            'roll': roll,
            'pitch': 0
        }, velocity=15)
        
        time.sleep(1.5)
        
        pos = motors.get_all_pos()
        print(f"    角度 {i*45}°: Yaw={pos['yaw']:.1f}°, Roll={pos['roll']:.1f}°")


def spiral_motion():
    """螺旋运动：升降同时旋转"""
    print("\n  [螺旋运动] 升降下降同时云台旋转")
    
    # 从高处开始
    lift.move_to(mm_to_pulse(80), speed=500)
    motors.set_pos('yaw', 0, velocity=20)
    time.sleep(3)
    
    # 螺旋下降
    start_height = mm_to_pulse(80)
    end_height = mm_to_pulse(20)
    steps = 6
    
    for i in range(steps):
        # 计算目标高度
        h = start_height - (start_height - end_height) * i // (steps - 1)
        lift.move_to(h, speed=400)
        
        # Yaw 旋转
        yaw = i * 30  # 每步旋转30度
        motors.set_pos('yaw', yaw, velocity=20)
        
        # Pitch 向下倾斜
        pitch = -10 - i * 3
        motors.set_pos('pitch', pitch, velocity=10)
        
        time.sleep(2.5)
        
        h_now = lift.query()
        pos = motors.get_all_pos()
        print(f"    Step {i+1}: 高度={pulse_to_mm(h_now):.1f}mm, "
              f"Yaw={pos['yaw']:.1f}°, Pitch={pos['pitch']:.1f}°")


def rapid_positioning():
    """快速定位测试：多位置快速切换"""
    print("\n  [快速定位] 多位置快速切换")
    
    positions = [
        {'height': 30, 'yaw': 0, 'pitch': 0, 'roll': 0},
        {'height': 60, 'yaw': 20, 'pitch': -10, 'roll': 5},
        {'height': 40, 'yaw': -20, 'pitch': 10, 'roll': -5},
        {'height': 70, 'yaw': 0, 'pitch': -15, 'roll': 0},
        {'height': 30, 'yaw': 0, 'pitch': 0, 'roll': 0},
    ]
    
    for i, pos in enumerate(positions):
        print(f"    位置 {i+1}: 高度={pos['height']}mm, "
              f"Yaw={pos['yaw']}°, Pitch={pos['pitch']}°")
        
        # 同时发送所有命令
        lift.move_to(mm_to_pulse(pos['height']), speed=600)
        motors.set_multi({
            'yaw': pos['yaw'],
            'pitch': pos['pitch'],
            'roll': pos['roll']
        }, velocity=20)
        
        time.sleep(2)


def main():
    print("=" * 70)
    print("复杂运动测试 - 模拟数据采集场景")
    print(f"平台: {platform.system()}")
    print("=" * 70)
    
    time.sleep(1)
    
    # 初始状态
    print("\n【初始状态】")
    h = lift.query()
    if h is not None:
        print(f"  Lift: {pulse_to_mm(h):.1f} mm")
    
    gimbal = motors.get_all_pos()
    print(f"  Gimbal: Yaw={gimbal['yaw']:.1f}°, Pitch={gimbal['pitch']:.1f}°, "
          f"Roll={gimbal['roll']:.1f}°")
    
    # 测试序列
    print("\n" + "=" * 70)
    print("开始测试序列")
    print("=" * 70)
    
    # 1. 扫描线
    print("\n【测试 1/4】")
    scan_line()
    
    # 2. 圆形扫描
    print("\n【测试 2/4】")
    circular_scan()
    
    # 3. 螺旋运动
    print("\n【测试 3/4】")
    spiral_motion()
    
    # 4. 快速定位
    print("\n【测试 4/4】")
    rapid_positioning()
    
    # 回零
    print("\n" + "=" * 70)
    print("回零位")
    print("=" * 70)
    
    lift.home()
    motors.home()
    time.sleep(5)
    
    print("\n【最终状态】")
    h = lift.query()
    if h is not None:
        print(f"  Lift: {pulse_to_mm(h):.1f} mm")
    
    gimbal = motors.get_all_pos()
    print(f"  Gimbal: Yaw={gimbal['yaw']:.1f}°, Pitch={gimbal['pitch']:.1f}°, "
          f"Roll={gimbal['roll']:.1f}°")
    
    print("\n" + "=" * 70)
    print("复杂运动测试完成")
    print(f"日志: {log.session_dir}")
    print("=" * 70)
    
    # 清理
    motors.close()
    lift.close()
    log.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n中断，停止所有运动...")
        lift.stop()
        motors.stop()
        time.sleep(1)
        lift.close()
        motors.close()
        log.close()
        print("已安全退出")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        lift.close()
        motors.close()
        log.close()
