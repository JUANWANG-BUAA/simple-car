#!/usr/bin/env python3
from __future__ import annotations
from typing import Any
"""Unit tests for shared sequence filename validation."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from web_backend.app.services.sequence_validation import (
    normalize_sequence_filename,
    validate_and_normalize_sequence_data,
)


def test_normalize_sequence_filename_accepts_plain_json_name() -> None:
    assert normalize_sequence_filename("seq_demo.json") == "seq_demo.json"


def test_normalize_sequence_filename_rejects_path_component() -> None:
    with pytest.raises(ValueError, match="plain filename"):
        normalize_sequence_filename("../seq_demo.json")


def test_normalize_sequence_filename_rejects_non_json_suffix() -> None:
    with pytest.raises(ValueError, match=r"end with \.json"):
        normalize_sequence_filename("seq_demo")


def test_normalize_sequence_filename_save_mode_auto_suffix_and_seq_prefix() -> None:
    assert (
        normalize_sequence_filename(
            "landing",
            allow_auto_json_suffix=True,
            enforce_seq_prefix=True,
        )
        == "seq_landing.json"
    )


def test_validate_and_normalize_sequence_data_accepts_legacy_gimbal_height() -> None:
    timeline = validate_and_normalize_sequence_data(
        {
            "timeline": [
                {
                    "time": 0,
                    "car": {"speed": 0, "direction": "forward", "steering": 0},
                    "gimbal": {"yaw": 0, "pitch": 0, "roll": 0, "height": 10},
                },
                {
                    "time": 1,
                    "car": {"speed": 0.2, "direction": "forward", "steering": 1},
                    "gimbal": {"yaw": 1, "pitch": 2, "roll": 3},
                    "lift": {"height": 20},
                },
            ]
        }
    )
    assert timeline[0]["height"] == 10
    assert timeline[1]["height"] == 20


def test_validate_and_normalize_sequence_data_rejects_non_monotonic_time() -> None:
    with pytest.raises(ValueError, match="monotonic"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": 0,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    },
                    {
                        "time": 1,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    },
                    {
                        "time": 0.5,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    },
                ]
            }
        )


def test_validate_and_normalize_sequence_data_rejects_out_of_range_values() -> None:
    with pytest.raises(ValueError, match=r"car\.speed"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": 0,
                        "car": {"speed": 3, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    }
                ]
            }
        )

    with pytest.raises(ValueError, match=r"gimbal\.yaw"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": 0,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 45, "pitch": 0, "roll": 0},
                    }
                ]
            }
        )