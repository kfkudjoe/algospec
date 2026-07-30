"""Oracle compare helpers for drilldeck assert (MVP2).

Canonical forms: bool → true/false, None → none, int → decimal str.
True is not equal to 1 (canon strings differ).
"""

from __future__ import annotations


def parse_expected(raw: str) -> bool | int | None:
    """Parse expected oracle value from CLI string.

    Order after strip:
    1. none/null (case-insensitive) → None
    2. true/false/True/False only → bool
    3. base-10 integer → int
    4. else ValueError
    """
    s = raw.strip()
    low = s.lower()
    if low in ("none", "null"):
        return None
    if s in ("true", "True"):
        return True
    if s in ("false", "False"):
        return False
    try:
        return int(s, 10)
    except ValueError as exc:
        raise ValueError(f"invalid expected value: {raw!r}") from exc


def canon(value: bool | int | None) -> str:
    """Canonical display/compare form for oracle values."""
    if value is True:
        return "true"
    if value is False:
        return "false"
    if value is None:
        return "none"
    if isinstance(value, int):
        return str(value)
    raise TypeError(f"unsupported oracle type: {type(value).__name__}")


def equal(actual: bool | int | None, expected: bool | int | None) -> bool:
    """Strict equality via canon strings (True != 1)."""
    return canon(actual) == canon(expected)
