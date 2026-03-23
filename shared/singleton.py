#!/usr/bin/env python3
"""
Generic singleton factory for hardware modules.

Provides thread-safe singleton pattern to eliminate duplication
in chassis, damiao, lift, and sensor_manager modules.
"""

import threading
from typing import TypeVar, Callable, Optional, Any

T = TypeVar('T')


class SingletonFactory:
    """Thread-safe singleton factory.
    
    Usage:
        factory = SingletonFactory(lambda: MyClass())
        instance = factory.get()
    """
    
    def __init__(self, factory_fn: Callable[[], T]) -> None:
        """Initialize with factory function.
        
        Args:
            factory_fn: Function that creates the instance
        """
        self._factory_fn = factory_fn
        self._instance: Optional[T] = None
        self._lock = threading.Lock()
    
    def get(self) -> T:
        """Get singleton instance (thread-safe)."""
        if self._instance is None:
            with self._lock:
                if self._instance is None:
                    self._instance = self._factory_fn()
        return self._instance
    
    def reset(self) -> None:
        """Reset singleton (for testing)."""
        with self._lock:
            self._instance = None


def create_singleton(factory_fn: Callable[[], T]) -> Callable[[], T]:
    """Create a singleton getter function.
    
    This is a convenience function for simple cases where you just
    need a getter function, not the full factory object.
    
    Usage:
        get_instance = create_singleton(lambda: MyClass())
        obj = get_instance()  # Always returns same instance
    
    Args:
        factory_fn: Factory function to create the instance
        
    Returns:
        Getter function that returns the singleton
    """
    factory = SingletonFactory(factory_fn)
    return factory.get
