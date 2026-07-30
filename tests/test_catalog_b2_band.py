"""B2 band structural tests: 13 categories · 65 cases · demos · kinds.

Counts filter band=='B2' so multi-band totals (B0+B2) do not break MVP3 asserts.
"""

from __future__ import annotations

from algospec.catalog import get_case, list_cases, list_categories
from algospec.catalog.cli_kinds import KIND_SPECS

# Keep MVP2 two-pointers regression fixtures
OPPOSITE = "cat-madp-b2-opposite-ends-predicate-meet"
SORTED_PAIR = "cat-madp-b2-sorted-pair-sum-shrink-bounds"
SAME_DIR = "cat-madp-b2-same-direction-read-write-cursors"
PARTITION = "cat-madp-b2-partition-swap-two-boundary"
WIDTH_HEIGHT = "cat-madp-b2-width-height-advance-cheaper-side"

TWO_POINTERS_IDS = {
    OPPOSITE,
    SORTED_PAIR,
    SAME_DIR,
    PARTITION,
    WIDTH_HEIGHT,
}


def _b2_categories():
    return [c for c in list_categories() if c.band == "B2"]


def _b2_cases():
    return [c for c in list_cases() if c.band == "B2"]


def test_list_categories_count_13():
    cats = _b2_categories()
    assert len(cats) == 13


def test_list_cases_count_65():
    cases = _b2_cases()
    assert len(cases) == 65


def test_every_case_has_demo_trace_fn_and_known_kind():
    for case in _b2_cases():
        assert case.demo is not None, f"{case.id}: missing demo"
        assert case.trace_fn is not None, f"{case.id}: missing trace_fn"
        assert case.input_kind in KIND_SPECS, (
            f"{case.id}: unknown input_kind {case.input_kind!r}"
        )


def test_every_case_demo_runs():
    for case in _b2_cases():
        result = case.demo()
        assert result is not None or result is False or result == 0 or result == []


def test_two_pointers_regression_ids_present():
    ids = {c.id for c in list_cases("two-pointers")}
    assert ids == TWO_POINTERS_IDS
    for cid in TWO_POINTERS_IDS:
        case = get_case(cid)
        assert case.category_id == "two-pointers"
        assert case.trace_fn is not None
        assert case.demo is not None


def test_two_pointers_demo_pair_sum_still_true():
    """MVP1/MVP2 opposite-ends fixture remains green."""
    case = get_case(OPPOSITE)
    assert case.demo() is True
    result, events = case.trace_fn([1, 2, 4, 7, 11], 9)
    assert result is True
    assert events
