# 运动速度限制：最大1200 (超过此值会被自动限制)
import time  # 关键：显式导入time模块
from upDown import CANController

def test_relative_mode(distance=100000, speed=1000):
    """测试相对位置模式
    
    Args:
        distance: 移动距离，应为正数 (如 10000, 50000, 100000, 600000)
        speed: 运动速度，最大1200 (如 500, 800, 1000, 1200)
    """
    # 限制速度不超过1200
    speed = min(max(speed, 1), 1200)
    print(f"\n===== 测试相对位置模式 (距离: {distance}, 速度: {speed}) =====")
    ctl = CANController(can_channel="can1", bitrate=250000, mode=0, speed=speed)
    try:
        ctl.start()
        print("1. 查询当前位置")
        start_pos = ctl.query()
        print(f"   当前初始位置: {start_pos}")
        if start_pos is None:
            print("   查询初始位置失败，退出测试")
            return
        
        print(f"2. 执行上升动作，目标距离: {distance}, 速度: {speed}")
        ctl.up(duration=10.0, distance=distance, speed=speed)
        
        print("3. 查询上升后位置")
        up_pos = ctl.query()
        print(f"   上升后位置: {up_pos}")
        
        time.sleep(2)  # 等待系统稳定
        
        print(f"4. 执行下降动作，目标距离: {distance}, 速度: {speed}")
        ctl.down(duration=10.0, distance=distance, speed=speed)
        
        print("5. 查询下降后位置")
        final_pos = ctl.query()
        print(f"   下降后位置: {final_pos}")
        
        # 计算移动精度
        if start_pos is not None and final_pos is not None:
            error = abs(final_pos - start_pos)
            print(f"   往返误差: {error} (预期接近0)")
            if error <= 100:
                print("   ✅ 往返精度良好")
            else:
                print("   ⚠️ 往返误差较大")
                
    except Exception as e:
        import traceback
        print(f"   测试过程中出错: {str(e)}")
        traceback.print_exc()
    finally:
        ctl.stop()

def test_absolute_mode(speed=1000):
    """测试绝对位置模式"""
    # 限制速度不超过1200
    speed = min(max(speed, 1), 1200)
    print(f"\n===== 测试绝对位置模式 (速度: {speed}) =====")
    ctl = CANController(can_channel="can1", bitrate=250000, mode=1, speed=speed)  # mode=1: 绝对位置模式
  
    try:
        ctl.start()
        
        print("1. 查询当前位置")
        pos = ctl.query()
        print(f"   当前位置: {pos}")
        
        print("2. 移动到位置10000")
        ctl.move_to(10000)
        time.sleep(3)  # 等待移动完成
        pos = ctl.query()
        print(f"   当前位置: {pos}")
      
        print("3. 移动到位置-10000")
        ctl.move_to(-10000)
        time.sleep(3)  # 等待移动完成
        pos = ctl.query()
        print(f"   当前位置: {pos}")
      
        print("4. 移动到位置0（原点）")
        ctl.move_to(0)
        time.sleep(3)  # 等待移动完成
        pos = ctl.query()
        print(f"   当前位置: {pos}")
      
    except Exception as e:
        print(f"   测试过程中出错: {str(e)}")
    finally:
        ctl.stop()

def test_speed_variations():
    """测试不同速度参数"""
    print(f"\n===== 测试不同速度参数 =====")
    speeds = [300, 500, 800, 1000, 1200]  # 不同速度测试，最大1200
    distance = 50000  # 固定距离
    
    for speed in speeds:
        print(f"\n--- 测试速度: {speed} ---")
        # 确保速度不超过1200
        limited_speed = min(max(speed, 1), 1200)
        ctl = CANController(can_channel="can1", bitrate=250000, mode=0, speed=limited_speed)
        try:
            ctl.start()
            start_pos = ctl.query()
            print(f"起始位置: {start_pos}")
            
            # 记录开始时间
            start_time = time.time()
            
            # 上升
            ctl.up(duration=10.0, distance=distance, speed=speed)
            
            # 记录结束时间
            end_time = time.time()
            elapsed = end_time - start_time
            
            end_pos = ctl.query()
            print(f"结束位置: {end_pos}")
            print(f"用时: {elapsed:.2f}秒")
            
            if start_pos is not None and end_pos is not None:
                actual_distance = end_pos - start_pos
                print(f"实际移动距离: {actual_distance} (目标: {distance})")
                
        except Exception as e:
            print(f"速度{speed}测试失败: {str(e)}")
        finally:
            ctl.stop()
            time.sleep(2)  # 设备复位间隔

def test_distance_variations():
    """测试不同距离参数"""
    print(f"\n===== 测试不同距离参数 =====")
    distances = [10000, 50000, 100000, 200000]  # 不同距离测试
    speed = 1000  # 固定速度，最大1200
    
    for distance in distances:
        print(f"\n--- 测试距离: {distance} ---")
        ctl = CANController(can_channel="can1", bitrate=250000, mode=0, speed=speed)
        try:
            ctl.start()
            start_pos = ctl.query()
            print(f"起始位置: {start_pos}")
            
            # 上升
            ctl.up(duration=15.0, distance=distance, speed=speed)
            
            up_pos = ctl.query()
            print(f"上升后位置: {up_pos}")
            
            if start_pos is not None and up_pos is not None:
                actual_distance = up_pos - start_pos
                error = abs(actual_distance - distance)
                print(f"实际移动距离: {actual_distance} (目标: {distance})")
                print(f"距离误差: {error}")
                
                if error <= distance * 0.05:  # 5%误差容忍
                    print("✅ 距离精度良好")
                else:
                    print("⚠️ 距离误差较大")
                
        except Exception as e:
            print(f"距离{distance}测试失败: {str(e)}")
        finally:
            ctl.stop()
            time.sleep(2)  # 设备复位间隔

if __name__ == "__main__":
    # 注意：速度参数已限制在1-1200范围内，以确保设备安全运行
    
    # 基础功能测试
    print("=== 基础功能测试 ===")
    test_relative_mode(distance=100000, speed=1000)
    time.sleep(3)
    
    # 速度参数测试
    print("\n=== 速度参数测试 ===")
    test_speed_variations()
    time.sleep(3)
    
    # 距离参数测试
    print("\n=== 距离参数测试 ===")
    test_distance_variations()
    time.sleep(3)
    
    # 绝对位置模式测试
    print("\n=== 绝对位置模式测试 ===")
    test_absolute_mode(speed=1000)