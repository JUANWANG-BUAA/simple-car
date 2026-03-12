import time

def main():
    print("---Starting...")
    from damiao import motors
    from lift import lift, ControlMode
    from chassis import chassis
    
    lift.set_mode(ControlMode.ABSOLUTE)
    lift.home()
    lift.up(1000000, 1000)
    
    # 轮询位置直到到达目标或超时
    start = time.time()
    while time.time() - start < 15:
        pos = lift.get_position()
        print(f"Position: {pos}")
        if pos >= 1000000:
            print("Target reached!")
            break
        time.sleep(0.2)
    else:
        print("Timeout!")
        
    lift.close()
    chassis.close()
    motors.close()



if __name__ == '__main__':
    main()
