#!/usr/bin/env python3
"""
Shared contract definitions for the local sensor bridge HTTP API.
"""

from typing import Dict


class BridgeEndpoints:
    HEALTH = "/health"
    STATUS = "/status"
    START = "/start"
    STOP = "/stop"
    RECORD = "/record"
    STOP_RECORD = "/stop_record"
    REPLAY = "/replay"
    STOP_REPLAY = "/stop_replay"
    KILL_ALL = "/kill_all"
    RECORDING_FOLDERS = "/recordings/folders"
    RECORDING_FOLDER = "/recordings/folder"


def ok_response(**extra) -> Dict[str, object]:
    payload = {"ok": True}
    payload.update(extra)
    return payload


def command_response(success: bool, message: str = "", **extra) -> Dict[str, object]:
    payload = {"success": success, "message": message}
    payload.update(extra)
    return payload
