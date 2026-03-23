"""
单例模式工具类

提供线程安全的单例实现，支持多种创建方式
"""
import threading
from typing import Type, TypeVar, Dict, Any

T = TypeVar('T')


class SingletonMeta(type):
    """单例元类
    
    使用方式:
        class MyClass(metaclass=SingletonMeta):
            def __init__(self):
                pass
    """
    _instances: Dict[Type, Any] = {}
    _lock = threading.Lock()
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]
    
    @classmethod
    def reset_instance(cls, target_cls: Type):
        """重置指定类的单例（主要用于测试）"""
        with cls._lock:
            cls._instances.pop(target_cls, None)


class SingletonMixin:
    """单例混入类
    
    使用方式:
        class MyClass(SingletonMixin):
            def __init__(self):
                pass
                
        # 获取实例
        instance = MyClass.get_instance()
    """
    _instance: Any = None
    _lock = threading.Lock()
    _initialized: bool = False
    
    @classmethod
    def get_instance(cls: Type[T], *args, **kwargs) -> T:
        """获取单例实例"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls(*args, **kwargs)
        return cls._instance
    
    @classmethod
    def reset_instance(cls):
        """重置单例（主要用于测试）"""
        with cls._lock:
            cls._instance = None
            cls._initialized = False
    
    def __new__(cls, *args, **kwargs):
        """防止直接创建多个实例"""
        if cls._instance is not None:
            return cls._instance
        return super().__new__(cls)


def singleton(cls: Type[T]) -> Type[T]:
    """单例装饰器
    
    使用方式:
        @singleton
        class MyClass:
            def __init__(self):
                pass
    """
    instances: Dict[Type, Any] = {}
    lock = threading.Lock()
    
    def get_instance(*args, **kwargs):
        if cls not in instances:
            with lock:
                if cls not in instances:
                    instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    def reset_instance():
        with lock:
            instances.pop(cls, None)
    
    # 修改类
    cls.get_instance = staticmethod(get_instance)
    cls.reset_instance = staticmethod(reset_instance)
    
    original_new = cls.__new__
    
    def __new__(cls_, *args, **kwargs):
        if cls_ not in instances:
            with lock:
                if cls_ not in instances:
                    if original_new is object.__new__:
                        return original_new(cls_)
                    return original_new(cls_, *args, **kwargs)
        return instances[cls_]
    
    cls.__new__ = __new__
    
    return cls
