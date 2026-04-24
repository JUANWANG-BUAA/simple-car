"""Shared sequence filename validation helpers for HTTP and WebSocket APIs."""

from pathlib import Path


def normalize_sequence_filename(
    raw_name: str,
    *,
    allow_auto_json_suffix: bool = False,
    enforce_seq_prefix: bool = False,
) -> str:
    """Validate and normalize a sequence filename.

    Rules:
    - must be a non-empty string
    - must be a plain filename (no directory components)
    - must end with ".json" unless auto-suffix is enabled
    - optional "seq_" prefix enforcement for save endpoint compatibility
    """

    if not isinstance(raw_name, str) or not raw_name.strip():
        raise ValueError("file must be a non-empty string")

    candidate = raw_name.strip()
    parsed = Path(candidate)
    if parsed.name != candidate:
        raise ValueError("file must be a plain filename without path separators")

    normalized = parsed.name
    if allow_auto_json_suffix and not normalized.lower().endswith(".json"):
        normalized = f"{normalized}.json"

    if not normalized.lower().endswith(".json"):
        raise ValueError("file must end with .json")

    if enforce_seq_prefix and "seq" not in normalized.lower():
        normalized = f"seq_{normalized}"

    return normalized
