"""In-memory catalog registry: categories and cases."""

from __future__ import annotations

from algospec.catalog.models import Case, Category
from algospec.catalog.pilot.two_pointers import CASES as _PILOT_CASES
from algospec.catalog.pilot.two_pointers import CATEGORY as _PILOT_CATEGORY

_CATEGORIES: dict[str, Category] = {
    _PILOT_CATEGORY.category_id: _PILOT_CATEGORY,
}
_CASES: dict[str, Case] = {c.id: c for c in _PILOT_CASES}


def list_categories() -> list[Category]:
    """Return all registered categories (stable insertion order)."""
    return list(_CATEGORIES.values())


def get_category(category_id: str) -> Category:
    """Return category by category_id (e.g. ``two-pointers``).

    Raises:
        KeyError: if category_id is not registered.
    """
    try:
        return _CATEGORIES[category_id]
    except KeyError as exc:
        raise KeyError(f"unknown category_id: {category_id!r}") from exc


def list_cases(category_id: str | None = None) -> list[Case]:
    """List cases, optionally filtered by category_id."""
    if category_id is None:
        return list(_CASES.values())
    # Validate category exists
    cat = get_category(category_id)
    return [_CASES[cid] for cid in cat.case_ids if cid in _CASES]


def get_case(case_id: str) -> Case:
    """Return case by stable id.

    Raises:
        KeyError: if case_id is not registered.
    """
    try:
        return _CASES[case_id]
    except KeyError as exc:
        raise KeyError(f"unknown case_id: {case_id!r}") from exc
