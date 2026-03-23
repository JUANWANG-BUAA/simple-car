#!/usr/bin/env python3
"""
CAN interface mixin for hardware controllers.

Eliminates duplication of CAN initialization and simulation fallback
logic across chassis, damiao, and lift controllers.
"""

import time
import subprocess
from typing import Optional, Any
from can import Bus


class CANMixin:
    """Mixin providing CAN bus initialization and management.
    
    Usage:
        class MyController(CANMixin):
            def __init__(self, channel, bitrate):
                self.bus = None
                self.simulation = False
                self._setup_can(channel, bitrate)
    """
    
    bus: Optional[Bus] = None
    simulation: bool = False
    
    def _setup_can(self, channel: str, bitrate: int, logger: Optional[Any] = None) -> bool:
        """Setup CAN interface with automatic simulation fallback.
        
        Args:
            channel: CAN interface name (e.g., 'can1')
            bitrate: CAN bitrate (e.g., 250000)
            logger: Optional logger for output
            
        Returns:
            True if CAN initialized successfully, False if simulation mode
        """
        log = logger or self._get_dummy_log()
        
        try:
            self._configure_can_interface(channel, bitrate, log)
            self.bus = Bus(channel=channel, bitrate=bitrate, bustype="socketcan")
            log.info(f"CAN {channel} @ {bitrate}bps")
            return True
            
        except Exception as e:
            log.warning(f"CAN initialization failed: {e}")
            log.info("Auto-switching to simulation mode")
            self.simulation = True
            self.bus = None
            return False
    
    def _configure_can_interface(self, channel: str, bitrate: int, log: Any) -> None:
        """Configure CAN interface using ip commands."""
        # Check if interface exists
        result = subprocess.run(
            ["ip", "link", "show", channel],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            raise RuntimeError(f"CAN interface {channel} not found")
        
        # Configure interface
        subprocess.run(
            ["sudo", "ip", "link", "set", channel, "down"],
            capture_output=True
        )
        time.sleep(0.1)
        subprocess.run(
            ["sudo", "ip", "link", "set", channel, "type", "can", 
             "bitrate", str(bitrate)],
            capture_output=True
        )
        time.sleep(0.1)
        subprocess.run(
            ["sudo", "ip", "link", "set", channel, "up"],
            capture_output=True
        )
        time.sleep(0.3)
    
    def _get_dummy_log(self) -> Any:
        """Get dummy logger if none provided."""
        class DummyLog:
            def info(self, msg: str) -> None: pass
            def warning(self, msg: str) -> None: pass
            def error(self, msg: str) -> None: pass
            def debug(self, msg: str) -> None: pass
            def can_tx(self, *args) -> None: pass
            def can_rx(self, *args) -> None: pass
        return DummyLog()
