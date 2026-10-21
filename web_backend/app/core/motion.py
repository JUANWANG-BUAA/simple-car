"""Motion command facade mixed into HardwareManager.

Groups the gimbal/lift/chassis wrappers, emergency stop, and the unified
enable management. Depends only on the manager's _exec_async executor and
its subsystem singleton attributes (_motors/_lift/_chassis).
"""
from __future__ import annotations

import asyncio
from typing import Any, Awaitable, Callable

from chassis import Gear
from lift import mm_to_pulse


class MotionFacadeMixin:
    """Gimbal/lift/chassis command wrappers mixed into HardwareManager."""

    # Attributes provided by HardwareManager
    _motors: Any
    _lift: Any
    _chassis: Any
    _logger: Any | None
    _emergency_timeout: float
    _exec_async: Callable[..., Awaitable[Any]]

    # ==================== 云台控制 (degree) ====================
    async def gimbal_set_pos(self, axis: str, degrees: float, velocity: float | None = None) -> bool:
        return await self._exec_async(
            self._motors.set_pos, axis, float(degrees), float(velocity) if velocity is not None else None)

    async def gimbal_set_multi(self, positions: dict[str, float], velocity: float | None = None) -> bool:
        return await self._exec_async(
            self._motors.set_multi, positions, float(velocity) if velocity is not None else None)

    async def gimbal_home(self) -> bool:
        return await self._exec_async(self._motors.home)

    async def gimbal_stop(self) -> bool:
        return await self._exec_async(self._motors.stop)

    async def gimbal_enable(self) -> bool:
        """使能云台电机（不关闭CAN连接，用于手动重启）"""
        return await self._exec_async(self._motors.enable)

    async def gimbal_disable(self) -> bool:
        """禁用云台电机（不关闭CAN连接，用于手动停止）"""
        return await self._exec_async(self._motors.disable)

    async def _recover(self, target: str, level: str) -> dict[str, Any]:
        """Recover a subsystem driver or CAN bus (target: gimbal | lift)."""
        subsystem = self._motors if target == "gimbal" else self._lift
        if level == "driver":
            return await self._exec_async(
                subsystem.recover_driver,
                timeout=10.0,
                op_name=f"{target}.recover.driver",
            )
        if level == "bus":
            return await self._exec_async(
                subsystem.recover_bus,
                timeout=20.0,
                op_name=f"{target}.recover.bus",
            )
        raise ValueError("level must be one of: driver, bus")

    async def gimbal_recover(self, level: str = "driver") -> dict[str, Any]:
        """Recover gimbal driver or CAN bus."""
        return await self._recover("gimbal", level)

    # ==================== 升降控制 (mm, -500 to 1000) ====================
    async def lift_move_to(self, position_mm: float, speed: int | None = None) -> bool:
        # 支持负位置：-500mm 到 1000mm
        position_mm = max(-500, min(1000, position_mm))
        if speed is not None:
            speed = max(1, min(1200, int(speed)))
        return await self._exec_async(
            self._lift.move_to, mm_to_pulse(position_mm), speed)

    async def lift_home(self) -> bool:
        return await self.lift_move_to(0)

    async def lift_stop(self) -> bool:
        return await self._exec_async(self._lift.stop)

    async def lift_enable(self) -> bool:
        """使能升降驱动器（不关闭CAN连接，用于手动重启）"""
        return await self._exec_async(self._lift.enable)

    async def lift_disable(self) -> bool:
        """禁用升降驱动器（不关闭CAN连接，用于手动停止）"""
        return await self._exec_async(self._lift.disable)

    async def lift_recover(self, level: str = "driver") -> dict[str, Any]:
        """Recover lift driver or CAN bus."""
        return await self._recover("lift", level)

    # ==================== 底盘控制 ====================
    async def chassis_move(
        self, direction: str, speed: float = 0.0, steering: float = 0.0
    ) -> bool:
        # speed 仅在非 stop 方向生效，给默认值让 chassis_move("stop") 可直接调用
        if direction == 'stop':
            return await self._exec_async(self._chassis.stop)
        else:
            gear = Gear.D if direction == 'forward' else Gear.R
            # manual=True：Web 手动运动纳入 dead-man 租约，心跳超时看门狗自动停车
            return await self._exec_async(
                self._chassis.move, gear, float(speed), float(steering), manual=True
            )

    async def chassis_stop(self) -> bool:
        return await self._exec_async(self._chassis.stop)

    async def chassis_heartbeat(self) -> bool:
        """Refresh the manual-motion dead-man lease (returns whether one was armed)."""
        return await self._exec_async(
            self._chassis.heartbeat,
            timeout=2.0,
            op_name="chassis.heartbeat",
        )

    async def chassis_reset_odometry(self) -> None:
        await self._exec_async(self._chassis.reset_odometry)

    # ==================== 紧急停止 ====================
    async def emergency_stop(self) -> None:
        def _stop() -> None:
            errors: list[str] = []
            for name, action in (
                ("chassis", getattr(self, "_chassis", None) and self._chassis.stop),
                ("gimbal", getattr(self, "_motors", None) and self._motors.stop),
                ("lift", getattr(self, "_lift", None) and self._lift.stop),
            ):
                if action is None:
                    continue
                try:
                    result = action()
                    # 控制器契约：stop 返回 bool，全部帧送达才为 True；
                    # 旧实现返回 None 时按成功对待，避免误判
                    if result is False:
                        errors.append(f"{name}: stop frames not fully delivered")
                except Exception as exc:
                    errors.append(f"{name}: {exc}")
            if errors:
                if self._logger:
                    # 经日志流实时上报“急停指令未完全送达”，不允许静默
                    self._logger.module('hardware').error(
                        "Emergency stop incomplete: " + "; ".join(errors)
                    )
                raise RuntimeError("; ".join(errors))

        stop_hardware = self._exec_async(
            _stop,
            timeout=self._emergency_timeout,
            use_lock=False,
            op_name="emergency_stop",
            serialize=False,
        )
        sequence_service = getattr(self, '_sequence_service', None)
        if sequence_service is None:
            await stop_hardware
            return
        # 同时停止编排与硬件，避免停车后序列继续发送下一条运动指令。
        results = await asyncio.gather(
            stop_hardware, sequence_service.stop(), return_exceptions=True
        )
        errors = [result for result in results if isinstance(result, BaseException)]
        if errors:
            raise RuntimeError('; '.join(str(error) for error in errors))

    # ==================== 统一使能管理 ====================
    async def _set_all_enabled(self, enable: bool) -> dict[str, bool]:
        """一键使能/失能所有子系统

        Returns:
            dict: {"gimbal": bool, "lift": bool}
        """
        action = "enable" if enable else "disable"
        results: dict[str, bool] = {}

        # 使能/失能云台
        try:
            if enable:
                result = await self.gimbal_enable()
            else:
                result = await self.gimbal_disable()
            results['gimbal'] = result is not False
        except Exception as e:
            if self._logger:
                self._logger.module('hardware').error(f"Gimbal {action} failed: {e}")
            results['gimbal'] = False

        # 使能/失能升降
        try:
            if enable:
                result = await self.lift_enable()
            else:
                result = await self.lift_disable()
            results['lift'] = result is not False
        except Exception as e:
            if self._logger:
                self._logger.module('hardware').error(f"Lift {action} failed: {e}")
            results['lift'] = False

        return results

    async def enable_all(self) -> dict[str, bool]:
        """一键使能所有子系统"""
        return await self._set_all_enabled(True)

    async def disable_all(self) -> dict[str, bool]:
        """一键失能所有子系统"""
        return await self._set_all_enabled(False)

    async def get_enabled_status(self) -> dict[str, bool]:
        """获取所有子系统使能状态

        Returns:
            dict: {"gimbal": bool, "lift": bool}
        """
        gimbal_enabled = await self._exec_async(self._motors.is_enabled)
        lift_enabled = await self._exec_async(self._lift.is_enabled)
        return {
            "gimbal": gimbal_enabled,
            "lift": lift_enabled
        }
