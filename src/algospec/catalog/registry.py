"""In-memory catalog registry: categories and cases.

Loads B0 then B1 then B2 then B3 then B4 modules via importlib. Missing modules
are soft-skipped (ModuleNotFoundError) so foundation lands before category packs.
"""

from __future__ import annotations

import importlib

from algospec.catalog.models import Case, Category

B0_MODULES = [
    "problem_contract",
    "process_machine",
    "invariant_progress",
    "resource_model",
    "select_and_trace",
]

B1_MODULES = [
    "array_string_adt",
    "linked_list",
    "stack_queue",
    "hashmap_set",
    "tree_struct",
    "heap_pq",
    "graph_struct",
    "trie_struct",
    "union_find_struct",
    "matrix_as_grid",
    "custom_ds",
]

B2_MODULES = [
    "two_pointers",
    "sliding_window",
    "fast_slow",
    "modified_binary_search",
    "inplace_ll",
    "merge_intervals",
    "k_way_merge",
    "cyclic_sort",
    "knowing_what_to_track",
    "bitwise",
    "top_k",
    "two_heaps",
    "matrix",
]

B3_MODULES = [
    "recursion_fundamentals",
    "tree_dfs",
    "tree_bfs",
    "graph_dfs_bfs",
    "backtracking",
    "topological_sort",
    "divide_conquer_recurse",
    "combinatorics_perms",
    "combinatorics_combs",
    "combinatorics_subsets",
    "combinatorics_partitions",
]

B4_MODULES = [
    "greedy",
    "dp",
    "graph_opt",
    "backtrack_to_dp",
    "reduction",
]

_CATEGORIES: dict[str, Category] = {}
_CASES: dict[str, Case] = {}


def _load_band(band: str, modules: list[str]) -> None:
    for name in modules:
        try:
            mod = importlib.import_module(f"algospec.catalog.{band}.{name}")
        except ModuleNotFoundError:
            continue
        cat: Category = mod.CATEGORY
        _CATEGORIES[cat.category_id] = cat
        for c in mod.CASES:
            _CASES[c.id] = c


def _load_all() -> None:
    _load_band("b0", B0_MODULES)
    _load_band("b1", B1_MODULES)
    _load_band("b2", B2_MODULES)
    _load_band("b3", B3_MODULES)
    _load_band("b4", B4_MODULES)


_load_all()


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
