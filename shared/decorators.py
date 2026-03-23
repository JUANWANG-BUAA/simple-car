#!/usr/bin/env python3
"""
Decorators for reducing code duplication.

Provides decorators for common patterns in web backend and hardware modules.
"""

import asyncio
import functools
from typing import Callable, Any, Optional, Dict


def async_method(check_enabled: bool = False) -> Callable:
    """Decorator to convert sync method to async using thread pool.
    
    Eliminates repetitive _exec_async patterns in HardwareManager.
    
    Usage:
        class MyClass:
            @async_method()
            def sync_operation(self, arg): ...
            
        obj = MyClass()
        result = await obj.sync_operation(arg)  # Runs in thread pool
    
    Args:
        check_enabled: If True, check if hardware is enabled before executing
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(self, *args, **kwargs):
            # Check if hardware is enabled (optional)
            if check_enabled and hasattr(self, '_enabled'):
                if not self._enabled:
                    return False
            
            # Get or create event loop
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                # No loop running, execute synchronously
                return func(self, *args, **kwargs)
            
            # Run in executor
            return await loop.run_in_executor(None, 
                functools.partial(func, self, *args, **kwargs))
        
        return async_wrapper
    return decorator


def command_handler(permission: Optional[str] = None) -> Callable:
    """Decorator for WebSocket command handlers.
    
    Standardizes command handling pattern:
    - Execute handler
    - Send result response
    - Handle errors
    
    Usage:
        @command_handler()
        async def handle_gimbal_set_pos(websocket, data):
            return await hardware.gimbal_set_pos(**data)
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(websocket, data: Dict[str, Any], manager, hardware):
            try:
                result = await func(websocket, data, hardware)
                await manager.send_personal(websocket, {
                    'type': f'{func.__name__.replace("handle_", "").replace("_", ".")}.result',
                    'data': {'success': result}
                })
                return result
            except Exception as e:
                await manager.send_personal(websocket, {
                    'type': 'error',
                    'data': {'message': str(e)}
                })
                raise
        
        # Store metadata for command registration
        wrapper._is_command_handler = True
        wrapper._command_name = func.__name__.replace('handle_', '').replace('_', '.')
        return wrapper
    return decorator


def validate_path(base_path_attr: str = 'base_path') -> Callable:
    """Decorator to validate file path safety.
    
    Prevents path traversal attacks by ensuring paths stay within base directory.
    
    Usage:
        @validate_path('workspace_path')
        def load_file(self, filename: str): ...
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(self, filename: str, *args, **kwargs):
            from pathlib import Path
            
            # Security checks
            if '..' in filename or '/' in filename or '\\' in filename or '%' in filename:
                raise ValueError("Invalid file name: path traversal detected")
            
            if not __import__('re').match(r'^[\w\-\.]+$', filename):
                raise ValueError("Invalid file name format")
            
            # Get base path from instance
            base_path = getattr(self, base_path_attr, None)
            if base_path is None:
                raise RuntimeError(f"Base path not set: {base_path_attr}")
            
            # Resolve and validate
            file_path = Path(base_path) / filename
            resolved_path = file_path.resolve()
            resolved_base = Path(base_path).resolve()
            
            try:
                resolved_path.relative_to(resolved_base)
            except ValueError:
                raise ValueError("Access denied: path outside base directory")
            
            return func(self, str(file_path), *args, **kwargs)
        
        return wrapper
    return decorator
