#!/usr/bin/env python3
"""
升降系统高度测试 - 验证序列执行器中的高度转换
Lift Height Test - Verify height conversion in sequence executor
"""

import time
from test_lift import test_relative_mode

def test_height_conversion():
    """测试高度转换功能"""
    print("🔧 升降系统高度转换测试")
    print("=" * 50)
    
    # 测试不同高度值
    test_cases = [
        {"height": 0.1, "expected_units": 100000, "description": "小幅上升"},
        {"height": 0.8, "expected_units": 800000, "description": "目标高度上升"},
        {"height": -0.2, "expected_units": -200000, "description": "小幅下降"},
        {"height": -0.8, "expected_units": -800000, "description": "目标高度下降"},
    ]
    
    for i, case in enumerate(test_cases, 1):
        height = case["height"]
        expected_units = case["expected_units"]
        description = case["description"]
        
        print(f"\n📋 测试案例 {i}: {description}")
        print(f"   高度: {height}m")
        print(f"   预期单位: {expected_units}")
        print(f"   转换公式: {height}m × 1,000,000 = {height * 1000000}单位")
        
        # 确认转换正确
        calculated_units = int(height * 1000000)
        if calculated_units == expected_units:
            print(f"   ✅ 转换正确")
        else:
            print(f"   ❌ 转换错误: 计算得到 {calculated_units}")
        
        # 询问是否执行实际测试
        response = input(f"   是否执行实际升降测试? (y/n): ").lower().strip()
        if response == 'y':
            print(f"   🚀 执行: test_relative_mode({expected_units})")
            try:
                test_relative_mode(expected_units)
                print(f"   ✅ 测试完成")
            except Exception as e:
                print(f"   ❌ 测试失败: {e}")
            
            # 休息一下
            print(f"   ⏳ 休息2秒...")
            time.sleep(2)
        else:
            print(f"   ⏭️ 跳过实际测试")

def test_sequence_heights():
    """测试序列中的高度值"""
    print("\n🎬 测试SequenceExample.json中的高度值")
    print("-" * 40)
    
    # SequenceExample.json中的高度值
    sequence_heights = [0.5, 0.8, 1.2, 1.0]
    
    for i, height in enumerate(sequence_heights):
        units = int(height * 1000000)
        print(f"时间点 {i}: 高度 {height}m → {units}单位")
        
        # 如果是相对移动，计算从前一个高度的差值
        if i > 0:
            prev_height = sequence_heights[i-1]
            diff = height - prev_height
            diff_units = int(diff * 1000000)
            print(f"  相对于前一高度({prev_height}m): {diff:+.1f}m → {diff_units:+d}单位")

def main():
    """主函数"""
    print("🎯 升降系统测试工具")
    print("=" * 50)
    
    while True:
        print("\n📋 选择测试类型:")
        print("1. 高度转换验证")
        print("2. 序列高度分析") 
        print("3. 自定义高度测试")
        print("0. 退出")
        
        choice = input("\n请选择 (0-3): ").strip()
        
        if choice == '1':
            test_height_conversion()
        elif choice == '2':
            test_sequence_heights()
        elif choice == '3':
            try:
                height = float(input("请输入高度值(米): "))
                units = int(height * 1000000)
                print(f"高度 {height}m → {units}单位")
                
                response = input("是否执行测试? (y/n): ").lower().strip()
                if response == 'y':
                    test_relative_mode(units)
            except ValueError:
                print("❌ 请输入有效的数字")
            except Exception as e:
                print(f"❌ 测试失败: {e}")
        elif choice == '0':
            print("👋 退出程序")
            break
        else:
            print("❌ 无效选择，请重试")

if __name__ == "__main__":
    main()