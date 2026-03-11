import can
import time
import os
import sys
import threading
import json
import csv
from datetime import datetime
from collections import defaultdict

# 导入统一日志系统
from logging_system import (
    log_vehicle, log_vehicle_detail, log_can, log_debug, log_error, log_success, log_warning, log_info
)

# CAN配置
CAN_INTERFACE = 'can2'
BITRATE = 500000

# 档位定义
GEAR_P = 0x01  # 驻车档
GEAR_R = 0x02  # 后退档
GEAR_N = 0x03  # 空档
GEAR_D = 0x04  # 前进档

# 转向方向
STEERING_LEFT = 1    # 左转
STEERING_RIGHT = -1  # 右转
STEERING_CENTER = 0  # 直行

# 需要监控的CAN ID
MONITORED_IDS = {
    0x18C4D1D0: "控制命令",
    0x98C4D2D0: "目标车速命令", 
    0x18C4D1EF: "控制反馈",
    0x18C4D2EF: "目标档位反馈",
    0x18C4D6EF: "左前轮反馈",
    0x18C4D7EF: "左后轮反馈", 
    0x18C4D8EF: "右后轮反馈",
    0x18C4D9EF: "右前轮反馈",
    0x18C4DAEF: "IO反馈",
    0x18C4EAEF: "诊断反馈",
    0x18C4E1EF: "电池基本信息",
    0x18C4E2EF: "电池状态标志信息"
}

# 全局变量存储接收到的消息
received_messages = defaultdict(list)
monitoring_active = True
battery_data = {}  # 存储电池基本数据
battery_flag_data = {}  # 存储电池状态标志数据
data_log = []  # 数据日志

# 数据记录配置
LOG_ENABLED = True
LOG_FILE = f"can_data_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
BATTERY_FLAG_LOG_FILE = f"battery_flag_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

def init_data_log():
    """初始化数据记录文件"""
    if LOG_ENABLED:
        with open(LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'can_id', 'message_type', 'voltage', 'current', 
                           'remaining_capacity', 'alive_count', 'checksum'])
        
        with open(BATTERY_FLAG_LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['timestamp', 'can_id', 'message_type', 'soc', 'single_ov', 
                           'single_uv', 'ov', 'uv', 'charge_ot', 'charge_ut', 'discharge_ot',
                           'discharge_ut', 'charge_oc', 'discharge_oc', 'short', 'ic_error',
                           'lock_mos', 'charge_state', 'hight_temperature', 'low_temperature',
                           'alive_count', 'checksum'])

def log_battery_data(timestamp, can_id, msg_type, data):
    """记录电池数据到文件"""
    if LOG_ENABLED and data:
        with open(LOG_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                hex(can_id),
                msg_type,
                data.get('电压', 'N/A'),
                data.get('电流', 'N/A'), 
                data.get('剩余容量', 'N/A'),
                data.get('alive计数器', 'N/A'),
                data.get('校验和', 'N/A')
            ])

def log_battery_flag_data(timestamp, can_id, msg_type, data):
    """记录电池状态标志数据到文件"""
    if LOG_ENABLED and data:
        with open(BATTERY_FLAG_LOG_FILE, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp,
                hex(can_id),
                msg_type,
                data.get('SOC', 'N/A'),
                data.get('单体过压保护', 'N/A'),
                data.get('单体欠压保护', 'N/A'),
                data.get('整组过压保护', 'N/A'),
                data.get('整组欠压保护', 'N/A'),
                data.get('充电过温保护', 'N/A'),
                data.get('充电低温保护', 'N/A'),
                data.get('放电过温保护', 'N/A'),
                data.get('放电低温保护', 'N/A'),
                data.get('充电过流保护', 'N/A'),
                data.get('放电过流保护', 'N/A'),
                data.get('短路保护', 'N/A'),
                data.get('前端检测IC错误', 'N/A'),
                data.get('软件锁定MOS', 'N/A'),
                data.get('充电状态反馈', 'N/A'),
                data.get('最高温度', 'N/A'),
                data.get('最低温度', 'N/A'),
                data.get('alive计数器', 'N/A'),
                data.get('校验和', 'N/A')
            ])

def check_can_interface():
    """检查CAN接口状态"""
    try:
        if os.system(f"ip link show {CAN_INTERFACE} > /dev/null 2>&1") != 0:
            print(f"错误：接口 {CAN_INTERFACE} 不存在")
            return False
      
        if os.system(f"ip link show {CAN_INTERFACE} | grep -q UP") != 0:
            print(f"警告：接口 {CAN_INTERFACE} 未启用")
            print("尝试启用接口...")
            os.system(f"sudo ip link set {CAN_INTERFACE} up")
            return os.system(f"ip link show {CAN_INTERFACE} | grep -q UP") == 0
        return True
    except Exception as e:
        print(f"检查接口错误: {e}")
        return False

def init_can_bus():
    """初始化CAN总线"""
    try:
        bus = can.interface.Bus(
            channel=CAN_INTERFACE,
            bitrate=BITRATE,
            bustype='socketcan',
            receive_own_messages=True
        )
        return bus
    except can.CanError as e:
        print(f"CAN初始化错误: {e}")
        return None
    except Exception as e:
        print(f"其他初始化错误: {e}")
        return None

def parse_battery_info(data):
    """解析电池信息消息 (0x18C4E1EF)"""
    if len(data) < 8:
        return {}
    
    # 小端序解析 (Intel格式)
    # 电压: 16位无符号, 0.01精度, 单位V
    voltage = (data[1] << 8 | data[0]) * 0.01
    
    # 电流: 16位有符号, 0.01精度, 单位A
    current_raw = (data[3] << 8 | data[2])
    if current_raw & 0x8000:  # 处理有符号数
        current_raw = current_raw - 0x10000
    current = current_raw * 0.01
    
    # 剩余容量: 16位无符号, 0.01精度, 单位Ah
    remaining_capacity = (data[5] << 8 | data[4]) * 0.01
    
    # Alive计数器: 4位无符号
    alive_count = (data[6] >> 4) & 0x0F
    
    # 校验和: 8位无符号
    checksum = data[7]
    
    return {
        "电压": round(voltage, 2),
        "电流": round(current, 2),
        "剩余容量": round(remaining_capacity, 2),
        "alive计数器": alive_count,
        "校验和": checksum
    }

def parse_battery_flag_info(data):
    """解析电池状态标志信息消息 (0x18C4E2EF)"""
    if len(data) < 8:
        return {}
    
    result = {}
    
    # 字节0: SOC (剩余电量百分比)
    result["SOC"] = data[0]  # 0-100%
    
    # 字节1: 各种保护标志
    byte1 = data[1]
    result["单体过压保护"] = (byte1 >> 0) & 0x01
    result["单体欠压保护"] = (byte1 >> 1) & 0x01
    result["整组过压保护"] = (byte1 >> 2) & 0x01
    result["整组欠压保护"] = (byte1 >> 3) & 0x01
    result["充电过温保护"] = (byte1 >> 4) & 0x01
    result["充电低温保护"] = (byte1 >> 5) & 0x01
    result["放电过温保护"] = (byte1 >> 6) & 0x01
    result["放电低温保护"] = (byte1 >> 7) & 0x01
    
    # 字节2: 更多保护标志和充电状态
    byte2 = data[2]
    result["充电过流保护"] = (byte2 >> 0) & 0x01
    result["放电过流保护"] = (byte2 >> 1) & 0x01
    result["短路保护"] = (byte2 >> 2) & 0x01
    result["前端检测IC错误"] = (byte2 >> 3) & 0x01
    result["软件锁定MOS"] = (byte2 >> 4) & 0x01
    
    # 充电状态反馈 (2位)
    charge_state = (byte2 >> 5) & 0x03
    charge_state_map = {
        0: "未充电",
        1: "手动充电", 
        2: "前充电桩充电",
        3: "后充电桩充电"
    }
    result["充电状态反馈"] = charge_state_map.get(charge_state, "未知")
    
    # 字节3-4: 温度信息 (12位有符号, 0.1℃精度)
    # 最高温度
    high_temp_raw = ((data[3] << 4) | (data[4] >> 4)) & 0xFFF
    if high_temp_raw & 0x800:  # 处理有符号数 (12位)
        high_temp_raw = high_temp_raw - 0x1000
    result["最高温度"] = round(high_temp_raw * 0.1, 1)
    
    # 最低温度  
    low_temp_raw = ((data[4] & 0x0F) << 8) | data[5]
    if low_temp_raw & 0x800:  # 处理有符号数 (12位)
        low_temp_raw = low_temp_raw - 0x1000
    result["最低温度"] = round(low_temp_raw * 0.1, 1)
    
    # 字节6: Alive计数器
    result["alive计数器"] = (data[6] >> 4) & 0x0F
    
    # 字节7: 校验和
    result["校验和"] = data[7]
    
    return result

def parse_ctrl_fb(data):
    """解析控制反馈消息 (0x18C4D1EF)"""
    if len(data) < 8:
        return {}
  
    return {
        "档位": data[0] & 0x0F,
        "线速度": (data[1] << 4) | (data[2] & 0xF0) | ((data[3] & 0x0F) << 12),
        "角速度": (data[3] >> 4) | (data[4] << 4),
        "侧偏角": (data[4] >> 4) | (data[5] << 4),
        "alive计数器": (data[6] >> 4) & 0x0F,
        "校验和": data[7]
    }

def parse_target_gear_fb(data):
    """解析目标档位反馈消息 (0x18C4D2EF)"""
    if len(data) < 8:
        return {}
  
    return {
        "目标档位": data[0] & 0x0F,
        "目标速度": (data[1] << 4) | (data[2] & 0xF0),
        "目标转向角": (data[2] >> 4) | (data[3] << 4),
        "目标制动": (data[4] & 0x0F),
        "模式": (data[5] >> 4) & 0x0F,
        "alive计数器": (data[6] >> 4) & 0x0F,
        "校验和": data[7]
    }

def parse_wheel_fb(data, wheel_type):
    """解析轮速反馈消息 (0x18C4D6EF, 0x18C4D7EF, 0x18C4D8EF, 0x18C4D9EF)"""
    if len(data) < 8:
        return {}
  
    return {
        wheel_type + "速度": (data[0] << 4) | (data[1] & 0xF0),
        wheel_type + "脉冲": (data[1] >> 4) | (data[2] << 4) | (data[3] << 12),
        "alive计数器": (data[6] >> 4) & 0x0F,
        "校验和": data[7]
    }

def parse_io_fb(data):
    """解析IO反馈消息 (0x18C4DAEF)"""
    if len(data) < 8:
        return {}
  
    return {
        "IO使能": data[0] & 0x01,
        "近光灯": (data[1] >> 0) & 0x01,
        "远光灯": (data[1] >> 1) & 0x01,
        "转向灯": data[1] & 0x03,
        "制动灯": (data[1] >> 2) & 0x01,
        "示廓灯": (data[1] >> 3) & 0x01,
        "雾灯": (data[1] >> 4) & 0x01,
        "扬声器": (data[2] >> 0) & 0x01,
        "充电状态": (data[5] >> 0) & 0x01,
        "alive计数器": (data[6] >> 4) & 0x0F,
        "校验和": data[7]
    }

def parse_diag_fb(data):
    """解析诊断反馈消息 (0x18C4EAEF)"""
    if len(data) < 8:
        return {}
  
    return {
        "EHB故障代码": (data[2] << 4) | (data[3] & 0xF0),
        "驱动故障代码": (data[3] >> 4) | (data[4] << 4),
        "充电状态": data[5] & 0x0F,
        "alive计数器": (data[6] >> 4) & 0x0F,
        "校验和": data[7]
    }

def monitor_can_bus(bus):
    """监控CAN总线上的消息"""
    global monitoring_active, battery_data, battery_flag_data
  
    print(f"开始监控CAN总线 {CAN_INTERFACE}...")
    print("按Ctrl+C停止监控")
  
    try:
        while monitoring_active:
            msg = bus.recv(timeout=0.1)
            if msg is not None:
                id_hex = f"0x{msg.arbitration_id:08X}"
                id_name = MONITORED_IDS.get(msg.arbitration_id, "未知ID")
                data_hex = msg.data.hex()
                timestamp = datetime.now().isoformat()
              
                # 存储消息
                received_messages[id_hex].append(msg)
              
                # 解析特定ID的消息
                parsed = {}
                if msg.arbitration_id == 0x18C4E1EF:  # 电池基本信息
                    parsed = parse_battery_info(msg.data)
                    battery_data = parsed  # 更新全局电池数据
                    # 记录电池数据
                    log_battery_data(timestamp, msg.arbitration_id, id_name, parsed)
                elif msg.arbitration_id == 0x18C4E2EF:  # 电池状态标志信息
                    parsed = parse_battery_flag_info(msg.data)
                    battery_flag_data = parsed  # 更新全局电池状态标志数据
                    # 记录电池状态标志数据
                    log_battery_flag_data(timestamp, msg.arbitration_id, id_name, parsed)
                elif msg.arbitration_id == 0x18C4D1EF:
                    parsed = parse_ctrl_fb(msg.data)
                elif msg.arbitration_id == 0x18C4D2EF:
                    parsed = parse_target_gear_fb(msg.data)
                elif msg.arbitration_id in [0x18C4D6EF, 0x18C4D7EF, 0x18C4D8EF, 0x18C4D9EF]:
                    wheel_type = "左前"
                    if msg.arbitration_id == 0x18C4D7EF:
                        wheel_type = "左后"
                    elif msg.arbitration_id == 0x18C4D8EF:
                        wheel_type = "右后"
                    elif msg.arbitration_id == 0x18C4D9EF:
                        wheel_type = "右前"
                    parsed = parse_wheel_fb(msg.data, wheel_type)
                elif msg.arbitration_id == 0x18C4DAEF:
                    parsed = parse_io_fb(msg.data)
                elif msg.arbitration_id == 0x18C4EAEF:
                    parsed = parse_diag_fb(msg.data)
              
                # 显示消息
                print(f"\n[{timestamp}] [接收] {id_name} ({id_hex}) 数据: {data_hex}")
                if parsed:
                    print("解析结果:")
                    for key, value in parsed.items():
                        print(f"  {key}: {value}")
              
                # 特殊判断逻辑
                if msg.arbitration_id == 0x18C4EAEF:
                    diag = parse_diag_fb(msg.data)
                    if diag.get("EHB故障代码", 0) != 0:
                        print(f"⚠️ 警告：检测到EHB故障代码: {diag['EHB故障代码']}")
                    if diag.get("驱动故障代码", 0) != 0:
                        print(f"⚠️ 警告：检测到驱动故障代码: {diag['驱动故障代码']}")
                  
                    if diag.get("充电状态", 0) == 0:
                        log_info("车辆正在充电")
                    else:
                        log_info("车辆未充电")
              
                if msg.arbitration_id == 0x18C4DAEF:
                    io = parse_io_fb(msg.data)
                    if io.get("转向灯", 0) == 1:
                        print("🚦 左转向灯开启")
                    elif io.get("转向灯", 0) == 2:
                        print("🚦 右转向灯开启")
                  
                    if io.get("制动灯", 0):
                        print("🚨 制动灯开启")
                  
                    if io.get("IO使能", 0):
                        print("✅ IO使能状态: 开启")
                    else:
                        print("❌ IO使能状态: 关闭")
                
                # 电池状态监控
                if msg.arbitration_id == 0x18C4E1EF:
                    battery = parse_battery_info(msg.data)
                    voltage = battery.get("电压", 0)
                    current = battery.get("电流", 0)
                    capacity = battery.get("剩余容量", 0)
                    
                    # 电池状态判断
                    if voltage < 300:  # 假设300V为低电压阈值
                        print("🔋⚠️ 警告：电池电压过低！")
                    elif voltage > 450:  # 假设450V为高电压阈值  
                        print("🔋⚠️ 警告：电池电压过高！")
                    else:
                        print(f"🔋 电池状态正常 - 电压: {voltage}V, 电流: {current}A, 剩余容量: {capacity}Ah")
                    
                    # 充电状态判断
                    if current < 0:
                        print("🔌 电池正在放电")
                    elif current > 0:
                        print("🔌 电池正在充电")
                
                # 电池状态标志监控
                if msg.arbitration_id == 0x18C4E2EF:
                    battery_flag = parse_battery_flag_info(msg.data)
                    soc = battery_flag.get("SOC", 0)
                    high_temp = battery_flag.get("最高温度", 0)
                    low_temp = battery_flag.get("最低温度", 0)
                    
                    print(f"🔋 电池SOC: {soc}%")
                    print(f"🌡️ 电池温度 - 最高: {high_temp}℃, 最低: {low_temp}℃")
                    
                    # 检查各种保护状态
                    protections = [
                        "单体过压保护", "单体欠压保护", "整组过压保护", "整组欠压保护",
                        "充电过温保护", "充电低温保护", "放电过温保护", "放电低温保护",
                        "充电过流保护", "放电过流保护", "短路保护", "前端检测IC错误", "软件锁定MOS"
                    ]
                    
                    active_protections = []
                    for protection in protections:
                        if battery_flag.get(protection, 0) == 1:
                            active_protections.append(protection)
                    
                    if active_protections:
                        print("🚨 激活的保护功能:")
                        for protection in active_protections:
                            print(f"   ⚠️ {protection}")
                    else:
                        print("✅ 所有保护功能正常")
                    
                    # 充电状态
                    charge_state = battery_flag.get("充电状态反馈", "未知")
                    print(f"🔌 充电状态: {charge_state}")
    except KeyboardInterrupt:
        print("\n监控已停止")
    except Exception as e:
        print(f"监控错误: {e}")

def send_control_command(bus, gear=GEAR_D, speed=0.0, steering_angle=0.0, brake=0):
    """
    发送控制命令到CAN总线
    
    参数:
    - bus: CAN总线对象
    - gear: 档位 (GEAR_P, GEAR_R, GEAR_N, GEAR_D)
    - speed: 速度 (m/s), 正值前进，负值后退
    - steering_angle: 转向角度 (°), 正值左转，负值右转
    - brake: 制动力度 (0-15)
    """
    # 根据速度和档位确定实际档位
    if gear == GEAR_D and speed < 0:
        gear = GEAR_R
        speed = abs(speed)
    elif gear == GEAR_R and speed > 0:
        gear = GEAR_D
        speed = abs(speed)
    
    # 将速度转换为协议值 (0.001 m/s 精度)
    speed_value = int(abs(speed) / 0.001)
    
    # 限制速度值在有效范围内 (0-65535 对应 0-65.535 m/s)
    speed_value = max(0, min(65535, speed_value))
    
    # 将转向角度转换为协议值 (0.01° 精度)
    steering_value = int(steering_angle / 0.01)
    
    # 限制转向角度在有效范围内 (-32768 到 32767 对应 -327.68° 到 327.67°)
    # 车辆内部软限位为 -32° 到 32°，对应 -3200 到 3200
    steering_value = max(-3200, min(3200, steering_value))
    if steering_value < 0:
        steering_value = steering_value & 0xFFFF  # 转换为16位有符号
    
    # 构建8字节数据
    data = bytearray(8)
    
    # 字节0: 档位(4位) + 速度低4位
    data[0] = (gear & 0x0F) | ((speed_value & 0x0F) << 4)
    
    # 字节1: 速度中8位
    data[1] = (speed_value >> 4) & 0xFF
    
    # 字节2: 速度高4位 + 转向角低4位
    data[2] = ((speed_value >> 12) & 0x0F) | ((steering_value & 0x0F) << 4)
    
    # 字节3: 转向角中8位
    data[3] = (steering_value >> 4) & 0xFF
    
    # 字节4: 转向角高4位 + 制动低4位
    data[4] = ((steering_value >> 12) & 0x0F) | ((brake & 0x0F) << 4)
    
    # 字节5: 制动高4位 + 保留位
    data[5] = (brake >> 4) & 0x0F
    
    # 字节6: Alive计数器(4位) + 保留位
    if not hasattr(send_control_command, 'alive_counter'):
        send_control_command.alive_counter = 0
    data[6] = (send_control_command.alive_counter & 0x0F) << 4
    
    # 字节7: 校验和 (字节0-6的异或)
    checksum = 0
    for i in range(7):
        checksum ^= data[i]
    data[7] = checksum
    
    # 创建并发送CAN帧
    msg = can.Message(
        arbitration_id=0x98C4D2D0,  # 目标车速命令ID
        data=data,
        is_extended_id=True
    )
    bus.send(msg)
    
    # 更新Alive计数器 (0-15循环)
    send_control_command.alive_counter = (send_control_command.alive_counter + 1) % 16
    
    return msg

def send_speed_command(bus, speed):
    """发送目标车速命令 (保持向后兼容)"""
    return send_control_command(bus, gear=GEAR_D, speed=speed, steering_angle=0.0)

def move_forward(bus, speed=0.5, duration=1.0):
    """前进"""
    log_vehicle(f"前进 - 速度: {speed} m/s, 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        msg = send_control_command(bus, gear=GEAR_D, speed=speed, steering_angle=0.0)
        time.sleep(0.01)
    return msg

def move_backward(bus, speed=0.5, duration=1.0):
    """后退"""
    log_vehicle(f"后退 - 速度: {speed} m/s, 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        # 使用负速度值来明确表示后退
        msg = send_control_command(bus, gear=GEAR_D, speed=-speed, steering_angle=0.0)
        time.sleep(0.01)
    return msg

def turn_left(bus, speed=0.3, steering_angle=15.0, duration=1.0):
    """左转"""
    log_vehicle_detail(f"左转 - 速度: {speed} m/s, 转向角: {steering_angle}°, 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        msg = send_control_command(bus, gear=GEAR_D, speed=speed, steering_angle=steering_angle)
        time.sleep(0.01)
    return msg

def turn_right(bus, speed=0.3, steering_angle=-15.0, duration=1.0):
    """右转"""
    print(f"↱ 右转 - 速度: {speed} m/s, 转向角: {steering_angle}°, 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        msg = send_control_command(bus, gear=GEAR_D, speed=speed, steering_angle=steering_angle)
        time.sleep(0.01)
    return msg

def turn_left_backward(bus, speed=0.3, steering_angle=15.0, duration=1.0):
    """左后转"""
    print(f"↲ 左后转 - 速度: {speed} m/s, 转向角: {steering_angle}°, 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        msg = send_control_command(bus, gear=GEAR_R, speed=speed, steering_angle=steering_angle)
        time.sleep(0.01)
    return msg

def turn_right_backward(bus, speed=0.3, steering_angle=-15.0, duration=1.0):
    """右后转"""
    print(f"↳ 右后转 - 速度: {speed} m/s, 转向角: {steering_angle}°, 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        msg = send_control_command(bus, gear=GEAR_R, speed=speed, steering_angle=steering_angle)
        time.sleep(0.01)
    return msg

def stop_vehicle(bus, duration=1.0):
    """停止车辆"""
    log_vehicle(f"停止车辆 - 时间: {duration}秒")
    start_time = time.time()
    while time.time() - start_time < duration:
        msg = send_control_command(bus, gear=GEAR_D, speed=0.0, steering_angle=0.0)
        time.sleep(0.01)
    return msg

def demo_movement(bus):
    """演示各种运动模式"""
    print("\n" + "="*50)
    print("开始运动演示")
    print("="*50)
    
    # 前进
    move_forward(bus, speed=0.1, duration=3.0)
    stop_vehicle(bus, duration=1.0)
    
    # 后退
    move_backward(bus, speed=-0.1, duration=2.0)
    stop_vehicle(bus, duration=1.0)
    
    # 左转
    turn_left(bus, speed=0.1, steering_angle=20.0, duration=2.0)
    stop_vehicle(bus, duration=1.0)
    
    # 右转
    turn_right(bus, speed=0.1, steering_angle=-20.0, duration=2.0)
    stop_vehicle(bus, duration=1.0)
    
    # 左后转
    turn_left_backward(bus, speed=-0.1, steering_angle=15.0, duration=2.0)
    stop_vehicle(bus, duration=1.0)
    
    # 右后转
    turn_right_backward(bus, speed=-0.1, steering_angle=-15.0, duration=2.0)
    stop_vehicle(bus, duration=1.0)
    
    print("\n✅ 运动演示完成")

def print_battery_status():
    """打印当前电池状态"""
    if battery_data or battery_flag_data:
        print("\n" + "="*60)
        print("当前电池状态:")
        print("="*60)
        
        if battery_data:
            print("基本参数:")
            for key, value in battery_data.items():
                print(f"  {key}: {value}")
        
        if battery_flag_data:
            print("\n状态标志:")
            for key, value in battery_flag_data.items():
                print(f"  {key}: {value}")
        
        print("="*60)
    else:
        print("暂无电池数据")

def battery_monitor_thread():
    """电池监控线程 - 定期显示电池状态"""
    while monitoring_active:
        print_battery_status()
        time.sleep(10)  # 每10秒显示一次电池状态

def main():
    global monitoring_active
  
    print(f"连接到 {CAN_INTERFACE}...")
    
    # 初始化数据记录
    init_data_log()
    print(f"数据记录已启动，日志文件: {LOG_FILE}")
    print(f"电池状态标志日志文件: {BATTERY_FLAG_LOG_FILE}")
  
    # 检查物理接口状态
    if not check_can_interface():
        print("无法初始化CAN接口，程序退出")
        sys.exit(1)
  
    bus = init_can_bus()
    if bus is None:
        print("无法创建CAN总线实例，程序退出")
        sys.exit(1)
  
    try:
        # 启动监控线程
        monitor_thread = threading.Thread(target=monitor_can_bus, args=(bus,))
        monitor_thread.daemon = True
        monitor_thread.start()
        
        # 启动电池状态显示线程
        battery_thread = threading.Thread(target=battery_monitor_thread)
        battery_thread.daemon = True
        battery_thread.start()
      
        # 等待1秒让监控线程启动
        time.sleep(1)
      
        # 首先发送使能命令 - 切换到D档
        print("发送使能信号 - 切换到D档...")
        for i in range(5):
            msg = send_control_command(bus, gear=GEAR_D, speed=0.0, steering_angle=0.0)
            print(f"使能命令 {i+1}: ID=0x{msg.arbitration_id:X}, 数据={msg.data.hex()}")
            time.sleep(0.2)
        
        # 运行运动演示
        demo_movement(bus)
        
        print("\n✅ 操作完成")
        print_battery_status()  # 最终电池状态显示
      
        # 停止监控
        monitoring_active = False
        if monitor_thread.is_alive():
            monitor_thread.join(timeout=1.0)
        if battery_thread.is_alive():
            battery_thread.join(timeout=1.0)
            
        print(f"\n数据日志已保存到: {LOG_FILE}")
        print(f"电池状态标志日志已保存到: {BATTERY_FLAG_LOG_FILE}")
      
    except can.CanError as e:
        print(f"CAN错误: {e}")
    except Exception as e:
        print(f"错误: {e}")
    finally:
        if 'bus' in locals():
            bus.shutdown()

if __name__ == "__main__":
    main()

# 作为模块被导入时也自动启动CAN监控线程，保证battery_flag_data实时更新
if __name__ != "__main__":
    try:
        bus = init_can_bus()
        monitor_thread = threading.Thread(target=monitor_can_bus, args=(bus,), daemon=True)
        monitor_thread.start()
    except Exception as e:
        print(f"[vehicleCtl] 自动启动CAN监控线程失败: {e}")