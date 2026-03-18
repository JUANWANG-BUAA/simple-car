#!/usr/bin/env python3
"""
test_damiao_lift.py - 达妙电机和升降系统联动测试
"""

import time
import platform

from log import Logger
from damiao import set_damiao_logger
from lift import set_lift_logger, lift, mm_to_pulse, pulse_to_mm

# 创建日志
log = Logger(log_dir="log_file/test", enable_can=True)
set_damiao_logger(log.module('damiao'))
set_lift_logger(log.module('lift'))

from damiao import motors


def main():
    print("=" * 60)
    print("Damiao + Lift 联动测试")
    print(f"平台: {platform.system()}")
    print("=" * 60)
    
    # 等待系统稳定
    time.sleep(1)
    
    # 1. 查询初始状态
    print("\n【1】查询初始状态")
    print("  Lift 位置:")
    lift_pos = lift.query()
    if lift_pos is not None:
        print(f"    {lift_pos} 脉冲 = {pulse_to_mm(lift_pos):.2f} mm")
    
    print("  Damiao 位置:")
    gimbal_pos = motors.get_all_pos()
    print(f"    Yaw: {gimbal_pos['yaw']:.2f}°")
    print(f"    Pitch: {gimbal_pos['pitch']:.2f}°")
    print(f"    Roll: {gimbal_pos['roll']:.2f}°")
    
    # 2. 联动动作：升降上升 + 云台俯仰向上
    print("\n【2】联动动作：上升 30mm + Pitch 向上 15°")
    
    # 同时发送命令
    distance = mm_to_pulse(30)
    lift.up(distance=distance, speed=1000)
    motors.set_pos('pitch', 15, velocity=10)
    
    # 等待完成
    print("  等待 3 秒...")
    time.sleep(3)
    
    # 查询结果
    print("  结果:")
    lift_pos = lift.query()
    if lift_pos is not None:
        print(f"    Lift: {pulse_to_mm(lift_pos):.2f} mm")
    gimbal_pos = motors.get_all_pos()
    print(f"    Pitch: {gimbal_pos['pitch']:.2f}°")
    
    # 3. 联动动作：升降下降 + 云台俯仰向下
    print("\n【3】联动动作：下降 30mm + Pitch 向下 -15°")
    
    lift.down(distance=distance, speed=1000)
    motors.set_pos('pitch', -15, velocity=10)
    
    print("  等待 3 秒...")
    time.sleep(3)
    
    print("  结果:")
    lift_pos = lift.query()
    if lift_pos is not None:
        print(f"    Lift: {pulse_to_mm(lift_pos):.2f} mm")
    gimbal_pos = motors.get_all_pos()
    print(f"    Pitch: {gimbal_pos['pitch']:.2f}°")
    
    # 4. 复杂联动：升降 + 多轴云台同时运动
    print("\n【4】复杂联动：上升 20mm + Yaw/Pitch/Roll 同时运动")
    
    distance = mm_to_pulse(20)
    lift.up(distance=distance, speed=1000)
    motors.set_multi({
        'yaw': 20,
        'pitch': 10,
        'roll': 5
    }, velocity=10)
    
    print("  等待 4 秒...")
    time.sleep(4)
    
    print("  结果:")
    lift_pos = lift.query()
    if lift_pos is not None:
        print(f"    Lift: {pulse_to_mm(lift_pos):.2f} mm")
    gimbal_pos = motors.get_all_pos()
    print(f"    Yaw: {gimbal_pos['yaw']:.2f}°")
    print(f"    Pitch: {gimbal_pos['pitch']:.2f}°")
    print(f"    Roll: {gimbal_pos['roll']:.2f}°")
    
    # 5. 回零
    print("\n【5】回零位")
    lift.home()
    motors.home()
    
    print("  等待 5 秒...")
    time.sleep(5)
    
    print("  最终位置:")
    lift_pos = lift.query()
    if lift_pos is not None:
        print(f"    Lift: {pulse_to_mm(lift_pos):.2f} mm")
    gimbal_pos = motors.get_all_pos()
    print(f"    Yaw: {gimbal_pos['yaw']:.2f}°")
    print(f"    Pitch: {gimbal_pos['pitch']:.2f}°")
    print(f"    Roll: {gimbal_pos['roll']:.2f}°")
    
    print("\n" + "=" * 60)
    print("联动测试完成")
    print(f"日志: {log.session_dir}")
    print("=" * 60)
    
    # 清理
    motors.close()
    lift.close()
    log.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n中断，停止运动...")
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
