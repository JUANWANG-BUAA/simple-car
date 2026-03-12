import time

def main():
    print("---Starting...")
    from damiao import motors, set_damiao_logger
    from lift import lift, ControlMode
    from chassis import chassis
    from log import Logger
    
    session = Logger("damiao", enable_can=True)
    set_damiao_logger(session.module("damiao"))
    
    lift.set_mode(ControlMode.ABSOLUTE)
    lift.home()
    lift.down(550000, (int)(550000 / 30 / 100))
    motors.set_pos('pitch', 22, 22 / 30)
    chassis.forward(0.1, 0.1)
    
    # 轮询位置直到到达目标或超时
    start = time.time()
    while True:
        time_line = time.time() - start
        time_less = 30.0 - time_line + 1e-9
        lift_pos = abs(lift.get_position())
        motor_pos = motors.get_pos('pitch')
        lift.down(550000, (int)((550000 - lift_pos) / (time_less) / 100))
        motors.set_pos('pitch', 22, (22 - motor_pos) / (time_less))
        print(f'[Lift] Position: {lift.get_position()} |'
              f'[Motors] Position: {motors.get_all_pos()} |'
              f'[Chassis] Position: {chassis.get_odometry()} (time: {time_line:.2f})')
        time.sleep(0.1)
        if time_line > 30.0:
            chassis.stop()
            break
        
        
    lift.close()
    chassis.close()
    motors.close()
    session.close()



if __name__ == '__main__':
    main()
