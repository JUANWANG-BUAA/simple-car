import time
import math

def main():
    print("Starting Demo")
    try:
        from chassis import chassis
        from damiao import motors
        from lift import lift, ControlMode
        
        lift.set_mode(ControlMode.ABSOLUTE)
        motors.home()
        lift.home()
        print(chassis.get_battery())
        print(chassis.get_wheels())
        lift.up(100000, 1000, 20, wait=False)
        chassis.turn_left(0.5, 60.0, duration=0.1)
        motors.set_multi({'yaw': 30, 'pitch': -20}, velocity=5)  # 同时设置yaw和pitch位置和速度
        while True:
            time.sleep(0.1)
            print(f"chassis theta: {math.degrees(chassis.get_odometry()['y'])}")
            

        print("Demo Finished")
        result = motors.get_all_pos()
        print(result)

        motors.close()
        chassis.close()
        lift.close()

    except ImportError as e:
        print(f"Import error: {e}")
        return



if __name__ == '__main__':
    main()