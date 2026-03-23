#!/usr/bin/env python3
"""
测试硬件状态数据类
"""
import pytest
from dataclasses import asdict

from web_backend.app.core.hardware import (
    GimbalState,
    LiftState,
    ChassisState,
    SystemState
)


class TestGimbalState:
    """测试云台状态"""
    
    def test_default_values(self):
        """测试默认值"""
        state = GimbalState()
        
        assert state.yaw == 0.0
        assert state.pitch == 0.0
        assert state.roll == 0.0
        assert state.enabled is False
    
    def test_custom_values(self):
        """测试自定义值"""
        state = GimbalState(
            yaw=15.5,
            pitch=-10.2,
            roll=5.0,
            enabled=True
        )
        
        assert state.yaw == 15.5
        assert state.pitch == -10.2
        assert state.roll == 5.0
        assert state.enabled is True
    
    def test_to_dict(self):
        """测试转字典"""
        state = GimbalState(yaw=10.0, pitch=-5.0, enabled=True)
        data = state.to_dict()
        
        assert data == {
            'yaw': 10.0,
            'pitch': -5.0,
            'roll': 0.0,
            'enabled': True
        }


class TestLiftState:
    """测试升降状态"""
    
    def test_default_values(self):
        """测试默认值"""
        state = LiftState()
        
        assert state.position_mm == 0.0
        assert state.target_mm == 0.0
        assert state.enabled is False
    
    def test_position_conversion(self):
        """测试位置值"""
        state = LiftState(
            position_mm=250.5,
            target_mm=300.0,
            enabled=True
        )
        
        assert state.position_mm == 250.5
        assert state.target_mm == 300.0


class TestChassisState:
    """测试底盘状态"""
    
    def test_default_values(self):
        """测试默认值"""
        state = ChassisState()
        
        assert state.speed == 0.0
        assert state.steering == 0.0
        assert state.gear == 'P'
        assert state.battery_voltage == 0.0
        assert state.battery_soc == 0.0
    
    def test_odometry_values(self):
        """测试里程计值"""
        state = ChassisState(
            odom_x=1.5,
            odom_y=2.0,
            odom_theta=0.785
        )
        
        assert state.odom_x == 1.5
        assert state.odom_y == 2.0
        assert state.odom_theta == 0.785


class TestSystemState:
    """测试系统状态"""
    
    def test_system_state_creation(self):
        """测试系统状态创建"""
        import time
        
        gimbal = GimbalState(yaw=10.0, enabled=True)
        lift = LiftState(position_mm=250.0, enabled=True)
        chassis = ChassisState(speed=0.5, gear='D')
        
        state = SystemState(
            gimbal=gimbal,
            lift=lift,
            chassis=chassis,
            timestamp=time.time()
        )
        
        assert state.gimbal.yaw == 10.0
        assert state.lift.position_mm == 250.0
        assert state.chassis.gear == 'D'
        assert state.timestamp > 0
    
    def test_system_state_to_dict(self):
        """测试系统状态转字典"""
        import time
        
        state = SystemState(
            gimbal=GimbalState(yaw=15.0),
            lift=LiftState(position_mm=100.0),
            chassis=ChassisState(speed=1.0),
            timestamp=1234567890.0
        )
        
        data = state.to_dict()
        
        assert isinstance(data, dict)
        assert 'gimbal' in data
        assert 'lift' in data
        assert 'chassis' in data
        assert 'timestamp' in data
        assert data['gimbal']['yaw'] == 15.0
        assert data['lift']['position_mm'] == 100.0
        assert data['chassis']['speed'] == 1.0
        assert data['timestamp'] == 1234567890.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
