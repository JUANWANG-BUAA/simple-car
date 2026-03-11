import time

def main():
    print("Starting Demo")
    try:
        from chassis import chassis
        from damiao import motors
        from lift import lift
        
        motors.set_multi({'yaw': 15, 'pitch': -10}, velocity=5)  # 同时设置yaw和pitch位置和速度
        time.sleep(4)
        motors.close()
        
    except ImportError as e:
        print(f"Import error: {e}")
        return



if __name__ == '__main__':
    main()