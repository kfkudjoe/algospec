"""Oracle compare helpers for drilldeck assert.

Canonical forms:
  bool → true/false
  None → none
  int → decimal str
  float → format(x, ".10g")
  str → the string itself (no quotes) for simple tokens
  list → "[" + ", ".join(canon(el)) + "]"  (recursive; nested lists OK)

True is not equal to 1 (canon strings differ).
"""

from __future__ import annotations

import re
from typing import Any

_BARE_STR = re.compile(r"^[A-Za-z0-9_\-]+$")


def _parse_atom(s: str) -> Any:
    """Parse a non-list expected token (none/bool/int/float/str)."""
    low = s.lower()
    if low in ("none", "null"):
        return None
    if s in ("true", "True"):
        return True
    if s in ("false", "False"):
        return False
    try:
        return int(s, 10)
    except ValueError:
        pass
    # Float only when token looks numeric (digit/sign lead); bare words like
    # "linear-scan" contain letter e but are not floats.
    if any(c in s for c in (".", "e", "E")) and s[0] in "0123456789+-.":
        try:
            return float(s)
        except ValueError:
            pass
    if _BARE_STR.fullmatch(s):
        return s
    raise ValueError(f"invalid expected value: {s!r}")


def _parse_list_body(s: str, i: int) -> tuple[list[Any], int]:
    """Parse list body starting at index i (just after '['). Returns (list, next_i)."""
    items: list[Any] = []
    n = len(s)
    while i < n:
        while i < n and s[i] in " \t\n\r,":
            i += 1
        if i >= n:
            raise ValueError("unclosed list in expected value")
        if s[i] == "]":
            return items, i + 1
        if s[i] == "[":
            inner, i = _parse_list_body(s, i + 1)
            items.append(inner)
            continue
        # token until comma or ]
        start = i
        while i < n and s[i] not in ",]":
            i += 1
        token = s[start:i].strip()
        if not token:
            raise ValueError("empty token in expected list")
        items.append(_parse_atom(token))
    raise ValueError("unclosed list in expected value")


def parse_expected(raw: str) -> Any:
    """Parse expected oracle value from CLI string.

    Order after strip:
    1. none/null (case-insensitive) → None
    2. true/false/True/False only → bool
    3. base-10 integer → int
    4. float if raw has ``.`` or ``e``/``E`` (after int fails)
    5. list form starting with ``[`` (recursive; atoms may be bare str)
    6. bare ``[A-Za-z0-9_\\-]+`` → str
    7. else ValueError
    """
    s = raw.strip()
    if not s:
        raise ValueError(f"invalid expected value: {raw!r}")
    if s[0] == "[":
        if s[-1] != "]":
            raise ValueError(f"invalid expected list: {raw!r}")
        items, end = _parse_list_body(s, 1)
        if end != len(s):
            raise ValueError(f"invalid expected list: {raw!r}")
        return items
    return _parse_atom(s)


def canon(value: Any) -> str:
    """Canonical display/compare form for oracle values."""
    if value is True:
        return "true"
    if value is False:
        return "false"
    if value is None:
        return "none"
    if isinstance(value, float):
        return format(value, ".10g")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "[" + ", ".join(canon(x) for x in value) + "]"
    raise TypeError(f"unsupported oracle type: {type(value).__name__}")


def equal(actual: Any, expected: Any) -> bool:
    """Strict equality via canon strings (True != 1)."""
    return canon(actual) == canon(expected)
