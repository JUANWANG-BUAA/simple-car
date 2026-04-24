#!/usr/bin/env python3
"""Unit tests for shared sequence filename validation."""

import pytest

from web_backend.app.services.sequence_validation import normalize_sequence_filename


def test_normalize_sequence_filename_accepts_plain_json_name():
    assert normalize_sequence_filename("seq_demo.json") == "seq_demo.json"


def test_normalize_sequence_filename_rejects_path_component():
    with pytest.raises(ValueError, match="plain filename"):
        normalize_sequence_filename("../seq_demo.json")


def test_normalize_sequence_filename_rejects_non_json_suffix():
    with pytest.raises(ValueError, match=r"end with \.json"):
        normalize_sequence_filename("seq_demo")


def test_normalize_sequence_filename_save_mode_auto_suffix_and_seq_prefix():
    assert (
        normalize_sequence_filename(
            "landing",
            allow_auto_json_suffix=True,
            enforce_seq_prefix=True,
        )
        == "seq_landing.json"
    )
