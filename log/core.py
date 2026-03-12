"""
日志核心实现 - 确保正确的目录结构
"""
import logging
import gzip
import shutil
import json
from datetime import datetime
from pathlib import Path
from collections import deque
import threading
import time
import os
import sys
from typing import Optional


class Logger:
    """独立日志会话
    
    目录结构:
        log_file/
        └── 20250113_143205/          # 时间戳目录
            ├── damiao/               # 模块目录
            │   ├── app.log
            │   ├── state.log
            │   └── can/
            ├── lift/
            └── meta.json
    """
    
    _lock = threading.Lock()
    
    def __init__(self, name: Optional[str] = None, log_dir: str = "log_file",
                 enable_can: bool = False, enable_sensor: bool = True):
        """
        Args:
            name: 会话名称，None则使用当前时间戳（格式：20250113_143205）
            log_dir: 根日志目录
            enable_can: 是否启用CAN日志
            enable_sensor: 是否启用传感器日志
        """
        # 先设置运行标志
        self._running = True
        
        # 生成会话名称（时间戳格式）
        if name is None:
            self.session_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        else:
            self.session_name = name
        
        # 创建会话目录：log_file/20250113_143205/
        with Logger._lock:
            root = Path(log_dir)
            root.mkdir(exist_ok=True)
            
            self.session_dir = root / self.session_name
            
            # 防止重名，添加序号
            counter = 1
            original = self.session_dir
            while self.session_dir.exists():
                self.session_dir = root / f"{self.session_name}_{counter}"
                counter += 1
            
            self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存配置
        self.enable_can = enable_can
        self.enable_sensor = enable_sensor
        
        # 写入元数据
        self.meta = {
            "session_name": self.session_name,
            "created": datetime.now().isoformat(),
            "pid": os.getpid(),
            "enable_can": enable_can,
            "enable_sensor": enable_sensor
        }
        with open(self.session_dir / "meta.json", 'w') as f:
            json.dump(self.meta, f, indent=2)
        
        # 模块缓存
        self._modules = {}
        
        print(f"[Logger] Created session: {self.session_dir}")
    
    def module(self, name: str) -> 'ModuleInterface':
        """获取模块日志接口
        
        Args:
            name: 模块名，如 'damiao', 'lift', 'chassis'
        
        Returns:
            ModuleInterface: 模块日志接口
        """
        if name not in self._modules:
            # 创建模块目录：log_file/20250113_143205/damiao/
            module_dir = self.session_dir / name
            module_dir.mkdir(exist_ok=True)
            
            self._modules[name] = ModuleInterface(
                self, name, module_dir, 
                self.enable_can, self.enable_sensor
            )
        
        return self._modules[name]
    
    def close(self):
        """关闭日志会话"""
        self._running = False
        
        # 关闭所有模块
        for module in self._modules.values():
            module.close()
        
        # 更新元数据
        self.meta["closed"] = datetime.now().isoformat()
        with open(self.session_dir / "meta.json", 'w') as f:
            json.dump(self.meta, f, indent=2)
        
        print(f"[Logger] Closed session: {self.session_dir}")
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()


class ModuleInterface:
    """模块日志接口"""
    
    def __init__(self, logger: Logger, name: str, module_dir: Path,
                 enable_can: bool, enable_sensor: bool):
        self.logger = logger
        self.name = name
        self.module_dir = module_dir
        
        # 初始化各类日志
        self._init_app_log()
        self._init_state_log()
        
        self.sensor_enabled = enable_sensor
        if enable_sensor:
            self._init_sensor_log()
        
        self.can_enabled = enable_can
        if enable_can:
            self._init_can_log()
    
    def _init_app_log(self):
        """软件日志（控制台+文件）"""
        self.app_log = logging.getLogger(f"{id(self.logger)}.{self.name}")
        self.app_log.setLevel(logging.INFO)
        self.app_log.handlers = []
        
        # 文件输出
        fh = logging.FileHandler(self.module_dir / "app.log")
        fh.setFormatter(logging.Formatter(
            '%(asctime)s %(message)s',
            datefmt='%H:%M:%S'
        ))
        self.app_log.addHandler(fh)
        
        # 控制台输出
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(logging.Formatter(f'[{self.name}] %(message)s'))
        self.app_log.addHandler(ch)
    
    def _init_state_log(self):
        """状态日志（文件）"""
        self.state_file = open(self.module_dir / "state.log", 'w')
        self.state_lock = threading.Lock()
    
    def _init_sensor_log(self):
        """传感器日志（文件）"""
        self.sensor_file = open(self.module_dir / "sensor.log", 'w')
        self.sensor_lock = threading.Lock()
    
    def _init_can_log(self):
        """CAN日志（缓冲+文件）"""
        (self.module_dir / "can").mkdir(exist_ok=True)
        
        self.can_buffer = deque(maxlen=10000)
        self.can_lock = threading.Lock()
        self.can_file_idx = 1
        self.can_count = 0
        self.can_file = open(
            self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log", 'w'
        )
        
        # 启动刷盘线程
        self._can_thread = threading.Thread(target=self._can_flush_loop, daemon=True)
        self._can_thread.start()
    
    def _can_flush_loop(self):
        """CAN日志刷盘"""
        while self.logger._running:
            time.sleep(0.5)
            self._flush_can()
    
    def _flush_can(self):
        """刷入CAN日志"""
        with self.can_lock:
            while self.can_buffer:
                line = self.can_buffer.popleft()
                self.can_file.write(line + '\n')
                self.can_file.flush()
                
                self.can_count += 1
                if self.can_count >= 100000:
                    self._rotate_can()
    
    def _rotate_can(self):
        """轮转CAN日志"""
        self.can_file.close()
        
        # 压缩旧文件
        old_path = self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log"
        with open(old_path, 'rb') as f_in:
            with gzip.open(f"{old_path}.gz", 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        old_path.unlink()
        
        # 新文件
        self.can_file_idx += 1
        self.can_count = 0
        self.can_file = open(
            self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log", 'w'
        )
    
    def close(self):
        """关闭模块日志"""
        if self.can_enabled:
            self._flush_can()
            self.can_file.close()
        
        self.state_file.close()
        if self.sensor_enabled:
            self.sensor_file.close()
    
    # ========== 日志接口 ==========
    
    def info(self, msg: str):
        """信息日志"""
        self.app_log.info(msg)
    
    def warning(self, msg: str):
        """警告日志"""
        self.app_log.warning(msg)
    
    def error(self, msg: str):
        """错误日志"""
        self.app_log.error(msg)
    
    def debug(self, msg: str):
        """调试日志"""
        self.app_log.debug(msg)
    
    def state(self, **kwargs):
        """状态日志（10Hz）"""
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        msg = ' '.join(f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}"
                      for k, v in kwargs.items())
        
        with self.state_lock:
            self.state_file.write(f"{ts} {msg}\n")
    
    def sensor(self, **kwargs):
        """传感器日志（50Hz）"""
        if not self.sensor_enabled:
            return
        
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        parts = []
        for k, v in kwargs.items():
            if isinstance(v, float):
                parts.append(f"{k}={v:.6f}")
            else:
                parts.append(f"{k}={v}")
        
        with self.sensor_lock:
            self.sensor_file.write(f"{ts} {' '.join(parts)}\n")
    
    def can_tx(self, can_id: int, data: bytes):
        """CAN发送日志"""
        if not self.can_enabled:
            return
        
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        hex_data = data.hex().upper()
        
        with self.can_lock:
            self.can_buffer.append(f"{ts} TX 0x{can_id:03X} {hex_data}")
    
    def can_rx(self, can_id: int, data: bytes):
        """CAN接收日志"""
        if not self.can_enabled:
            return
        
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        hex_data = data.hex().upper()
        
        with self.can_lock:
            self.can_buffer.append(f"{ts} RX 0x{can_id:03X} {hex_data}")
