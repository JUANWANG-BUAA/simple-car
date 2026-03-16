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


# 刷新间隔：每多少条记录flush一次
FLUSH_INTERVAL = 20


class Logger:
    """独立日志会话
    
    目录结构:
        log_file/
        └── 20250113_143205/          # 时间戳目录
            ├── damiao/               # 模块目录
            │   ├── app.log
            │   ├── state.log
            │   └── can/
            └── meta.json
    """
    
    _lock = threading.Lock()
    
    def __init__(self, name: Optional[str] = None, log_dir: str = "log_file",
                 enable_can: bool = False, enable_sensor: bool = True):
        """
        Args:
            name: 会话名称，None则使用当前时间戳
            log_dir: 根日志目录
            enable_can: 是否启用CAN日志
            enable_sensor: 是否启用传感器日志
        """
        self._running = True
        
        if name is None:
            self.session_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        else:
            self.session_name = name
        
        with Logger._lock:
            root = Path(log_dir)
            root.mkdir(parents=True, exist_ok=True)
            
            self.session_dir = root / self.session_name
            counter = 1
            original = self.session_dir
            while self.session_dir.exists():
                self.session_dir = root / f"{self.session_name}_{counter}"
                counter += 1
            self.session_dir.mkdir(parents=True, exist_ok=True)
        
        self.enable_can = enable_can
        self.enable_sensor = enable_sensor
        
        self.meta = {
            "session_name": self.session_name,
            "created": datetime.now().isoformat(),
            "pid": os.getpid(),
            "enable_can": enable_can,
            "enable_sensor": enable_sensor
        }
        with open(self.session_dir / "meta.json", 'w') as f:
            json.dump(self.meta, f, indent=2)
        
        self._modules = {}
        
        print(f"[Logger] Created session: {self.session_dir}")
    
    def module(self, name: str) -> 'ModuleInterface':
        """获取模块日志接口"""
        if name not in self._modules:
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
        for module in self._modules.values():
            module.close()
        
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
        
        self._init_app_log()
        self._init_state_log()
        
        self.sensor_enabled = enable_sensor
        if enable_sensor:
            self._init_sensor_log()
        
        self.can_enabled = enable_can
        if enable_can:
            self._init_can_log()
    
    def _init_app_log(self):
        """软件日志 - 使用logging模块自动处理"""
        self.app_log = logging.getLogger(f"{id(self.logger)}.{self.name}")
        self.app_log.setLevel(logging.INFO)
        self.app_log.handlers = []
        
        # FileHandler: 每20条记录flush一次
        fh = logging.FileHandler(self.module_dir / "app.log")
        fh.setFormatter(logging.Formatter(
            '%(asctime)s %(message)s',
            datefmt='%H:%M:%S'
        ))
        self.app_log.addHandler(fh)
        
        # StreamHandler: 实时输出到控制台
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(logging.Formatter(f'[{self.name}] %(message)s'))
        self.app_log.addHandler(ch)
        
        # 记录计数器
        self._app_count = 0
        self._app_lock = threading.Lock()
    
    def _init_state_log(self):
        """状态日志"""
        self.state_file = open(self.module_dir / "state.log", 'w')
        self.state_lock = threading.Lock()
        self._state_count = 0  # 记录计数
    
    def _init_sensor_log(self):
        """传感器日志"""
        self.sensor_file = open(self.module_dir / "sensor.log", 'w')
        self.sensor_lock = threading.Lock()
        self._sensor_count = 0  # 记录计数
    
    def _init_can_log(self):
        """CAN日志（缓冲+刷盘）"""
        (self.module_dir / "can").mkdir(exist_ok=True)
        
        self.can_buffer = deque(maxlen=10000)
        self.can_lock = threading.Lock()
        self.can_file_idx = 1
        self.can_count = 0
        self.can_file = open(
            self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log", 'w'
        )
        
        self._can_thread = threading.Thread(target=self._can_flush_loop, daemon=True)
        self._can_thread.start()
    
    def _can_flush_loop(self):
        """CAN日志刷盘"""
        while self.logger._running:
            time.sleep(0.5)
            self._flush_can()
    
    def _flush_can(self):
        """刷入CAN日志 - 批量写入，每20条flush一次"""
        with self.can_lock:
            batch_count = 0
            while self.can_buffer:
                line = self.can_buffer.popleft()
                self.can_file.write(line + '\n')
                batch_count += 1
                self.can_count += 1
                
                # 每20条flush一次
                if batch_count >= FLUSH_INTERVAL:
                    self.can_file.flush()
                    batch_count = 0
                
                # 文件轮转检查
                if self.can_count >= 100000:
                    self.can_file.flush()
                    self._rotate_can()
                    batch_count = 0
            
            # 剩余不足20条的也flush
            if batch_count > 0:
                self.can_file.flush()
    
    def _rotate_can(self):
        """轮转CAN日志"""
        self.can_file.close()
        
        old_path = self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log"
        with open(old_path, 'rb') as f_in:
            with gzip.open(f"{old_path}.gz", 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        old_path.unlink()
        
        self.can_file_idx += 1
        self.can_count = 0
        self.can_file = open(
            self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log", 'w'
        )
    
    def flush(self):
        """强制刷新所有日志到磁盘"""
        # flush app log
        for handler in self.app_log.handlers:
            if isinstance(handler, logging.FileHandler):
                handler.flush()
        
        # flush state log
        with self.state_lock:
            self.state_file.flush()
        
        # flush sensor log
        if self.sensor_enabled:
            with self.sensor_lock:
                self.sensor_file.flush()
        
        # flush can log
        if self.can_enabled:
            self._flush_can()
    
    def close(self):
        """关闭模块日志 - 强制flush所有剩余数据"""
        self.flush()
        
        if self.can_enabled:
            self.can_file.close()
        
        self.state_file.close()
        
        if self.sensor_enabled:
            self.sensor_file.close()
    
    def info(self, msg: str):
        """信息日志 - 每20条flush一次"""
        self.app_log.info(msg)
        with self._app_lock:
            self._app_count += 1
            if self._app_count >= FLUSH_INTERVAL:
                for handler in self.app_log.handlers:
                    if isinstance(handler, logging.FileHandler):
                        handler.flush()
                self._app_count = 0
    
    def warning(self, msg: str):
        """警告日志 - 每20条flush一次"""
        self.app_log.warning(msg)
        with self._app_lock:
            self._app_count += 1
            if self._app_count >= FLUSH_INTERVAL:
                for handler in self.app_log.handlers:
                    if isinstance(handler, logging.FileHandler):
                        handler.flush()
                self._app_count = 0
    
    def error(self, msg: str):
        """错误日志 - 立即flush"""
        self.app_log.error(msg)
        # 错误立即flush
        for handler in self.app_log.handlers:
            if isinstance(handler, logging.FileHandler):
                handler.flush()
    
    def debug(self, msg: str):
        """调试日志 - 每20条flush一次"""
        self.app_log.debug(msg)
        with self._app_lock:
            self._app_count += 1
            if self._app_count >= FLUSH_INTERVAL:
                for handler in self.app_log.handlers:
                    if isinstance(handler, logging.FileHandler):
                        handler.flush()
                self._app_count = 0
    
    def state(self, **kwargs):
        """状态日志 - 每20条flush一次"""
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        
        def format_value(v):
            if isinstance(v, float):
                return f"{v:.3f}"
            elif isinstance(v, int):
                return f"{v}"
            else:
                return str(v)
        
        msg = ' '.join(f"{k}={format_value(v)}" for k, v in kwargs.items())
        
        with self.state_lock:
            self.state_file.write(f"{ts} {msg}\n")
            self._state_count += 1
            if self._state_count >= FLUSH_INTERVAL:
                self.state_file.flush()
                self._state_count = 0
    
    def sensor(self, **kwargs):
        """传感器日志 - 每20条flush一次"""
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
            self._sensor_count += 1
            if self._sensor_count >= FLUSH_INTERVAL:
                self.sensor_file.flush()
                self._sensor_count = 0
    
    def can_tx(self, can_id: int, data: bytes):
        """CAN发送 - 缓冲写入，后台线程每0.5秒或20条flush"""
        if not self.can_enabled:
            return
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        hex_data = data.hex().upper()
        
        with self.can_lock:
            self.can_buffer.append(f"{ts} TX 0x{can_id:03X} {hex_data}")
    
    def can_rx(self, can_id: int, data: bytes):
        """CAN接收 - 缓冲写入，后台线程每0.5秒或20条flush"""
        if not self.can_enabled:
            return
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        hex_data = data.hex().upper()
        
        with self.can_lock:
            self.can_buffer.append(f"{ts} RX 0x{can_id:03X} {hex_data}")
