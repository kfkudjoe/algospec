"""B1 band structural tests: 11 categories · 55 cases · demos · kinds.

Counts filter band=='B1' so multi-band totals do not break band asserts.
"""

from __future__ import annotations

from algospec.catalog import get_case, list_cases, list_categories
from algospec.catalog.cli_kinds import KIND_SPECS

B1_CATEGORY_IDS = {
    "array-string-adt",
    "linked-list",
    "stack-queue",
    "hashmap-set",
    "tree-struct",
    "heap-pq",
    "graph-struct",
    "trie-struct",
    "union-find-struct",
    "matrix-as-grid",
    "custom-ds",
}

# MVP5 smoke sample case ids (one per B1 category)
INDEX_SCAN = "cat-madp-b1-index-scan-empty-unit"
REVERSE_LL = "cat-madp-b1-reverse-singly-three-ptr"
LIFO_FIFO = "cat-madp-b1-lifo-fifo-order-oracle"
SET_AS_MAP = "cat-madp-b1-set-as-map-true"
BST_SHAPE = "cat-madp-b1-bst-search-insert-shape"
SIFT_DOWN = "cat-madp-b1-sift-down-extract-min"
ADJ_LIST = "cat-madp-b1-adj-list-undirected-add-edge"
TRIE_INSERT = "cat-madp-b1-insert-path-end-flag"
MAKE_SET = "cat-madp-b1-make-set-find-naive"
ROW_MAJOR = "cat-madp-b1-row-major-flat-index"
DUAL_WRITE = "cat-madp-b1-dual-write-mutator-template"

B1_SAMPLE_IDS = {
    INDEX_SCAN,
    REVERSE_LL,
    LIFO_FIFO,
    SET_AS_MAP,
    BST_SHAPE,
    SIFT_DOWN,
    ADJ_LIST,
    TRIE_INSERT,
    MAKE_SET,
    ROW_MAJOR,
    DUAL_WRITE,
}


def _b1_categories():
    return [c for c in list_categories() if c.band == "B1"]


def _b1_cases():
    return [c for c in list_cases() if c.band == "B1"]


def test_list_categories_b1_count_11():
    cats = _b1_categories()
    assert len(cats) == 11
    assert {c.category_id for c in cats} == B1_CATEGORY_IDS


def test_list_cases_b1_count_55():
    cases = _b1_cases()
    assert len(cases) == 55
    for case in cases:
        assert case.band == "B1"
        assert case.category_id in B1_CATEGORY_IDS


def test_every_b1_case_has_demo_trace_fn_and_known_kind():
    for case in _b1_cases():
        assert case.demo is not None, f"{case.id}: missing demo"
        assert case.trace_fn is not None, f"{case.id}: missing trace_fn"
        assert case.input_kind in KIND_SPECS, (
            f"{case.id}: unknown input_kind {case.input_kind!r}"
        )


def test_every_b1_case_demo_runs():
    for case in _b1_cases():
        result = case.demo()
        assert result is not None or result is False or result == 0 or result == []


def test_b1_sample_ids_present():
    ids = {c.id for c in _b1_cases()}
    assert B1_SAMPLE_IDS <= ids
    for cid in B1_SAMPLE_IDS:
        case = get_case(cid)
        assert case.band == "B1"
        assert case.trace_fn is not None
        assert case.demo is not None


def test_b1_sample_demos_and_traces():
    """Smoke fixtures used in scripts/smoke.sh stay green."""
    assert get_case(INDEX_SCAN).demo() == 8
    r, ev = get_case(INDEX_SCAN).trace_fn([3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8])
    assert r == 9 and ev

    assert get_case(REVERSE_LL).demo() == [4, 3, 2, 1]
    r, ev = get_case(REVERSE_LL).trace_fn([1, 2, 3, 4])
    assert r == [4, 3, 2, 1] and ev

    assert get_case(LIFO_FIFO).demo() == [4, 3, 2, 1]
    r, ev = get_case(LIFO_FIFO).trace_fn([1, 2, 3, 4])
    assert r == [4, 3, 2, 1] and ev

    assert get_case(SET_AS_MAP).demo() == 2
    r, ev = get_case(SET_AS_MAP).trace_fn([1, 2, 1, 3])
    assert r == 3 and ev

    assert get_case(BST_SHAPE).demo() == [2, 3, 4, 5, 5, 7]
    r, ev = get_case(BST_SHAPE).trace_fn([5, 3, 7, 2, 4])
    assert r == [2, 3, 4, 5, 7] and ev

    assert get_case(SIFT_DOWN).demo() == [0, 1, 2, 3, 4, 8]
    r, ev = get_case(SIFT_DOWN).trace_fn([3, 1, 2])
    assert r == [1, 2, 3] and ev

    assert get_case(ADJ_LIST).demo() == 2
    r, ev = get_case(ADJ_LIST).trace_fn([[0, 1], [1, 2]])
    assert r == 2 and ev

    assert get_case(TRIE_INSERT).demo() == 3
    r, ev = get_case(TRIE_INSERT).trace_fn(["apple", "app"])
    assert r == 2 and ev

    assert get_case(MAKE_SET).demo() == 4
    r, ev = get_case(MAKE_SET).trace_fn(5)
    assert r == 4 and ev

    assert get_case(ROW_MAJOR).demo() == [1, 2, 3, 4, 5, 6]
    r, ev = get_case(ROW_MAJOR).trace_fn([[1, 2, 3], [4, 5, 6]])
    assert r == [1, 2, 3, 4, 5, 6] and ev

    assert get_case(DUAL_WRITE).demo() == 2
    r, ev = get_case(DUAL_WRITE).trace_fn([3, 5, 2, 7])
    assert r == 2 and ev
