"""
虚拟日志类 - 当没有提供日志接口时使用

提供与 ModuleInterface 相同的接口，但只输出到控制台（带颜色）
"""


class DummyLog:
    """虚拟日志基类 - 无日志时使用彩色 print"""

    # ANSI 颜色代码
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"
    BRIGHT_CYAN = "\033[96m"
    DIM = "\033[2m"
    RESET = "\033[0m"

    def __init__(self, name: str = "Module"):
        self.name = name

    def info(self, msg: str) -> None:
        print(f"{self.CYAN}[{self.name}] {self.RESET}{msg}")

    def debug(self, msg: str) -> None:
        print(f"{self.DIM}[{self.name}] {msg}{self.RESET}")

    def warning(self, msg: str) -> None:
        print(f"{self.YELLOW}[{self.name} WARN] {self.RESET}{msg}")

    def error(self, msg: str) -> None:
        print(f"{self.RED}[{self.name} ERR] {self.RESET}{msg}")

    def state(self, **kwargs) -> None:
        """记录状态信息 - 子类可重写"""
        if kwargs:
            parts = [f"{k}={v}" for k, v in kwargs.items()]
            print(f"{self.GREEN}[{self.name}] {self.RESET}{', '.join(parts)}")

    def sensor(self, **kwargs) -> None:
        """记录传感器数据 - 默认不输出"""
        pass

    def can_tx(self, can_id: int, data: bytes) -> None:
        """记录 CAN 发送帧"""
        print(f"{self.DIM}[{self.name}] TX 0x{can_id:03X} {data.hex().upper()}{self.RESET}")

    def can_rx(self, can_id: int, data: bytes) -> None:
        """记录 CAN 接收帧"""
        print(f"{self.DIM}[{self.name}] RX 0x{can_id:03X} {data.hex().upper()}{self.RESET}")


class ChassisDummyLog(DummyLog):
    """底盘虚拟日志"""

    def __init__(self):
        super().__init__("Chassis")

    def state(self, **kwargs) -> None:
        if "gear" in kwargs:
            gear_str = {0: "N", 1: "R", 2: "D", 3: "P"}.get(kwargs.get("gear", 0), "?")
            print(
                f"{self.BRIGHT_CYAN}[{self.name}] Gear={gear_str} Speed={kwargs.get('speed', 0):.2f}m/s Steering={kwargs.get('steering', 0):.1f}deg{self.RESET}"
            )
        elif "odom" in kwargs:
            print(
                f"{self.GREEN}[{self.name}] Odom: x={kwargs.get('x', 0):.2f}m y={kwargs.get('y', 0):.2f}m theta={kwargs.get('theta', 0):.2f}rad dist={kwargs.get('distance', 0):.2f}m{self.RESET}"
            )


class DamiaoDummyLog(DummyLog):
    """达妙电机虚拟日志"""

    def __init__(self):
        super().__init__("Damiao")

    def state(self, **kwargs) -> None:
        if "target_pos" in kwargs:
            print(
                f"{self.GREEN}[{self.name}] Motor {kwargs.get('motor_id', '?')} reached target {kwargs['target_pos']:.2f} deg{self.RESET}"
            )
        elif "position" in kwargs:
            print(
                f"{self.MAGENTA}[{self.name}] {kwargs.get('motor_id', '?')}: pos={kwargs['position']:.2f} deg vel={kwargs.get('velocity', 0):.2f} deg/s{self.RESET}"
            )


class LiftDummyLog(DummyLog):
    """升降虚拟日志"""

    def __init__(self):
        super().__init__("Lift")

    def state(self, **kwargs) -> None:
        if "target_pos" in kwargs:
            print(
                f"{self.GREEN}[{self.name}] Position reached: {kwargs['target_pos'] / 1000000:.3f}m ({kwargs['target_pos']} pulses){self.RESET}"
            )
        elif "position" in kwargs:
            print(
                f"{self.BLUE}[{self.name}] Pos: {kwargs['position'] / 1000000:.3f}m Speed: {kwargs.get('speed', 0)} pps{self.RESET}"
            )


class OrchestratorDummyLog(DummyLog):
    """编排器虚拟日志"""

    def __init__(self):
        super().__init__("Orchestrator")

    def state(self, **kwargs) -> None:
        status = kwargs.get("status", "")
        if status == "started":
            print(
                f"{self.GREEN}[{self.name}] Sequence started: {kwargs.get('points', 0)} points{self.RESET}"
            )
        elif status == "completed":
            print(f"{self.GREEN}[{self.name}] Sequence completed{self.RESET}")
        elif status == "stopped":
            print(f"{self.YELLOW}[{self.name}] Sequence stopped{self.RESET}")
        elif status == "point_start":
            print(
                f"{self.BLUE}[{self.name}] Point {kwargs.get('current', 0)}/{kwargs.get('total', 0)}: t={kwargs.get('time', 0)}s{self.RESET}"
            )
        elif status == "point_done":
            print(
                f"{self.GREEN}[{self.name}] Point {kwargs.get('current', 0)} completed{self.RESET}"
            )
