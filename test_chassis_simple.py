#!/usr/bin/env python3
"""
test_chassis_simple.py - 底盘简单测试
以 0.1 m/s 速度运行 1 秒后停止
"""

import time
import platform

from log import Logger
from chassis import set_chassis_logger

# 创建日志
log = Logger(log_dir="log_file/test", enable_can=True)
set_chassis_logger(log.module('chassis'))

from chassis import chassis


def main():
    print("=" * 60)
    print("Chassis 简单测试")
    print(f"平台: {platform.system()}")
    print("=" * 60)
    
    # 等待系统稳定
    time.sleep(0.5)
    
    # 1. 查询初始状态
    print("\n【1】查询初始状态")
    battery = chassis.get_battery()
    if battery:
        print(f"  电池: {battery['voltage']:.1f}V, {battery['soc']}%")
    
    odom = chassis.get_odometry()
    if odom:
        print(f"  里程: x={odom['x']:.2f}m, y={odom['y']:.2f}m, θ={odom['theta']:.2f}°")
    
    # 2. 前进 0.1 m/s，持续 1 秒
    print("\n【2】前进 0.1 m/s，持续 1 秒")
    print("  发送前进命令...")
    chassis.forward(speed=0.1, duration=1.0)
    
    print("  等待 2 秒...")
    time.sleep(2)
    
    print("  停止！")
    chassis.stop()
    
    # 3. 查询最终状态
    print("\n【3】查询最终状态")
    odom = chassis.get_odometry()
    if odom:
        print(f"  里程: x={odom['x']:.2f}m, y={odom['y']:.2f}m")
        print(f"  总距离: {odom['distance']:.2f}m")
    
    wheels = chassis.get_wheels()
    if wheels:
        print(f"  轮速: FL={wheels['FL']['speed']:.2f}, FR={wheels['FR']['speed']:.2f}")
    
    print("\n" + "=" * 60)
    print("测试完成")
    print(f"日志: {log.session_dir}")
    print("=" * 60)
    
    # 清理
    chassis.close()
    log.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n中断，紧急停止！")
        chassis.stop()
        time.sleep(0.5)
        chassis.close()
        log.close()
        print("已安全退出")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
        chassis.stop()
        chassis.close()
        log.close()
