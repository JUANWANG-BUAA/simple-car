"""
日志流广播器 - 实时推送后端日志到前端

特性:
- 捕获所有模块的日志输出
- 保留 ANSI 颜色代码
- WebSocket 广播给所有订阅者
- 支持多个客户端同时接收
"""

import threading
import queue
import asyncio
from typing import Set, Callable, Optional
from datetime import datetime


class LogStreamBroadcaster:
    """
    日志流广播器 (单例)
    
    将后端日志实时推送到前端，保留颜色
    """
    
    _instance: Optional['LogStreamBroadcaster'] = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, max_buffer_size: int = 10000):
        if self._initialized:
            return
        
        self._subscribers: Set[Callable[[str], None]] = set()
        self._subscribers_lock = threading.Lock()
        
        # 日志缓冲区 (用于新连接的客户端获取历史)
        self._buffer: queue.Queue[str] = queue.Queue(maxsize=max_buffer_size)
        self._buffer_lock = threading.Lock()
        
        # 原始日志处理器引用
        self._original_handlers = {}
        
        self._initialized = True
        self._enabled = False
    
    def enable(self):
        """启用日志流广播"""
        self._enabled = True
        # 注册到日志模块
        self._register_to_logger()
    
    def _register_to_logger(self):
        """注册到日志模块，使日志可以广播到 WebSocket"""
        try:
            # 延迟导入避免循环导入
            from log.core import Logger
            # 设置类级别的广播器引用
            Logger._websocket_broadcaster = self
        except Exception:
            pass
    
    def disable(self):
        """禁用日志流广播"""
        self._enabled = False
    
    def subscribe(self, callback: Callable[[str], None]):
        """订阅日志流"""
        with self._subscribers_lock:
            self._subscribers.add(callback)
        
        # 发送历史日志给新订阅者
        with self._buffer_lock:
            # 复制缓冲区内容
            history = list(self._buffer.queue)
        
        for line in history:
            try:
                callback(line)
            except Exception:
                pass
    
    def unsubscribe(self, callback: Callable[[str], None]):
        """取消订阅"""
        with self._subscribers_lock:
            self._subscribers.discard(callback)
    
    def broadcast(self, message: str):
        """广播日志消息"""
        if not self._enabled:
            return
        
        # 添加到缓冲区
        with self._buffer_lock:
            if self._buffer.full():
                try:
                    self._buffer.get_nowait()  # 丢弃最旧的
                except queue.Empty:
                    pass
            try:
                self._buffer.put_nowait(message)
            except queue.Full:
                pass
        
        # 广播给所有订阅者
        with self._subscribers_lock:
            dead_subscribers = set()
            for callback in self._subscribers:
                try:
                    callback(message)
                except Exception:
                    dead_subscribers.add(callback)
            
            # 清理失效的订阅者
            self._subscribers -= dead_subscribers


# 全局单例
_broadcaster: Optional[LogStreamBroadcaster] = None


def get_log_broadcaster() -> LogStreamBroadcaster:
    """获取日志广播器单例"""
    global _broadcaster
    if _broadcaster is None:
        _broadcaster = LogStreamBroadcaster()
    return _broadcaster


class WebSocketLogHandler:
    """
    WebSocket 日志处理器
    
    将日志通过 WebSocket 发送给前端
    """
    
    def __init__(self, websocket, broadcaster: LogStreamBroadcaster = None):
        self.websocket = websocket
        self.broadcaster = broadcaster or get_log_broadcaster()
        self._callback = None
        self._message_queue = asyncio.Queue()
        self._running = False
        self._sender_task = None
    
    async def start(self):
        """开始接收日志"""
        self._running = True
        
        # 启动发送任务
        self._sender_task = asyncio.create_task(self._sender_loop())
        
        # 获取当前事件循环
        self._loop = asyncio.get_running_loop()
        
        # 定义回调函数，将消息放入队列
        def callback(message: str):
            try:
                # 使用 run_coroutine_threadsafe 将消息放入异步队列
                asyncio.run_coroutine_threadsafe(
                    self._message_queue.put(message),
                    self._loop
                )
            except Exception:
                pass
        
        self._callback = callback
        self.broadcaster.subscribe(callback)
    
    async def _sender_loop(self):
        """发送循环"""
        while self._running:
            try:
                # 等待消息，带超时以便检查 _running
                message = await asyncio.wait_for(
                    self._message_queue.get(), 
                    timeout=0.5
                )
                await self._send_safe(message)
            except asyncio.TimeoutError:
                continue
            except Exception:
                break
    
    async def _send_safe(self, message: str):
        """安全发送消息"""
        try:
            await self.websocket.send_text(message)
        except Exception:
            # 发送失败，停止处理
            self._running = False
    
    def stop(self):
        """停止接收日志"""
        self._running = False
        if self._sender_task:
            self._sender_task.cancel()
        if self._callback:
            self.broadcaster.unsubscribe(self._callback)
            self._callback = None


# 用于捕获标准输出的处理器
class StreamCapture:
    """
    流捕获器 - 捕获 stdout/stderr 并广播
    """
    
    def __init__(self, stream, broadcaster: LogStreamBroadcaster = None):
        self.stream = stream
        self.broadcaster = broadcaster or get_log_broadcaster()
        self._line_buffer = ""
    
    def write(self, data: str):
        """写入数据"""
        # 写入原始流
        self.stream.write(data)
        self.stream.flush()
        
        # 广播
        if data:
            self.broadcaster.broadcast(data)
    
    def flush(self):
        """刷新"""
        self.stream.flush()
    
    def isatty(self):
        """检查是否为 TTY"""
        return self.stream.isatty()


def install_stream_capture():
    """
    安装流捕获器
    
    捕获 stdout 和 stderr 并广播
    """
    import sys
    
    broadcaster = get_log_broadcaster()
    broadcaster.enable()
    
    # 保存原始流
    if not hasattr(sys, '_original_stdout'):
        sys._original_stdout = sys.stdout
    if not hasattr(sys, '_original_stderr'):
        sys._original_stderr = sys.stderr
    
    # 替换为标准输出
    sys.stdout = StreamCapture(sys._original_stdout, broadcaster)
    sys.stderr = StreamCapture(sys._original_stderr, broadcaster)


def uninstall_stream_capture():
    """卸载流捕获器"""
    import sys
    
    if hasattr(sys, '_original_stdout'):
        sys.stdout = sys._original_stdout
    if hasattr(sys, '_original_stderr'):
        sys.stderr = sys._original_stderr
    
    broadcaster = get_log_broadcaster()
    broadcaster.disable()
