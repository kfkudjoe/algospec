"""B3 band structural tests: 11 categories · 55 cases · demos · kinds.

Counts filter band=='B3' so multi-band totals do not break band asserts.
"""

from __future__ import annotations

from algospec.catalog import get_case, list_cases, list_categories
from algospec.catalog.cli_kinds import KIND_SPECS

B3_CATEGORY_IDS = {
    "recursion-fundamentals",
    "tree-dfs",
    "tree-bfs",
    "graph-dfs-bfs",
    "backtracking",
    "topological-sort",
    "divide-conquer-recurse",
    "combinatorics-perms",
    "combinatorics-combs",
    "combinatorics-subsets",
    "combinatorics-partitions",
}

# MVP6 smoke sample case ids (one per B3 category)
FACTORIAL = "cat-madp-b3-base-case-before-recurse-guard"
INORDER = "cat-madp-b3-inorder-bst-sorted-emit"
LEVEL_ORDER = "cat-madp-b3-level-order-list-queue-head"
ADJ_DFS = "cat-madp-b3-adj-dfs-visited-mark-enter"
BT_PERMS = "cat-madp-b3-choose-explore-unchoose-template"
KAHN = "cat-madp-b3-kahn-indegree-zero-queue"
MERGESORT = "cat-madp-b3-split-mid-conquer-merge-shell"
PERMS_COUNT = "cat-madp-b3-swap-fix-perms-backtrack"
COMBS = "cat-madp-b3-start-index-choose-k-recurse"
POWER_SET = "cat-madp-b3-include-exclude-power-set-dfs"
PART_COUNT = "cat-madp-b3-partition-count-only-no-list"

B3_SAMPLE_IDS = {
    FACTORIAL,
    INORDER,
    LEVEL_ORDER,
    ADJ_DFS,
    BT_PERMS,
    KAHN,
    MERGESORT,
    PERMS_COUNT,
    COMBS,
    POWER_SET,
    PART_COUNT,
}


def _b3_categories():
    return [c for c in list_categories() if c.band == "B3"]


def _b3_cases():
    return [c for c in list_cases() if c.band == "B3"]


def test_list_categories_b3_count_11():
    cats = _b3_categories()
    assert len(cats) == 11
    assert {c.category_id for c in cats} == B3_CATEGORY_IDS


def test_list_cases_b3_count_55():
    cases = _b3_cases()
    assert len(cases) == 55
    for case in cases:
        assert case.band == "B3"
        assert case.category_id in B3_CATEGORY_IDS


def test_every_b3_case_has_demo_trace_fn_and_known_kind():
    for case in _b3_cases():
        assert case.demo is not None, f"{case.id}: missing demo"
        assert case.trace_fn is not None, f"{case.id}: missing trace_fn"
        assert case.input_kind in KIND_SPECS, (
            f"{case.id}: unknown input_kind {case.input_kind!r}"
        )


def test_every_b3_case_demo_runs():
    for case in _b3_cases():
        result = case.demo()
        assert result is not None or result is False or result == 0 or result == []


def test_b3_sample_ids_present():
    ids = {c.id for c in _b3_cases()}
    assert B3_SAMPLE_IDS <= ids
    for cid in B3_SAMPLE_IDS:
        case = get_case(cid)
        assert case.band == "B3"
        assert case.trace_fn is not None
        assert case.demo is not None


def test_b3_sample_demos_and_traces():
    """Smoke fixtures used in scripts/smoke.sh stay green."""
    assert get_case(FACTORIAL).demo() == 120
    r, ev = get_case(FACTORIAL).trace_fn(5)
    assert r == 120 and ev

    assert get_case(INORDER).demo() == [1, 2, 3, 4, 6]
    r, ev = get_case(INORDER).trace_fn([5, 3, 7, 2, 4])
    assert r == [2, 3, 4, 5, 7] and ev

    assert get_case(LEVEL_ORDER).demo() == [4, 2, 6, 1, 3]
    r, ev = get_case(LEVEL_ORDER).trace_fn([5, 3, 7, 2, 4])
    assert r == [5, 3, 7, 2, 4] and ev

    assert get_case(ADJ_DFS).demo() == [0, 1, 2, 3]
    r, ev = get_case(ADJ_DFS).trace_fn([[0, 1], [1, 2]])
    assert r == [0, 1, 2] and ev

    assert get_case(BT_PERMS).demo() == 6
    r, ev = get_case(BT_PERMS).trace_fn([1, 2])
    assert r == 2 and ev

    assert get_case(KAHN).demo() == [0, 1, 2]
    r, ev = get_case(KAHN).trace_fn([[0, 1], [1, 2]])
    assert r == [0, 1, 2] and ev

    assert get_case(MERGESORT).demo() == [1, 2, 3]
    r, ev = get_case(MERGESORT).trace_fn([3, 1, 2])
    assert r == [1, 2, 3] and ev

    assert get_case(PERMS_COUNT).demo() == 6
    r, ev = get_case(PERMS_COUNT).trace_fn([1, 2])
    assert r == 2 and ev

    assert get_case(COMBS).demo() == 6
    r, ev = get_case(COMBS).trace_fn([1, 2, 3], 2)
    assert r == 3 and ev

    assert get_case(POWER_SET).demo() == [[1, 2], [1], [2], []]
    r, ev = get_case(POWER_SET).trace_fn([1, 2])
    assert r == [[1, 2], [1], [2], []] and ev

    assert get_case(PART_COUNT).demo() == 5
    r, ev = get_case(PART_COUNT).trace_fn(4)
    assert r == 5 and ev
