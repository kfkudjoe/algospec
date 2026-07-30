"""Render algorithm step traces as fixed-shape stdout text."""

from __future__ import annotations

from typing import Any

from algospec.catalog.models import TraceEvent


def _fmt_cell(value: Any) -> str:
    if value is None:
        return "-"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        return "[" + ",".join(_fmt_cell(v) for v in value) + "]"
    return str(value)


def _column_keys(events: list[TraceEvent]) -> list[str]:
    """State keys in first-seen order across events."""
    keys: list[str] = []
    seen: set[str] = set()
    for ev in events:
        for k in ev.state:
            if k not in seen:
                seen.add(k)
                keys.append(k)
    return keys


def render_trace(
    case_id: str,
    input_line: str,
    result: Any,
    events: list[TraceEvent],
) -> str:
    """Format a full TRACE block for stdout.

    Shape always includes markers ``TRACE case=``, ``result``, ``TRACE end``.
    """
    cols = _column_keys(events)
    headers = ["step", *cols, "note"]

    rows: list[list[str]] = []
    for ev in events:
        row = [
            str(ev.step),
            *[_fmt_cell(ev.state.get(k)) for k in cols],
            ev.note or "",
        ]
        rows.append(row)

    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            if len(cell) > widths[i]:
                widths[i] = len(cell)

    def fmt_row(cells: list[str]) -> str:
        parts: list[str] = []
        for i, cell in enumerate(cells):
            # Right-align step; left-align everything else.
            if i == 0:
                parts.append(cell.rjust(widths[i]))
            else:
                parts.append(cell.ljust(widths[i]))
        return "  ".join(parts)

    lines: list[str] = [
        f"TRACE case={case_id}",
        input_line,
        fmt_row(headers),
    ]
    lines.extend(fmt_row(r) for r in rows)
    lines.append(f"result {_fmt_cell(result)}")
    lines.append("TRACE end")
    return "\n".join(lines) + "\n"
