"""B4 band structural tests: 5 categories · 25 cases · demos · kinds.

Counts filter band=='B4' so multi-band totals do not break band asserts.
Walls are skipped (none registered).
"""

from __future__ import annotations

from algospec.catalog import get_case, list_cases, list_categories
from algospec.catalog.cli_kinds import KIND_SPECS

B4_CATEGORY_IDS = {
    "greedy",
    "dp",
    "graph-opt",
    "backtrack-to-dp",
    "reduction",
}

# MVP7 smoke sample case ids (one per B4 core category)
EARLIEST_FINISH = "cat-madp-b4-earliest-finish-leaves-max-room"
UNIQUE_PATHS = "cat-madp-b4-memo-top-down-dict-key"
KRUSKAL = "cat-madp-b4-mst-kruskal-sort-union-by-size"
FIB_MEMO = "cat-madp-b4-bare-bt-to-memoized-return"
PAIR_SUM = "cat-madp-b4-instance-encode-decode-pair"

B4_SAMPLE_IDS = {
    EARLIEST_FINISH,
    UNIQUE_PATHS,
    KRUSKAL,
    FIB_MEMO,
    PAIR_SUM,
}

CLASSIC_INTERVALS = [
    [1, 4],
    [3, 5],
    [0, 6],
    [5, 7],
    [3, 9],
    [5, 9],
    [6, 10],
    [8, 11],
    [8, 12],
    [2, 14],
    [12, 16],
]

KRUSKAL_EDGES = [[0, 1, 1], [1, 2, 2], [0, 2, 3], [0, 3, 4], [2, 3, 5]]


def _b4_categories():
    return [c for c in list_categories() if c.band == "B4"]


def _b4_cases():
    return [c for c in list_cases() if c.band == "B4"]


def test_list_categories_b4_count_5():
    cats = _b4_categories()
    assert len(cats) == 5
    assert {c.category_id for c in cats} == B4_CATEGORY_IDS


def test_list_cases_b4_count_25():
    cases = _b4_cases()
    assert len(cases) == 25
    for case in cases:
        assert case.band == "B4"
        assert case.category_id in B4_CATEGORY_IDS


def test_no_wall_categories_registered():
    """B4 walls (wall-*) are skipped — none registered."""
    wall_ids = {c.category_id for c in list_categories() if "wall" in c.category_id}
    assert wall_ids == set()


def test_every_b4_case_has_demo_trace_fn_and_known_kind():
    for case in _b4_cases():
        assert case.demo is not None, f"{case.id}: missing demo"
        assert case.trace_fn is not None, f"{case.id}: missing trace_fn"
        assert case.input_kind in KIND_SPECS, (
            f"{case.id}: unknown input_kind {case.input_kind!r}"
        )


def test_every_b4_case_demo_runs():
    for case in _b4_cases():
        result = case.demo()
        assert result is not None or result is False or result == 0 or result == []


def test_b4_sample_ids_present():
    ids = {c.id for c in _b4_cases()}
    assert B4_SAMPLE_IDS <= ids
    for cid in B4_SAMPLE_IDS:
        case = get_case(cid)
        assert case.band == "B4"
        assert case.trace_fn is not None
        assert case.demo is not None


def test_b4_sample_demos_and_traces():
    """Smoke fixtures used in scripts/smoke.sh stay green."""
    assert get_case(EARLIEST_FINISH).demo() == 4
    r, ev = get_case(EARLIEST_FINISH).trace_fn(CLASSIC_INTERVALS)
    assert r == 4 and ev

    assert get_case(UNIQUE_PATHS).demo() == 28
    r, ev = get_case(UNIQUE_PATHS).trace_fn(3, 2)
    assert r == 3 and ev

    assert get_case(KRUSKAL).demo() == 7
    r, ev = get_case(KRUSKAL).trace_fn(KRUSKAL_EDGES)
    assert r == 7 and ev

    assert get_case(FIB_MEMO).demo() == 55
    r, ev = get_case(FIB_MEMO).trace_fn(10)
    assert r == 55 and ev

    assert get_case(PAIR_SUM).demo() is True
    r, ev = get_case(PAIR_SUM).trace_fn([3, 1, 4, 1, 5], 9)
    assert r is True and ev
