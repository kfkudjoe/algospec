"""Catalog domain models: Case, Category, TraceEvent."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class TraceEvent:
    """One step of an algorithm execution trace."""

    step: int
    state: dict[str, Any]
    note: str = ""


@dataclass(frozen=True)
class Case:
    """A single pattern case with optional pure-Python demo and stepper."""

    id: str
    band: str
    kind: str
    category_id: str
    meta_ids: list[str]
    title: str
    problem: str
    steps: list[str]
    input_kind: str
    demo: Callable[..., Any] | None = None
    # Returns (algorithm_result, ordered events). Must match solver on same inputs.
    trace_fn: Callable[..., tuple[Any, list[TraceEvent]]] | None = None


@dataclass(frozen=True)
class Category:
    """A category hub listing case ids."""

    id: str
    band: str
    category_id: str
    title: str
    case_ids: list[str] = field(default_factory=list)
    summary: str = ""
