"""Catalog domain models: Case and Category."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Case:
    """A single pattern case with optional pure-Python demo."""

    id: str
    band: str
    kind: str
    category_id: str
    meta_ids: list[str]
    title: str
    problem: str
    steps: list[str]
    demo: Callable[..., Any] | None = None


@dataclass(frozen=True)
class Category:
    """A category hub listing case ids."""

    id: str
    band: str
    category_id: str
    title: str
    case_ids: list[str] = field(default_factory=list)
    summary: str = ""
