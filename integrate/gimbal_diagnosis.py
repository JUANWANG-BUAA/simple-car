#!/usr/bin/env python3
"""
云台控制问题诊断和修复工具
Gimbal Control Issue Diagnosis and Fix Tool
"""

import sys
import os
import time
import math

# 添加路径以导入模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def analyze_gimbal_control_issues():
    """分析云台控制问题"""
    print("🔍 云台控制问题诊断分析")
    print("=" * 60)
    
    issues = [
        {
            "issue": "1. 状态更新时机问题",
            "description": "当前代码在发送控制命令后立即更新状态，但电机可能还没有实际移动到位",
            "location": "sequence_executor.py:357-359",
            "fix": "需要在运动完成后再更新状态，或者查询实际电机位置"
        },
        {
            "issue": "2. 位置验证缺失",
            "description": "没有读取电机的实际位置来验证是否到达目标角度",
            "location": "move_gimbal_coordinated方法",
            "fix": "添加位置反馈机制，查询实际电机位置"
        },
        {
            "issue": "3. 运动时间不够",
            "description": "复杂的角度变化可能需要更长时间才能完成",
            "location": "move_gimbal_coordinated方法中的time.sleep(duration)",
            "fix": "根据角度变化大小动态调整等待时间"
        },
        {
            "issue": "4. 速度计算问题",
            "description": "电机速度可能设置得过快或过慢，导致无法准确到位",
            "location": "move_gimbal_coordinated方法中的速度计算",
            "fix": "优化速度计算算法，确保合适的速度"
        },
        {
            "issue": "5. 电机控制模式",
            "description": "POS_VEL_MODE 可能需要特定的参数设置",
            "location": "damiao.py中的control_pos_vel方法",
            "fix": "检查位置速度控制模式的参数是否正确"
        }
    ]
    
    for issue in issues:
        print(f"\n🔴 {issue['issue']}")
        print(f"   📄 描述: {issue['description']}")
        print(f"   📍 位置: {issue['location']}")
        print(f"   🔧 修复: {issue['fix']}")

def create_gimbal_diagnostic_commands():
    """创建云台诊断命令"""
    print("\n🛠️ 云台诊断命令:")
    print("=" * 60)
    
    print("\n1. 查看云台详细日志:")
    print("python3 sequence_executor.py SequenceExample.json --log-vehicle-off --log-lift-off --debug")
    
    print("\n2. 只看云台和电机日志:")
    print("python3 sequence_executor.py SequenceExample.json --log-vehicle-off --log-lift-off --log-can-off --log-common-off")
    
    print("\n3. 检查CAN通信:")
    print("python3 sequence_executor.py SequenceExample.json --log-all-off --log-can-off --debug")

def suggest_fixes():
    """建议修复方案"""
    print("\n💡 建议的修复方案:")
    print("=" * 60)
    
    fixes = [
        {
            "priority": "🔥 高优先级",
            "title": "添加位置反馈验证",
            "description": "在move_gimbal_coordinated方法中添加实际位置查询",
            "implementation": """
# 在电机控制后添加位置验证
actual_positions = self.get_actual_gimbal_positions()
if actual_positions:
    self.current_gimbal['yaw'] = math.degrees(actual_positions['yaw'])
    self.current_gimbal['pitch'] = math.degrees(actual_positions['pitch'])
    self.current_gimbal['roll'] = math.degrees(actual_positions['roll'])
"""
        },
        {
            "priority": "🔥 高优先级", 
            "title": "增加运动完成检测",
            "description": "等待电机实际到达目标位置，而不是简单的时间延迟",
            "implementation": """
# 替换简单的time.sleep(duration)
self.wait_for_gimbal_completion(yaw, pitch, roll, timeout=duration*2)
"""
        },
        {
            "priority": "⚡ 中优先级",
            "title": "优化速度计算",
            "description": "根据角度变化和可用时间计算更合适的电机速度",
            "implementation": """
# 改进速度计算
yaw_vel = min(abs(dyaw) / duration * 1.2, 0.5) if duration > 0 else 0.15
pitch_vel = min(abs(dpitch) / duration * 1.2, 0.5) if duration > 0 else 0.12
roll_vel = min(abs(droll) / duration * 1.2, 0.5) if duration > 0 else 0.1
"""
        },
        {
            "priority": "🟡 低优先级",
            "title": "添加电机状态监控",
            "description": "定期检查电机状态，确保控制命令被正确执行",
            "implementation": """
# 添加电机状态监控
for motor_id in [self.yaw_motor_id, self.pitch_motor_id, self.roll_motor_id]:
    status = self.gimbal_controller.get_motor_status(motor_id)
    if not status.is_enabled or status.has_error:
        log_warning(f"电机 {motor_id} 状态异常")
"""
        }
    ]
    
    for fix in fixes:
        print(f"\n{fix['priority']} - {fix['title']}")
        print(f"📝 {fix['description']}")
        print(f"💻 实现示例:{fix['implementation']}")

def main():
    """主函数"""
    print("🎭 云台控制问题诊断工具")
    print("=" * 60)
    print("分析云台yaw, pitch, roll无法到达目标角度的原因")
    
    # 分析问题
    analyze_gimbal_control_issues()
    
    # 诊断命令
    create_gimbal_diagnostic_commands()
    
    # 修复建议
    suggest_fixes()
    
    print("\n🎯 下一步行动:")
    print("=" * 60)
    print("1. 运行诊断命令查看详细日志")
    print("2. 实施高优先级修复方案")
    print("3. 测试修复效果")
    print("4. 逐步实施其他优化")
    
    print("\n⚠️ 重要提醒:")
    print("云台控制问题通常是多因素造成的，建议:")
    print("• 首先确认电机硬件连接正常")
    print("• 检查CAN通信是否正常")
    print("• 逐步测试单个轴的控制")
    print("• 验证电机参数配置正确")

if __name__ == "__main__":
    main()