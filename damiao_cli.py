#!/usr/bin/env python3
"""
达妙电机简易命令行控制工具

命令:
    y <角度> [速度]     - 设置 Yaw 位置 (可选速度)
    p <角度> [速度]     - 设置 Pitch 位置
    r <角度> [速度]     - 设置 Roll 位置
    all <y> <p> <r>    - 同时设置三个轴
    pos                - 查询当前位置
    stop               - 停止所有电机
    home               - 回零位
    q / quit           - 退出

示例:
    y 30               # yaw 转到 30°
    y 30 10            # yaw 转到 30°, 速度 10°/s
    p -10              # pitch 转到 -10°
    all 15 -10 5       # yaw=15°, pitch=-10°, roll=5°
"""

import sys
from damiao import motors


def main():
    print("=" * 50)
    print("  达妙电机控制 - 命令行工具")
    print("=" * 50)
    print("输入 'help' 查看命令列表\n")
    
    while True:
        try:
            cmd = input("> ").strip()
            if not cmd:
                continue
            
            parts = cmd.split()
            action = parts[0].lower()
            
            # 退出
            if action in ('q', 'quit', 'exit'):
                print("正在关闭...")
                motors.close()
                break
            
            # 帮助
            elif action == 'help':
                print(__doc__)
            
            # 单轴控制: y <角度> [速度]
            elif action == 'y':
                if len(parts) < 2:
                    print("用法: y <角度> [速度]")
                    continue
                pos = float(parts[1])
                vel = float(parts[2]) if len(parts) > 2 else None
                motors.set_pos('yaw', pos, vel)
                print(f"Yaw → {pos}°" + (f" @ {vel}°/s" if vel else ""))
            
            # 单轴控制: p <角度> [速度]
            elif action == 'p':
                if len(parts) < 2:
                    print("用法: p <角度> [速度]")
                    continue
                pos = float(parts[1])
                vel = float(parts[2]) if len(parts) > 2 else None
                motors.set_pos('pitch', pos, vel)
                print(f"Pitch → {pos}°" + (f" @ {vel}°/s" if vel else ""))
            
            # 单轴控制: r <角度> [速度]
            elif action == 'r':
                if len(parts) < 2:
                    print("用法: r <角度> [速度]")
                    continue
                pos = float(parts[1])
                vel = float(parts[2]) if len(parts) > 2 else None
                motors.set_pos('roll', pos, vel)
                print(f"Roll → {pos}°" + (f" @ {vel}°/s" if vel else ""))
            
            # 批量控制: all <y> <p> <r>
            elif action == 'all':
                if len(parts) < 4:
                    print("用法: all <yaw> <pitch> <roll>")
                    continue
                positions = {
                    'yaw': float(parts[1]),
                    'pitch': float(parts[2]),
                    'roll': float(parts[3])
                }
                motors.set_multi(positions)
                print(f"Yaw={parts[1]}°, Pitch={parts[2]}°, Roll={parts[3]}°")
            
            # 查询位置
            elif action == 'pos':
                y = motors.get_pos('yaw')
                p = motors.get_pos('pitch')
                r = motors.get_pos('roll')
                print(f"Yaw: {y:.2f}°, Pitch: {p:.2f}°, Roll: {r:.2f}°")
            
            # 停止
            elif action == 'stop':
                motors.stop()
                print("所有电机已停止")
            
            # 回零
            elif action == 'home':
                print("正在回零...")
                motors.home()
                print("回零完成")
            
            else:
                print(f"未知命令: {action}")
                print("输入 'help' 查看帮助")
        
        except ValueError as e:
            print(f"参数错误: {e}")
        except KeyboardInterrupt:
            print("\n正在关闭...")
            motors.close()
            break
        except Exception as e:
            print(f"错误: {e}")


if __name__ == '__main__':
    main()
