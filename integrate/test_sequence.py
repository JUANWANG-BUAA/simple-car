#!/usr/bin/env python3
"""
序列执行器使用示例
Example usage of the sequence executor
"""

import time
from sequence_executor import SequenceExecutor

def main():
    """主函数"""
    print("🎬 数据采集车序列执行器 - 示例测试")
    print("=" * 50)
    
    # 使用示例JSON文件
    sequence_file = "SequenceExample.json"
    
    try:
        print(f"📁 加载序列文件: {sequence_file}")
        
        # 创建并运行序列执行器
        with SequenceExecutor(sequence_file) as executor:
            print("\n🚀 开始执行序列...")
            print("💡 提示: 按Ctrl+C可以随时停止执行")
            print("-" * 50)
            
            executor.run_sequence()
            
    except KeyboardInterrupt:
        print("\n\n⏹️ 用户中断序列执行")
    except FileNotFoundError:
        print(f"\n❌ 序列文件不存在: {sequence_file}")
        print("请确保SequenceExample.json文件在当前目录中")
    except Exception as e:
        print(f"\n❌ 序列执行失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n👋 程序结束")

if __name__ == "__main__":
    main()