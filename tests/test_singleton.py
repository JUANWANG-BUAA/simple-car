#!/usr/bin/env python3
"""
测试共享单例工厂模块
"""
import threading
import time
import pytest
from shared.singleton import SingletonFactory, create_singleton


class TestSingletonFactory:
    """测试 SingletonFactory 类"""
    
    def test_basic_singleton(self):
        """测试基本单例功能"""
        call_count = 0
        
        def create_instance():
            nonlocal call_count
            call_count += 1
            return {"id": call_count}
        
        factory = SingletonFactory(create_instance)
        
        # 获取两次实例
        instance1 = factory.get()
        instance2 = factory.get()
        
        # 应该是同一个实例
        assert instance1 is instance2
        # 工厂函数只应被调用一次
        assert call_count == 1
        assert instance1["id"] == 1
    
    def test_reset(self):
        """测试重置功能"""
        factory = SingletonFactory(lambda: {"data": "test"})
        
        instance1 = factory.get()
        factory.reset()
        instance2 = factory.get()
        
        # 重置后应该是新实例
        assert instance1 is not instance2
    
    def test_thread_safety(self):
        """测试线程安全性"""
        call_count = 0
        
        def create_instance():
            nonlocal call_count
            time.sleep(0.01)  # 模拟耗时创建
            call_count += 1
            return {"id": call_count}
        
        factory = SingletonFactory(create_instance)
        instances = []
        
        def get_instance():
            instances.append(factory.get())
        
        # 启动多个线程
        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        
        # 所有线程应该获取同一个实例
        assert len(set(id(i) for i in instances)) == 1
        # 工厂函数只应被调用一次
        assert call_count == 1


class TestCreateSingleton:
    """测试 create_singleton 函数"""
    
    def test_create_singleton(self):
        """测试创建单例 getter 函数"""
        counter = [0]  # 使用 list 实现 nonlocal
        
        def factory():
            counter[0] += 1
            return f"instance_{counter[0]}"
        
        get_instance = create_singleton(factory)
        
        # 多次调用返回相同实例
        assert get_instance() == "instance_1"
        assert get_instance() == "instance_1"
        assert counter[0] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
