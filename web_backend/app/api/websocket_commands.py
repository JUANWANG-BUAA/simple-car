"""Command registration for websocket control handlers."""

from __future__ import annotations

from typing import Any, Awaitable, Callable

from fastapi import WebSocket

from .websocket_payloads import (
    validate_chassis_move,
    validate_gimbal_set_multi,
    validate_gimbal_set_pos,
    validate_lift_move_to,
    validate_lift_stop,
    validate_recover_level,
    validate_sensor_replay,
    validate_sequence_run,
)
from .websocket_runtime import get_backend_logger

RegisterCommand = Callable[
    [str],
    Callable[[Callable[[WebSocket, dict[str, Any]], Awaitable[None]]], Callable[[WebSocket, dict[str, Any]], Awaitable[None]]],
]
SendMessage = Callable[[WebSocket, str, dict[str, Any]], Awaitable[None]]
SendSuccessResult = Callable[[WebSocket, str, bool], Awaitable[None]]


def register_default_commands(
    *,
    register_command: RegisterCommand,
    hardware_getter: Callable[[], Any],
    manager_getter: Callable[[], Any],
    send_message: SendMessage,
    send_success_result: SendSuccessResult,
) -> None:
    async def send_sensor_result(websocket: WebSocket, cmd_type: str, success: bool) -> None:
        data: dict[str, Any] = {"success": success}
        if success:
            hardware = hardware_getter()
            status_getter = getattr(hardware, "sensor_status", None)
            if callable(status_getter):
                try:
                    data["status"] = await status_getter()
                except Exception as exc:
                    data["status_error"] = str(exc)
        await send_message(websocket, f"{cmd_type}.result", data)

    @register_command("gimbal.set_pos")
    async def handle_gimbal_set_pos(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_gimbal_set_pos(data)
        result = await hardware.gimbal_set_pos(
            axis=data["axis"],
            degrees=data["degrees"],
            velocity=data.get("velocity"),
        )
        await send_success_result(websocket, "gimbal.set_pos", result)

    @register_command("gimbal.set_multi")
    async def handle_gimbal_set_multi(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_gimbal_set_multi(data)
        result = await hardware.gimbal_set_multi(
            positions=data["positions"],
            velocity=data.get("velocity"),
        )
        await send_success_result(websocket, "gimbal.set_multi", result)

    @register_command("gimbal.home")
    async def handle_gimbal_home(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await hardware.gimbal_home()
        await send_success_result(websocket, "gimbal.home")

    @register_command("gimbal.stop")
    async def handle_gimbal_stop(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] gimbal.stop")
        await hardware.gimbal_stop()
        await send_success_result(websocket, "gimbal.stop")

    @register_command("gimbal.enable")
    async def handle_gimbal_enable(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] gimbal.enable")
        await hardware.gimbal_enable()
        await send_success_result(websocket, "gimbal.enable")

    @register_command("gimbal.disable")
    async def handle_gimbal_disable(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] gimbal.disable")
        await hardware.gimbal_disable()
        await send_success_result(websocket, "gimbal.disable")

    @register_command("gimbal.recover")
    async def handle_gimbal_recover(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_recover_level(data)
        result = await hardware.gimbal_recover(level=data["level"])
        await send_message(websocket, "gimbal.recover.result", result)

    @register_command("lift.move_to")
    async def handle_lift_move_to(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_lift_move_to(data)
        log = get_backend_logger()
        if log:
            log.info(f"[WS] lift.move_to pos={data['position_mm']}mm speed={data.get('speed')}")
        result = await hardware.lift_move_to(
            position_mm=data["position_mm"],
            speed=data.get("speed"),
        )
        await send_success_result(websocket, "lift.move_to", result)

    @register_command("lift.home")
    async def handle_lift_home(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await hardware.lift_home()
        await send_success_result(websocket, "lift.home")

    @register_command("lift.stop")
    async def handle_lift_stop(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_lift_stop(data)
        log = get_backend_logger()
        if log:
            reason = data.get("reason") or "unspecified"
            log.info(f"[WS] lift.stop reason={reason}")
        await hardware.lift_stop()
        await send_success_result(websocket, "lift.stop")

    @register_command("lift.enable")
    async def handle_lift_enable(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await hardware.lift_enable()
        await send_success_result(websocket, "lift.enable")

    @register_command("lift.disable")
    async def handle_lift_disable(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await hardware.lift_disable()
        await send_success_result(websocket, "lift.disable")

    @register_command("lift.recover")
    async def handle_lift_recover(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_recover_level(data)
        result = await hardware.lift_recover(level=data["level"])
        await send_message(websocket, "lift.recover.result", result)

    @register_command("chassis.move")
    async def handle_chassis_move(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_chassis_move(data)
        log = get_backend_logger()
        if log:
            log.info(
                f"[WS] chassis.move dir={data['direction']}"
                f" speed={data['speed']} steer={data.get('steering', 0)}"
            )
        await hardware.chassis_move(
            direction=data["direction"],
            speed=data["speed"],
            steering=data.get("steering", 0.0),
        )
        await send_success_result(websocket, "chassis.move")

    @register_command("chassis.stop")
    async def handle_chassis_stop(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] chassis.stop")
        await hardware.chassis_stop()
        await send_success_result(websocket, "chassis.stop")

    @register_command("chassis.reset_odometry")
    async def handle_chassis_reset_odometry(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await hardware.chassis_reset_odometry()
        await send_success_result(websocket, "chassis.reset_odometry")

    @register_command("emergency_stop")
    async def handle_emergency_stop(_websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        manager = manager_getter()
        log = get_backend_logger()
        if log:
            log.warning("[WS] EMERGENCY STOP triggered by user")
        await hardware.emergency_stop()
        await manager.broadcast(
            {"type": "emergency_stop", "data": {"triggered": True, "by": "user"}}
        )

    @register_command("sequence.run")
    async def handle_sequence_run(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        manager = manager_getter()
        data = validate_sequence_run(data)

        async def status_callback(update: dict[str, Any]) -> None:
            await manager.broadcast({
                "type": "sequence.update",
                "data": update,
            })

        started = await hardware.start_sequence(
            data.get("file"),
            status_callback=status_callback,
        )
        if not started:
            await send_message(
                websocket,
                "sequence.run.result",
                {"success": False, "error": "Sequence already running"},
            )
            return
        await send_message(websocket, "sequence.run.result", {"success": True, "started": True})

    @register_command("sequence.status")
    async def handle_sequence_status(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await send_message(
            websocket,
            "sequence.status.result",
            {"running": hardware.is_sequence_running()},
        )

    @register_command("sequence.stop")
    async def handle_sequence_stop(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        await hardware.stop_sequence()
        await send_success_result(websocket, "sequence.stop")

    @register_command("enable_all")
    async def handle_enable_all(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        result = await hardware.enable_all()
        await send_message(websocket, "enable_all.result", result)

    @register_command("disable_all")
    async def handle_disable_all(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        result = await hardware.disable_all()
        await send_message(websocket, "disable_all.result", result)

    @register_command("get_enabled_status")
    async def handle_get_enabled_status(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        status = await hardware.get_enabled_status()
        await send_message(websocket, "enabled_status", status)

    @register_command("get_state")
    async def handle_get_state(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        state = await hardware.get_state()
        payload = state.to_dict()
        payload["hardware_mode"] = hardware.get_hardware_runtime()
        await send_message(websocket, "state", payload)

    @register_command("sensor.start")
    async def handle_sensor_start(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        result = await hardware.sensor_start()
        await send_sensor_result(websocket, "sensor.start", result)

    @register_command("sensor.stop")
    async def handle_sensor_stop(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        result = await hardware.sensor_stop()
        await send_sensor_result(websocket, "sensor.stop", result)

    @register_command("sensor.record")
    async def handle_sensor_record(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] sensor.record")
        result = await hardware.sensor_record()
        await send_sensor_result(websocket, "sensor.record", result)

    @register_command("sensor.stop_record")
    async def handle_sensor_stop_record(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] sensor.stop_record")
        result = await hardware.sensor_stop_record()
        await send_sensor_result(websocket, "sensor.stop_record", result)

    @register_command("sensor.replay")
    async def handle_sensor_replay(websocket: WebSocket, data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        data = validate_sensor_replay(data)
        log = get_backend_logger()
        if log:
            log.info(
                f"[WS] sensor.replay bag_file={data.get('bag_file')} loop={data.get('loop', False)}"
            )
        result = await hardware.sensor_replay(
            bag_file=data.get("bag_file"),
            loop=data.get("loop", False),
        )
        await send_sensor_result(websocket, "sensor.replay", result)

    @register_command("sensor.stop_replay")
    async def handle_sensor_stop_replay(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        log = get_backend_logger()
        if log:
            log.info("[WS] sensor.stop_replay")
        result = await hardware.sensor_stop_replay()
        await send_sensor_result(websocket, "sensor.stop_replay", result)

    @register_command("sensor.kill_all")
    async def handle_sensor_kill_all(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        result = await hardware.sensor_kill_all()
        await send_sensor_result(websocket, "sensor.kill_all", result)

    @register_command("sensor.status")
    async def handle_sensor_status(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        status = await hardware.sensor_status()
        await send_message(websocket, "sensor.status", status)

    @register_command("sensor.subscribe")
    async def handle_sensor_subscribe(websocket: WebSocket, _data: dict[str, Any]) -> None:
        hardware = hardware_getter()
        manager = manager_getter()
        if not manager.has_sensor_subscription(websocket):

            async def sensor_callback(status_data: dict[str, Any]) -> None:
                await manager.send_personal(
                    websocket,
                    {"type": "sensor.status.update", "data": status_data},
                )

            manager.register_sensor_subscription(websocket, sensor_callback)

        status_getter = getattr(hardware, "sensor_status", None)
        if callable(status_getter):
            status = await status_getter()
            await send_message(websocket, "sensor.status.update", status)
        await send_success_result(websocket, "sensor.subscribe")
