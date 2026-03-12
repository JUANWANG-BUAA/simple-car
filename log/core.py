"""
日志核心实现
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
from typing import Optional, Any


class Logger:
    """独立日志会话 - 每个实例完全隔离
    
    目录结构:
        log_file/
        ├── 20250113_143205/          # 时间戳目录（会话）
        │   ├── damiao/               # 模块目录
        │   │   ├── app.log
        │   │   ├── state.log
        │   │   ├── sensor.log
        │   │   └── can/
        │   ├── lift/
        │   ├── chassis/
        │   └── meta.json
        └── latest -> 20250113_143205
    """
    
    _lock = threading.Lock()  # 类级锁，保护目录创建
    
    def __init__(self, name: str = None, log_dir: str = "log_file", 
                 enable_can: bool = False, enable_sensor: bool = True):
        """
        Args:
            name: 会话名称，None则自动生成时间戳
            log_dir: 根日志目录，默认 "log_file"
            enable_can: 是否记录CAN日志（高频，默认关闭）
            enable_sensor: 是否记录传感器日志（中频）
        """
        # 先设置运行标志，防止线程访问时出错
        self._running = True
        
        # 生成唯一会话目录（时间戳命名）
        self.session_name = name or datetime.now().strftime("%Y%m%d_%H%M%S")
        
        with Logger._lock:
            self.session_dir = Path(log_dir) / self.session_name
            # 防止重名
            counter = 1
            original = self.session_dir
            while self.session_dir.exists():
                self.session_dir = Path(f"{original}_{counter}")
                counter += 1
            self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # 更新 latest 软链接
        self._update_latest_link(Path(log_dir))
        
        # 元数据（会话级别）
        self.meta = {
            "created": datetime.now().isoformat(),
            "pid": os.getpid(),
            "enable_can": enable_can,
            "enable_sensor": enable_sensor
        }
        with open(self.session_dir / "meta.json", 'w') as f:
            json.dump(self.meta, f, indent=2)
        
        # 配置
        self.enable_can = enable_can
        self.enable_sensor = enable_sensor
        
        # 模块缓存
        self._modules = {}
    
    def _update_latest_link(self, log_dir: Path):
        """更新 latest 软链接"""
        latest = log_dir / "latest"
        try:
            if latest.exists() or latest.is_symlink():
                latest.unlink()
            # Windows需要管理员权限创建软链接，使用junction或目录符号链接
            import sys
            if sys.platform == 'win32':
                # Windows: 使用目录junction（不需要管理员）
                import subprocess
                subprocess.run(['mklink', '/J', str(latest), str(self.session_dir)], 
                             shell=True, capture_output=True)
            else:
                # Linux/Mac: 使用符号链接
                latest.symlink_to(self.session_dir, target_is_directory=True)
        except Exception:
            pass  # 软链接失败不影响功能
    
    def module(self, name: str):
        """获取模块接口
        
        Args:
            name: 模块名，如 'damiao', 'lift', 'chassis'
        
        Returns:
            ModuleInterface: 模块日志接口
        """
        if name not in self._modules:
            # 创建模块目录
            module_dir = self.session_dir / name
            module_dir.mkdir(exist_ok=True)
            self._modules[name] = ModuleInterface(self, name, module_dir)
        return self._modules[name]
    
    def close(self):
        """关闭日志会话"""
        self._running = False
        
        # 关闭所有模块的日志文件
        for module in self._modules.values():
            module.close()
        
        # 更新元数据
        self.meta["closed"] = datetime.now().isoformat()
        with open(self.session_dir / "meta.json", 'w') as f:
            json.dump(self.meta, f, indent=2)
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.close()


class ModuleInterface:
    """模块日志接口 - 每个模块独立目录"""
    
    def __init__(self, logger: Logger, module: str, module_dir: Path):
        self.logger = logger
        self.module = module
        self.module_dir = module_dir
        
        # 初始化日志文件
        self._init_logs()
    
    def _init_logs(self):
        """初始化模块的日志文件"""
        # 软件日志 - 控制台+文件
        self.app_log = logging.getLogger(f"Logger.{id(self.logger)}.{self.module}")
        self.app_log.setLevel(logging.INFO)
        self.app_log.handlers = []
        
        # 文件处理器
        fh = logging.FileHandler(self.module_dir / "app.log")
        fh.setFormatter(logging.Formatter(
            '%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%H:%M:%S'
        ))
        self.app_log.addHandler(fh)
        
        # 控制台处理器（只显示INFO+）
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(logging.Formatter(f'[{self.module}] %(message)s'))
        self.app_log.addHandler(ch)
        
        # 状态日志 - 仅文件
        self.state_file = open(self.module_dir / "state.log", 'w')
        self.state_lock = threading.Lock()
        
        # 传感器日志 - 仅文件
        self.sensor_enabled = self.logger.enable_sensor
        if self.sensor_enabled:
            self.sensor_file = open(self.module_dir / "sensor.log", 'w')
            self.sensor_lock = threading.Lock()
        
        # CAN日志 - 高频，缓冲+轮转
        self.can_enabled = self.logger.enable_can
        if self.can_enabled:
            (self.module_dir / "can").mkdir(exist_ok=True)
            self.can_buffer = deque(maxlen=50000)
            self.can_lock = threading.Lock()
            self.can_file_idx = 1
            self.can_count = 0
            self.can_file = open(self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log", 'w')
            
            # 启动刷盘线程
            self._can_thread = threading.Thread(target=self._can_flush_loop, daemon=True)
            self._can_thread.start()
    
    def _can_flush_loop(self):
        """CAN日志刷盘线程"""
        while self.logger._running:
            time.sleep(0.5)
            self._flush_can()
    
    def _flush_can(self):
        """刷入CAN日志"""
        with self.can_lock:
            while self.can_buffer:
                line = self.can_buffer.popleft()
                self.can_file.write(line + '\n')
                self.can_count += 1
                
                if self.can_count >= 100000:
                    self._rotate_can()
            self.can_file.flush()
    
    def _rotate_can(self):
        """CAN日志轮转"""
        self.can_file.close()
        
        # 压缩旧文件
        old_path = self.can_file.name
        with open(old_path, 'rb') as f_in:
            with gzip.open(old_path + '.gz', 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        Path(old_path).unlink()
        
        # 新文件
        self.can_file_idx += 1
        self.can_file = open(self.module_dir / "can" / f"can_{self.can_file_idx:04d}.log", 'w')
        self.can_count = 0
    
    def close(self):
        """关闭模块日志"""
        # 刷入CAN日志
        if self.can_enabled:
            self._flush_can()
            self.can_file.close()
        
        # 关闭其他文件
        self.state_file.close()
        if self.sensor_enabled:
            self.sensor_file.close()
    
    # ========== 软件日志 ==========
    def info(self, msg: str):
        self.app_log.info(msg)
    
    def warning(self, msg: str):
        self.app_log.warning(msg)
    
    def error(self, msg: str):
        self.app_log.error(msg)
    
    def debug(self, msg: str):
        self.app_log.debug(msg)
    
    # ========== 状态日志（10Hz） ==========
    def state(self, **kwargs):
        """记录状态"""
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        msg = ' '.join(f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}"
                      for k, v in kwargs.items())
        line = f"{ts} {msg}"
        
        with self.state_lock:
            self.state_file.write(line + '\n')
    
    # ========== 传感器日志（50Hz） ==========
    def sensor(self, **kwargs):
        """记录传感器数据"""
        if not self.sensor_enabled:
            return
        
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        parts = []
        for k, v in kwargs.items():
            if isinstance(v, float):
                parts.append(f"{k}={v:.6f}")
            else:
                parts.append(f"{k}={v}")
        msg = ' '.join(parts)
        line = f"{ts} {msg}"
        
        with self.sensor_lock:
            self.sensor_file.write(line + '\n')
    
    # ========== CAN日志（100Hz+） ==========
    def can_tx(self, can_id: int, data: bytes):
        """发送CAN帧"""
        if not self.can_enabled:
            return
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        hex_data = data.hex().upper()
        line = f"{ts} TX 0x{can_id:03X} {hex_data}"
        
        with self.can_lock:
            self.can_buffer.append(line)
    
    def can_rx(self, can_id: int, data: bytes):
        """接收CAN帧"""
        if not self.can_enabled:
            return
        ts = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        hex_data = data.hex().upper()
        line = f"{ts} RX 0x{can_id:03X} {hex_data}"
        
        with self.can_lock:
            self.can_buffer.append(line)
