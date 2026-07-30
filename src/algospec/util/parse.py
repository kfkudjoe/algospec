"""Shared input parsers for CLI kind builders and catalog helpers."""

from __future__ import annotations

import re


def parse_int_list(raw: str) -> list[int]:
    """Parse comma and/or whitespace separated integers."""
    parts = [p for p in re.split(r"[\s,]+", raw.strip()) if p]
    if not parts:
        raise ValueError("empty integer list")
    try:
        return [int(p) for p in parts]
    except ValueError as exc:
        raise ValueError(f"invalid integer list: {raw!r}") from exc


def parse_interval(raw: str) -> list[int]:
    """Parse one interval as two ints (comma/space), return [lo, hi]."""
    parts = parse_int_list(raw)
    if len(parts) != 2:
        raise ValueError(f"interval needs exactly 2 ints, got {raw!r}")
    return parts


def parse_intervals(raw: str) -> list[list[int]]:
    """Parse intervals separated by ``;`` (each interval is two ints)."""
    s = raw.strip()
    if not s:
        raise ValueError("empty intervals")
    chunks = [c.strip() for c in s.split(";") if c.strip()]
    if not chunks:
        raise ValueError("empty intervals")
    return [parse_interval(c) for c in chunks]


def parse_matrix(raw: str) -> list[list[int]]:
    """Parse matrix: rows separated by ``;``, cells by comma/space."""
    s = raw.strip()
    if not s:
        raise ValueError("empty matrix")
    rows = [r.strip() for r in s.split(";") if r.strip()]
    if not rows:
        raise ValueError("empty matrix")
    return [parse_int_list(r) for r in rows]


def parse_lists(raw: str) -> list[list[int]]:
    """Parse multiple integer streams separated by ``|``."""
    s = raw.strip()
    if not s:
        raise ValueError("empty lists")
    streams = [p.strip() for p in s.split("|") if p.strip()]
    if not streams:
        raise ValueError("empty lists")
    return [parse_int_list(p) for p in streams]
