#!/usr/bin/env python3
"""
Shared utilities for SimpleCar.

This module provides common functionality used across multiple hardware modules
to reduce code duplication and ensure consistency.
"""

from .singleton import SingletonFactory, create_singleton
from .can_mixin import CANMixin
from .decorators import async_method, command_handler

__all__ = [
    'SingletonFactory',
    'create_singleton',
    'CANMixin',
    'async_method',
    'command_handler',
]
