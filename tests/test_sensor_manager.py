#!/usr/bin/env python3
"""
测试传感器管理器
"""
import pytest
from unittest.mock import Mock, patch

from sensor_manager_module import get_sensor_manager, reset_sensor_manager
from sensor_manager_module.enums import SensorStatus, RecordStatus
from sensor_manager_module.models import SensorManagerState, ProcessInfo


class TestSensorManagerSingleton:
    """测试传感器管理器单例"""
    
    def setup_method(self):
        """每个测试前重置单例"""
        reset_sensor_manager()
    
    def teardown_method(self):
        """每个测试后清理"""
        reset_sensor_manager()
    
    def test_singleton_instance(self):
        """测试单例实例唯一性"""
        sm1 = get_sensor_manager()
        sm2 = get_sensor_manager()
        
        assert sm1 is sm2
    
    def test_simulation_mode_on_windows(self):
        """测试 Windows 上自动使用模拟模式"""
        with patch('platform.system', return_value='Windows'):
            reset_sensor_manager()
            sm = get_sensor_manager()
            
            assert sm.mode == 'simulation'
            assert sm.available is True


class TestSensorManagerState:
    """测试传感器状态模型"""
    
    def test_state_creation(self):
        """测试状态对象创建"""
        state = SensorManagerState(
            mode='simulation',
            available=True,
            roscore=ProcessInfo(name="roscore", alive=True),
            nodes={},
            record_status=RecordStatus.IDLE.value,
            record_process=ProcessInfo(name="recorder"),
            replay_process=ProcessInfo(name="replay"),
            bag_files=[]
        )
        
        assert state.mode == 'simulation'
        assert state.available is True
        assert state.record_status == 'idle'
    
    def test_state_to_dict(self):
        """测试状态转字典"""
        state = SensorManagerState(
            mode='simulation',
            available=True,
            roscore=ProcessInfo(name="roscore", alive=True, pid=1234),
            nodes={},
            record_status=RecordStatus.RECORDING.value,
            record_process=ProcessInfo(name="recorder", alive=True),
            replay_process=ProcessInfo(name="replay", alive=False),
            bag_files=['test.bag'],
            ros_nodes=[{'name': '/node1'}],
            ros_topics=[{'name': '/topic1'}]
        )
        
        data = state.to_dict()
        
        assert isinstance(data, dict)
        assert data['mode'] == 'simulation'
        assert data['available'] is True
        assert data['record_status'] == 'recording'
        assert 'roscore' in data
        assert 'nodes' in data
        assert data['bag_files'] == ['test.bag']


class TestSensorControl:
    """测试传感器控制功能"""
    
    def setup_method(self):
        """每个测试前重置"""
        reset_sensor_manager()
        self.sm = get_sensor_manager()
    
    def teardown_method(self):
        """每个测试后停止传感器"""
        self.sm.stop()
        reset_sensor_manager()
    
    def test_start_stop_simulation(self):
        """测试模拟模式下启动和停止"""
        # 启动
        result = self.sm.start()
        assert result is True
        
        status = self.sm.status()
        assert status.mode == 'simulation'
        
        # 停止
        result = self.sm.stop()
        assert result is True
    
    def test_record_simulation(self):
        """测试模拟模式下录制"""
        self.sm.start()
        
        # 开始录制
        result = self.sm.record()
        assert result is True
        
        status = self.sm.status()
        assert status.record_status == RecordStatus.RECORDING.value
        
        # 停止录制
        result = self.sm.stop_record()
        assert result is True
        
        status = self.sm.status()
        assert status.record_status == RecordStatus.IDLE.value


class TestProcessInfo:
    """测试进程信息模型"""
    
    def test_process_info_creation(self):
        """测试进程信息创建"""
        proc = ProcessInfo(
            pid=1234,
            pgid=1234,
            name="test_process",
            alive=True,
            start_time=1234567890.0
        )
        
        assert proc.pid == 1234
        assert proc.name == "test_process"
        assert proc.alive is True
    
    def test_process_info_to_dict(self):
        """测试进程信息转字典"""
        proc = ProcessInfo(pid=1234, name="test", alive=True)
        data = proc.to_dict()
        
        assert data['pid'] == 1234
        assert data['name'] == "test"
        assert data['alive'] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
