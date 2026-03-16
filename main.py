#!/usr/bin/env python3
"""
主程序 - 使用新日志系统
"""
import time


def main():
    print("---Starting...")
    
    # 导入模块
    from damiao import motors, set_damiao_logger
    from lift import lift, ControlMode, set_lift_logger
    from chassis import chassis, set_chassis_logger
    from log import Logger
    
    # 创建日志会话（自动使用时间戳命名）
    log = Logger(log_dir="log_file/main", enable_can=True)
    print(f"[Main] Log session: {log.session_dir}")
    
    # 设置各模块日志
    set_damiao_logger(log.module('damiao'))
    set_lift_logger(log.module('lift'))
    set_chassis_logger(log.module('chassis'))
    
    # 主日志
    main_log = log.module('main')
    main_log.info('Starting sequence')
    
    # 初始化系统
    lift.set_mode(ControlMode.ABSOLUTE)
    lift.home()
    lift.down(550000, int(550000 / 30 / 100))
    motors.set_pos('pitch', 22, 22 / 30)
    chassis.forward(0.1, 0.1)
    
    # 轮询位置直到到达目标或超时
    start = time.time()
    while True:
        time_line = time.time() - start
        time_less = 30.0 - time_line + 1e-9
        
        lift_pos = abs(lift.get_position())
        motor_pos = motors.get_pos('pitch')
        
        # 动态调速
        lift.down(550000, int((550000 - lift_pos) / (time_less) / 100))
        motors.set_pos('pitch', 22, (22 - motor_pos) / (time_less))
        
        # 记录状态
        main_log.state(
            time=time_line,
            lift_pos=lift_pos / 1000000,  # 转换为米
            motor_pos=motor_pos,
            car_x=chassis.get_odometry()['x']
        )
        
        # 每1秒强制刷新日志，确保可以实时查看
        if int(time_line * 10) % 10 == 0:
            main_log.flush()
        
        time.sleep(0.1)
        
        if time_line > 30.0:
            chassis.stop()
            break
    
    main_log.info('Sequence completed')
    main_log.flush()  # 最终刷新
    
    # 关闭系统
    lift.close()
    chassis.close()
    motors.close()
    log.close()
    
    print(f"---Finished. Log saved to: {log.session_dir}")


if __name__ == '__main__':
    main()
