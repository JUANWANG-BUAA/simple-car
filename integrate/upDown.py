import can
import struct
import time
import os
import threading
import queue
from queue import Empty
import socket
from typing import List, Optional, Set, Dict, Any
import subprocess

# 导入统一日志系统
from logging_system import (
    log_lift, log_lift_detail, log_can, log_debug, log_error, log_success, log_warning, log_info
)

"""

cansend can1 601#23806000d0070000

cansend can1 601#2F60600008000000

cansend can1 601#23806000e8030000

cansend can1 601#23806000b0040000

cansend can1 601#2b40600000200000
cansend can1 601#2b40600000000000

cansend can1 601#2B40600046000000
cansend can1 601#2B40600047000000
cansend can1 601#2B4060004F000000
cansend can1 601#237A600042400f00


cansend can1 601#237A600010270000   #10000
cansend can1 601#237A600090c30000   #50000
cansend can1 601#237A6000a0860100  #100000

cansend can1 601#2B40600006000000
cansend can1 601#2B40600007000000
cansend can1 601#2B4060000F000000

cansend can1 601#237A600042400f00

cansend can1 601#237A600010270000

cansend can1 601#2F60600008000000
cansend can1 601#23806000DO070000

cansend can1 601#237a6000f0d8ffff
cansend can1 601#2b40600007000000
cansend can1 601#2b4060000f000000
cansend can1 601#237a600010270000

cansend can1 601#2b40600000200000
cansend can1 601#237a6000f0d8ffff
cansend can1 601#2b40600000000000
cansend can1 601#237a6000f0d8ffff

cansend can1 601#4064600000000000
"""

class CANController:
    """CAN总线控制器类，支持相对位置和绝对位置控制"""
  
    # 类级配置常量
    CONTROL_INTERVAL = 0.2  # 控制帧发送间隔(200ms)
    INIT_FRAMES_RELATIVE = [  # 相对位置模式初始化帧
        [0x2F, 0x60, 0x60, 0x00, 0x08, 0x00, 0x00, 0x00],
        [0x23, 0x80, 0x60, 0x00, 0xe8, 0x03, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x20, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x46, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x47, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x4F, 0x00, 0x00, 0x00]
    ]
    INIT_FRAMES_ABSOLUTE = [  # 绝对位置模式初始化帧
        [0x2F, 0x60, 0x60, 0x00, 0x08, 0x00, 0x00, 0x00],
        [0x23, 0x80, 0x60, 0x00, 0xe8, 0x03, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x20, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x06, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x07, 0x00, 0x00, 0x00],
        [0x2B, 0x40, 0x60, 0x00, 0x0F, 0x00, 0x00, 0x00]
    ]
    # UP_FRAME = [0x23, 0x7A, 0x60, 0x00, 0x10, 0x27, 0x00, 0x00]     # 上升帧 (10000)
    # # DOWN_FRAME = [0x23, 0x7A, 0x60, 0x00, 0xF0, 0xD8, 0xFF, 0xFF]   # 下降帧 (-10000)
    UP_FRAME = [0x23, 0x7A, 0x60, 0x00, 0xA0, 0x86, 0x01, 0x00]     # 上升帧 (100000)
    # UP_FRAME = [0x23, 0x7A, 0x60, 0x00, 0xC0, 0x27, 0x09, 0x00]      # 上升帧 (600000)
    DOWN_FRAME = [0x23, 0x7A, 0x60, 0x00, 0x60, 0x79, 0xFE, 0xFF]   # 下降帧 (-100000)
    QUERY_FRAME = [0x40, 0x64, 0x60, 0x00, 0x00, 0x00, 0x00, 0x00]  # 查询/停止帧
    DEFAULT_ARBITRATION_ID = 0x601  # 默认CAN帧ID
    FEEDBACK_VALID_ID = 0x0581        # 有效反馈帧ID
    FEEDBACK_IGNORE_ID = 0x701        # 需忽略的反馈ID
    FEEDBACK_VALID_HEADER = b'\x43\x64\x60\x00'  # 有效反馈的前3字节标识
    QUERY_TIMEOUT = 3.0  # QUERY等待反馈超时时间（秒）
  
    def __init__(self, can_channel: str = 'can1', bitrate: int = 250000,
                 mode: int = 0,  # 0: 相对位置模式, 1: 绝对位置模式
                 speed: int = 1000,  # 默认速度参数
                 enable_tcp: bool = True, tcp_host: Optional[str] = None, tcp_port: Optional[int] = None):
        """
        初始化CAN控制器
        :param can_channel: CAN通道名称（如'can1'）
        :param bitrate: CAN总线波特率
        :param mode: 0-相对位置模式, 1-绝对位置模式
        :param speed: 运动速度参数（默认1000，对应0x03e8）
        :param enable_tcp: 是否启用TCP服务器
        :param tcp_host: TCP服务器监听地址（默认使用TCP_DEFAULT_HOST）
        :param tcp_port: TCP服务器监听端口（默认使用TCP_DEFAULT_PORT）
        """
        # 配置参数
        self.can_channel = can_channel
        self.bitrate = bitrate
        self.mode = mode  # 0: 相对模式, 1: 绝对模式
        # 限制速度不超过1200
        self.speed = min(max(speed, 1), 1200)  # 运动速度参数，限制在1-1200范围内
      
        # 线程与锁机制
        self.bus_lock = threading.Lock()
        self.connection_lock = threading.Lock()
        self.feedback_lock = threading.Lock()  # 保护反馈队列的锁
        self.stop_event = threading.Event()  # 用于停止所有线程的事件
        self.clean_cmd_event = threading.Event()  # 新增：清空命令事件
        self.current_position = 0  # 当前已知位置
        self.latest_position = None  # 直接存储最新位置，无队列
      
        # 核心组件
        self.bus_instance = None
        self.active_connections = set()  # 活跃TCP连接

        # 线程存储
        self.send_thread = None
        self.command_thread = None
        self.receive_thread = None   # CAN接收线程

        # 初始化状态
        self.initialized = False

    def setup_can_interface(self) -> bool:
        """配置CAN硬件接口"""
        try:
            os.system(f"sudo ifconfig {self.can_channel} down")
            time.sleep(0.5)
            os.system(f"sudo ip link set {self.can_channel} type can bitrate {self.bitrate}")
            time.sleep(0.5)
            os.system(f"sudo ifconfig {self.can_channel} up")
            time.sleep(0.5)
            log_success(f"CAN接口 [{self.can_channel}] 配置完成（波特率：{self.bitrate}）")
            return True
        except subprocess.CalledProcessError as e:
            log_error(f"CAN接口配置错误（子进程异常）: {str(e)}")
            return False
        except Exception as e:
            log_error(f"CAN接口配置错误: {str(e)}")
            return False

    def get_speed_frame(self, speed: int) -> List[int]:
        """生成速度设置帧
        :param speed: 速度值（例如1000对应0x03e8），最大限制为1200
        :return: 速度设置帧
        """
        # 限制速度不超过1200
        speed = min(max(speed, 1), 1200)
        speed_bytes = struct.pack('<H', speed)  # 小端格式打包16位无符号整数
        return [0x23, 0x80, 0x60, 0x00, speed_bytes[0], speed_bytes[1], 0x00, 0x00]

    def get_move_frame(self, distance: int) -> List[int]:
        """生成移动距离帧
        :param distance: 移动距离（正数上升，负数下降）
        :return: 移动帧
        """
        data = [0x23, 0x7A, 0x60, 0x00]
        distance_bytes = struct.pack('<i', distance)  # 小端格式打包32位有符号整数
        data.extend(distance_bytes)
        return data

    def send_can_frame(self, data: List[int], arbitration_id: int = DEFAULT_ARBITRATION_ID) -> bool:
        """发送单个CAN帧，并打印调试日志（过滤ID=0x701）"""
        if not self.bus_instance or self.stop_event.is_set():
            log_warning("CAN总线未初始化或已停止，无法发送帧")
            return False

        try:
            with self.bus_lock:
                msg = can.Message(
                    arbitration_id=arbitration_id,
                    data=data,
                    is_extended_id=False  # 标准ID模式
                )
                if arbitration_id != self.FEEDBACK_IGNORE_ID:
                    log_debug(f"[SEND] ID=0x{arbitration_id:03X} DATA={bytes(data).hex().upper()}")
                self.bus_instance.send(msg)
            return True
        except can.CanError as e:
            log_error(f"CAN帧发送失败: {str(e)}")
            return False
        except Exception as e:
            log_error(f"CAN帧发送异常: {str(e)}")
            return False


    # 命令处理器已移除，命令将串行直接调用

    def _execute_up(self, duration: float = 5.0, distance: int = 100000, speed: int = 1000) -> None:
        """执行上升动作（相对模式：闭环到位，绝对模式：到位）
        :param duration: 超时时间
        :param distance: 上升距离
        :param speed: 运动速度
        """
        try:
            if self.mode == 0:  # 相对模式
                print(f"⬆️ 相对模式：先查询当前位置...")
                start_pos = None
                for i in range(5):
                    start_pos = self._execute_query()
                    print(f"[DEBUG] 第{i+1}次查询结果: {start_pos}")
                    if start_pos is not None and -3000000 <= start_pos <= 3000000:
                        break
                    print(f"⚠️ 第{i+1}次查询当前位置失败或无效({start_pos})，重试...")
                    time.sleep(0.2)
                if start_pos is None or not (-3000000 <= start_pos <= 3000000):
                    log_error(f"查询当前位置失败或无效({start_pos})，无法执行上升。请检查设备是否初始化/通讯正常。")
                    return
                target_pos = start_pos + distance  # 使用参数化距离
                print(f"⬆️ 目标位置: {target_pos} (当前: {start_pos})")
                
                # 如果需要更新速度，先发送速度帧
                if speed != self.speed:
                    print(f"📈 更新运动速度: {speed}")
                    speed_frame = self.get_speed_frame(speed)
                    self.send_can_frame(speed_frame)
                    time.sleep(0.1)
                
                # 发送动态上升移动命令
                move_frame = self.get_move_frame(distance)
                self.send_can_frame(move_frame)
                start_time = time.time()
                tolerance = 20
                while not self.stop_event.is_set():
                    cur_pos = self._execute_query()
                    log_lift_detail(f"当前: {cur_pos}，目标: {target_pos}")
                    if cur_pos is not None and abs(cur_pos - target_pos) <= tolerance:
                        log_success(f"上升到位: {cur_pos} (容差±{tolerance})")
                        break
                    if time.time() - start_time > duration:
                        log_warning(f"上升超时，最后位置: {cur_pos}")
                        break
                    time.sleep(self.CONTROL_INTERVAL)
                log_lift("上升动作完成")
            else:  # 绝对模式
                print(f"⬆️ 绝对模式: 移动到正方向位置 {distance}")
                self._execute_abs_pos(distance)
                self._wait_until_position(distance)
        except Exception as e:
            import traceback
            print(f"[ERROR] _execute_up 异常: {e}\n{traceback.format_exc()}")

    def _execute_down(self, duration: float = 5.0, distance: int = 100000, speed: int = 1000) -> None:
        """执行下降动作（相对模式：闭环到位，绝对模式：到位）
        :param duration: 超时时间
        :param distance: 下降距离
        :param speed: 运动速度
        """
        try:
            if self.mode == 0:  # 相对模式
                print(f"⬇️ 相对模式：先查询当前位置...")
                start_pos = None
                for i in range(5):
                    start_pos = self._execute_query()
                    print(f"[DEBUG] 第{i+1}次查询结果: {start_pos}")
                    if start_pos is not None and -3000000 <= start_pos <= 3000000:
                        break
                    print(f"⚠️ 第{i+1}次查询当前位置失败或无效({start_pos})，重试...")
                    time.sleep(0.2)
                if start_pos is None or not (-3000000 <= start_pos <= 3000000):
                    print(f"❌ 查询当前位置失败或无效({start_pos})，无法执行下降。请检查设备是否初始化/通讯正常。")
                    return
                target_pos = start_pos - distance  # 使用参数化距离
                print(f"⬇️ 目标位置: {target_pos} (当前: {start_pos})")
                
                # 如果需要更新速度，先发送速度帧
                if speed != self.speed:
                    print(f"📉 更新运动速度: {speed}")
                    speed_frame = self.get_speed_frame(speed)
                    self.send_can_frame(speed_frame)
                    time.sleep(0.1)
                
                # 发送动态下降移动命令
                move_frame = self.get_move_frame(-distance)  # 负数表示下降
                self.send_can_frame(move_frame)
                start_time = time.time()
                tolerance = 20
                while not self.stop_event.is_set():
                    cur_pos = self._execute_query()
                    log_lift_detail(f"当前: {cur_pos}，目标: {target_pos}")
                    if cur_pos is not None and abs(cur_pos - target_pos) <= tolerance:
                        print(f"✅ 下降到位: {cur_pos} (容差±{tolerance})")
                        break
                    if time.time() - start_time > duration:
                        print(f"⚠️ 下降超时，最后位置: {cur_pos}")
                        break
                    time.sleep(self.CONTROL_INTERVAL)
                print("⬇️ 下降动作完成")
            else:  # 绝对模式
                print(f"⬇️ 绝对模式: 移动到负方向位置 {-distance}")
                self._execute_abs_pos(-distance)
                self._wait_until_position(-distance)
        except Exception as e:
            import traceback
            print(f"[ERROR] _execute_down 异常: {e}\n{traceback.format_exc()}")
    def _wait_until_position(self, target: int, timeout: float = 5.0, tolerance: int = 50):
        """等待当前位置到达目标位置，超时或到位返回"""
        print(f"⏳ 等待位置到达: {target} (容差±{tolerance})")
        start_time = time.time()
        while not self.stop_event.is_set():
            pos = self._execute_query()
            if pos is not None:
                print(f"  当前反馈位置: {pos}")
                if abs(pos - target) <= tolerance:
                    print(f"✅ 位置到达目标: {pos}")
                    return
            if time.time() - start_time > timeout:
                print(f"⚠️ 等待位置超时，最后位置: {pos}")
                return
            time.sleep(0.2)

    def _execute_abs_pos(self, position: int) -> None:
        """执行绝对位置运动（驱动器会处理位置移动）"""
        print(f"🎯 开始绝对位置控制: 目标位置 {position}")
        data = [0x23, 0x7A, 0x60, 0x00]
        pos_bytes = struct.pack('<i', position)  # 小端格式打包32位整数
        data.extend(pos_bytes)
        if not self.send_can_frame(data):
            print(f"❌ 发送绝对位置命令失败，目标位置: {position}")
            return
        self.current_position = position
        print(f"✅ 绝对位置命令已发送，目标位置: {position}")
        # 绝对模式下等待到位
        if self.mode == 1:
            self._wait_until_position(position)

    def _execute_query(self) -> Optional[int]:
        """执行QUERY并返回解析值"""
        log_lift_detail("执行QUERY")
        if not self.send_can_frame(self.QUERY_FRAME):
            return None
        start_time = time.time()
        last_pos = self.latest_position
        while not self.stop_event.is_set():
            if time.time() - start_time >= self.QUERY_TIMEOUT:
                print("⚠️ QUERY超时")
                return None
            if self.clean_cmd_event.is_set():
                print("🔍 查询动作被清空命令中断")
                return None
            if self.latest_position is not None :
                return self.latest_position
            time.sleep(0.05)
        return None

    def _can_receive_thread(self) -> None:
        """CAN接收线程：监听并解析反馈帧，打印调试日志（过滤ID=0x701）"""
        log_can("CAN接收线程启动")
        while not self.stop_event.is_set():
            try:
                if not self.bus_instance:
                    time.sleep(1)
                    continue

                msg = self.bus_instance.recv(timeout=1.0)
                if not msg:
                    continue

                if msg.arbitration_id != self.FEEDBACK_IGNORE_ID:
                    log_debug(f"[RECV] ID=0x{msg.arbitration_id:03X} DATA={msg.data.hex().upper()}")

                # 过滤无效反馈
                if msg.arbitration_id == self.FEEDBACK_IGNORE_ID:
                    continue
                if msg.arbitration_id != self.FEEDBACK_VALID_ID:
                    print(f"⚠️ 忽略非目标反馈: ID=0x{msg.arbitration_id:03X}")
                    continue
                if len(msg.data) < 8 or msg.data[:4] != self.FEEDBACK_VALID_HEADER:
                    # print(f"⚠️ 无效反馈格式: {msg.data.hex()}")
                    continue

                # 解析位置值（第4-7字节，小端格式，反馈帧格式0x43646000XXXXXXXX）
                try:
                    # 反馈帧格式 43646000XXXXXXXX，位置值为 data[4:8]，小端有符号32位
                    position_bytes = msg.data[4:8]
                    position_value = int.from_bytes(position_bytes, byteorder='little', signed=True)
                    log_lift_detail(f"位置反馈: {position_value} (原始: {position_bytes.hex().upper()})")
                    self.latest_position = position_value  # 直接存储最新值
                except Exception as e:
                    print(f"❌ 解析位置值失败: {str(e)}")

            except Exception as e:
                print(f"❌ 接收线程异常: {str(e)}")
                time.sleep(1)
        print("📥 CAN接收线程已停止")

    def start(self) -> bool:
        """启动CAN控制器（初始化硬件+启动所有线程）"""
        if self.initialized or self.stop_event.is_set():
            print("⚠️ CAN控制器已初始化或已停止，无需重复启动")
            return False

        try:
            # 1. 配置CAN接口
            if not self.setup_can_interface():
                raise Exception("CAN接口配置失败")

            # 2. 初始化CAN总线
            self.bus_instance = can.interface.Bus(
                channel=self.can_channel,
                bustype='socketcan',
                bitrate=self.bitrate
            )
            print(f"✅ CAN总线 [{self.can_channel}] 初始化成功")

            # 3. 发送初始化帧（根据模式选择）
            print("📤 开始发送初始化帧...")
            init_frames = self.INIT_FRAMES_ABSOLUTE if self.mode == 1 else self.INIT_FRAMES_RELATIVE
            
            # 发送基础初始化帧（除了速度帧）
            for idx, frame in enumerate(init_frames):
                if self.stop_event.is_set():
                    raise Exception("初始化过程被中断")
                
                # 检查是否为速度帧（0x23, 0x80, 0x60, 0x00）
                if frame[0] == 0x23 and frame[1] == 0x80 and frame[2] == 0x60 and frame[3] == 0x00:
                    # 使用动态速度帧替代
                    speed_frame = self.get_speed_frame(self.speed)
                    if self.send_can_frame(speed_frame):
                        print(f"  ✅ 动态速度帧 {idx+1}/{len(init_frames)} 发送成功 (速度: {self.speed})")
                else:
                    # 发送原始帧
                    if self.send_can_frame(frame):
                        print(f"  ✅ 初始化帧 {idx+1}/{len(init_frames)} 发送成功")
                time.sleep(0.1)
            print("✅ 初始化帧发送完成")


            # 已无命令处理器线程，直接串行执行

            # 5. 启动CAN接收线程
            self.receive_thread = threading.Thread(
                target=self._can_receive_thread,
                daemon=True
            )
            self.receive_thread.start()

            # 标记初始化完成
            self.initialized = True
            print("🎉 CAN控制器启动完成，等待命令...")
            return True

        except Exception as e:
            print(f"❌ CAN控制器启动失败: {str(e)}")
            self.stop()  # 启动失败时清理资源
            return False

    def up(self, duration: float = 5.0, distance: int = 100000, speed: Optional[int] = None) -> None:
        """对外接口：执行上升动作（串行）
        :param duration: 超时时间
        :param distance: 上升距离（默认100000）
        :param speed: 运动速度（可选，不设置则使用初始化速度）
        """
        if not self.initialized or self.stop_event.is_set():
            print("⚠️ CAN控制器未初始化或已停止，无法执行UP命令")
            return
        duration = max(duration, 0.1)
        distance = max(distance, 1000)  # 最小距离限制
        actual_speed = speed if speed is not None else self.speed
        # 限制速度不超过1200
        actual_speed = min(max(actual_speed, 1), 1200)
        log_lift(f"开始上升（持续{duration}秒，距离{distance}，速度{actual_speed}）")
        self._execute_up(duration=duration, distance=distance, speed=actual_speed)

    def down(self, duration: float = 5.0, distance: int = 100000, speed: Optional[int] = None) -> None:
        """对外接口：执行下降动作（串行）
        :param duration: 超时时间
        :param distance: 下降距离（默认100000）
        :param speed: 运动速度（可选，不设置则使用初始化速度）
        """
        if not self.initialized or self.stop_event.is_set():
            print("⚠️ CAN控制器未初始化或已停止，无法执行DOWN命令")
            return
        duration = max(duration, 0.1)
        distance = max(distance, 1000)  # 最小距离限制
        actual_speed = speed if speed is not None else self.speed
        # 限制速度不超过1200
        actual_speed = min(max(actual_speed, 1), 1200)
        log_lift(f"开始下降（持续{duration}秒，距离{distance}，速度{actual_speed}）")
        self._execute_down(duration=duration, distance=distance, speed=actual_speed)

    def move_to(self, position: int) -> None:
        """对外接口：绝对模式下的位置移动（串行）"""
        if not self.initialized or self.stop_event.is_set():
            print("⚠️ CAN控制器未初始化或已停止，无法执行MOVE_TO")
            return
        if self.mode != 1:
            print("⚠️ 当前为相对模式，无法使用绝对位置移动")
            return
        print(f"🎯 开始绝对位置控制: 目标位置 {position}")
        self._execute_abs_pos(position)

    def query(self) -> Optional[int]:
        """对外接口：查询当前位置（串行）"""
        if not self.initialized or self.stop_event.is_set():
            print("⚠️ CAN控制器未初始化或已停止，无法执行QUERY")
            return None
        return self._execute_query()

    def cleanCmd(self) -> None:
        """对外接口：无命令队列可清空，保留接口"""
        print("🧹 当前无命令队列可清空（已串行执行）")

    def stop(self) -> None:
        """停止CAN控制器（修复状态变量错误）"""
        if self.stop_event.is_set():
            return

        print("\n🛑 开始停止控制器")
        self.stop_event.set()

        # 已无命令队列，无需 join

        if self.bus_instance:
            try:
                self.bus_instance.shutdown()
                print("✅ CAN总线已关闭")
            except Exception as e:
                print(f"⚠️ 总线关闭异常: {str(e)}")

        try:
            os.system(f"sudo ifconfig {self.can_channel} down")
            print("✅ CAN通道已禁用")
        except Exception as e:
            print(f"⚠️ 通道禁用异常: {str(e)}")

        if self.command_thread and self.command_thread.is_alive():
            self.command_thread.join(timeout=3)
            print("✅ 命令线程已退出")

        # 修复：将self.is_initialized改为self.initialized
        self.initialized = False
        print("🎉 控制器已完全停止")

    # 上下文管理器
    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
        if exc_type:
            print(f"❌ 发生异常: {exc_type.__name__} - {exc_val}")
        return False  # 不抑制异常，让调用者处理