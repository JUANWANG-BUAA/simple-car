#!/usr/bin/env python3
"""
测试 WebSocket 命令处理
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch

# 配置 pytest-asyncio
pytestmark = pytest.mark.asyncio

from web_backend.app.api.websocket import (
    COMMAND_HANDLERS,
    handle_gimbal_set_pos,
    handle_emergency_stop,
    handle_sequence_status,
)


class TestCommandRegistry:
    """测试命令注册表"""
    
    def test_all_commands_registered(self):
        """测试所有必要命令已注册"""
        required_commands = [
            'gimbal.set_pos',
            'gimbal.set_multi',
            'gimbal.home',
            'lift.move_to',
            'chassis.move',
            'sensor.start',
            'sensor.record',
            'emergency_stop',
            'sequence.status',
            'get_state',
        ]
        
        for cmd in required_commands:
            assert cmd in COMMAND_HANDLERS, f"命令 {cmd} 未注册"
    
    def test_command_handler_structure(self):
        """测试命令处理器结构正确"""
        for cmd, (handler, response_type) in COMMAND_HANDLERS.items():
            assert callable(handler), f"{cmd} 的处理器不可调用"
            assert isinstance(response_type, str), f"{cmd} 的响应类型不是字符串"
            assert response_type.endswith('.result') or response_type in ['sensor.status', 'state.update', 'sequence.status'], \
                f"{cmd} 的响应类型格式不正确"


class TestGimbalCommands:
    """测试云台命令"""
    
    @pytest.mark.asyncio
    async def test_handle_gimbal_set_pos(self):
        """测试云台位置设置"""
        with patch('web_backend.app.api.websocket.hardware') as mock_hw:
            mock_hw.gimbal_set_pos = AsyncMock(return_value=True)
            
            result = await handle_gimbal_set_pos({
                'axis': 'yaw',
                'degrees': 15.0,
                'velocity': 5.0
            })
            
            assert result is True
            mock_hw.gimbal_set_pos.assert_called_once_with(
                axis='yaw',
                degrees=15.0,
                velocity=5.0
            )
    
    @pytest.mark.asyncio
    async def test_handle_gimbal_set_pos_no_velocity(self):
        """测试云台位置设置（无速度参数）"""
        with patch('web_backend.app.api.websocket.hardware') as mock_hw:
            mock_hw.gimbal_set_pos = AsyncMock(return_value=True)
            
            result = await handle_gimbal_set_pos({
                'axis': 'pitch',
                'degrees': -10.0
            })
            
            assert result is True
            mock_hw.gimbal_set_pos.assert_called_once_with(
                axis='pitch',
                degrees=-10.0,
                velocity=None
            )


class TestEmergencyStop:
    """测试紧急停止"""
    
    @pytest.mark.asyncio
    async def test_emergency_stop_broadcasts(self):
        """测试紧急停止广播到所有客户端"""
        with patch('web_backend.app.api.websocket.hardware') as mock_hw, \
             patch('web_backend.app.api.websocket.manager') as mock_manager:
            
            mock_hw.emergency_stop = AsyncMock()
            mock_manager.broadcast = AsyncMock()
            
            result = await handle_emergency_stop({})
            
            assert result is True
            mock_hw.emergency_stop.assert_called_once()
            mock_manager.broadcast.assert_called_once_with({
                'type': 'emergency_stop',
                'data': {'triggered': True, 'by': 'user'}
            })


class TestSequenceCommands:
    """测试序列命令"""
    
    @pytest.mark.asyncio
    async def test_sequence_status_running(self):
        """测试序列状态查询（运行中）"""
        with patch('web_backend.app.api.websocket.hardware') as mock_hw:
            mock_hw.is_sequence_running = Mock(return_value=True)
            
            result = await handle_sequence_status({})
            
            assert result == {
                'running': True,
                'status': 'running'
            }
    
    @pytest.mark.asyncio
    async def test_sequence_status_idle(self):
        """测试序列状态查询（空闲）"""
        with patch('web_backend.app.api.websocket.hardware') as mock_hw:
            mock_hw.is_sequence_running = Mock(return_value=False)
            
            result = await handle_sequence_status({})
            
            assert result == {
                'running': False,
                'status': 'idle'
            }


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
