#!/usr/bin/env python3
from __future__ import annotations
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


def test_normalize_sequence_filename_rejects_empty_and_non_string() -> None:
    for bad in ("", "   ", None, 123):
        with pytest.raises(ValueError, match="non-empty"):
            normalize_sequence_filename(bad)  # type: ignore[arg-type]


def test_normalize_sequence_filename_auto_suffix_and_prefix_noops() -> None:
    # Already has .json -> suffix not appended; already contains "seq" -> no prefix
    assert (
        normalize_sequence_filename(
            "seq_demo.json",
            allow_auto_json_suffix=True,
            enforce_seq_prefix=True,
        )
        == "seq_demo.json"
    )
    # Non-json with auto suffix, no seq prefix enforcement
    assert normalize_sequence_filename("demo", allow_auto_json_suffix=True) == "demo.json"


def test_validate_rejects_root_not_an_object() -> None:
    with pytest.raises(ValueError, match="sequence must be an object"):
        validate_and_normalize_sequence_data(["not", "an", "object"])


def test_validate_rejects_timeline_not_an_array() -> None:
    for payload in ({"timeline": "oops"}, {}):
        with pytest.raises(ValueError, match="timeline must be an array"):
            validate_and_normalize_sequence_data(payload)


def test_validate_rejects_empty_timeline() -> None:
    with pytest.raises(ValueError, match="timeline must not be empty"):
        validate_and_normalize_sequence_data({"timeline": []})


def test_validate_rejects_negative_time() -> None:
    with pytest.raises(ValueError, match=r"time must be >= 0"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": -1,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    }
                ]
            }
        )


def test_validate_rejects_non_finite_time() -> None:
    with pytest.raises(ValueError, match=r"time must be a finite number"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": float("nan"),
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    }
                ]
            }
        )


def test_validate_rejects_nonzero_first_time() -> None:
    with pytest.raises(ValueError, match=r"timeline\[0\]\.time must be 0"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": 1,
                        "car": {"speed": 0, "direction": "forward", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    }
                ]
            }
        )


def test_validate_rejects_non_number_fields() -> None:
    base = {
        "car": {"speed": 0, "direction": "forward", "steering": 0},
        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
    }
    cases = [
        ({"time": "soon", **base}, r"time must be a number"),
        ({"time": 0, "car": {**base["car"], "speed": True}, "gimbal": base["gimbal"]}, r"car\.speed must be a number"),
        ({"time": 0, "car": {**base["car"], "steering": "left"}, "gimbal": base["gimbal"]}, r"car\.steering must be a number"),
        ({"time": 0, "car": base["car"], "gimbal": {**base["gimbal"], "yaw": "high"}}, r"gimbal\.yaw must be a number"),
        ({"time": 0, "car": base["car"], "gimbal": base["gimbal"], "lift": {"height": "up"}}, r"lift\.height must be a number"),
        ({"time": 0, "car": {**base["car"], "speed": float("nan")}, "gimbal": base["gimbal"]}, r"car\.speed must be a finite number"),
        ({"time": 0, "car": base["car"], "gimbal": {**base["gimbal"], "pitch": float("inf")}}, r"gimbal\.pitch must be a finite number"),
        ({"time": 0, "car": base["car"], "gimbal": base["gimbal"], "lift": {"height": float("nan")}}, r"lift\.height must be a finite number"),
    ]
    for payload, match in cases:
        with pytest.raises(ValueError, match=match):
            validate_and_normalize_sequence_data({"timeline": [payload]})


def test_validate_rejects_non_dict_sections() -> None:
    base = {
        "car": {"speed": 0, "direction": "forward", "steering": 0},
        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
    }
    cases = [
        ({"time": 0, "car": "car", "gimbal": base["gimbal"]}, r"timeline\[0\]\.car must be an object"),
        ({"time": 0, "car": base["car"], "gimbal": [0]}, r"timeline\[0\]\.gimbal must be an object"),
        ({"time": 0, "car": base["car"], "gimbal": base["gimbal"], "lift": "up"}, r"timeline\[0\]\.lift must be an object"),
        (["not", "a", "point"], r"timeline\[0\] must be an object"),
    ]
    for point, match in cases:
        with pytest.raises(ValueError, match=match):
            validate_and_normalize_sequence_data({"timeline": [point]})


def test_validate_rejects_invalid_car_direction() -> None:
    with pytest.raises(ValueError, match=r"car\.direction must be one of"):
        validate_and_normalize_sequence_data(
            {
                "timeline": [
                    {
                        "time": 0,
                        "car": {"speed": 0, "direction": "sideways", "steering": 0},
                        "gimbal": {"yaw": 0, "pitch": 0, "roll": 0},
                    }
                ]
            }
        )