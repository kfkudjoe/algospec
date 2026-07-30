"""Catalog pilot: two-pointers category + 5 cases + demos."""

from __future__ import annotations

import pytest

from algospec.catalog import get_case, get_category, list_cases, list_categories
from algospec.catalog.pilot.two_pointers import (
    closest_pair_sum,
    compact_keep,
    has_pair_sum,
    max_container_area,
    partition_pred,
)

PILOT_IDS = [
    "cat-madp-b2-opposite-ends-predicate-meet",
    "cat-madp-b2-sorted-pair-sum-shrink-bounds",
    "cat-madp-b2-same-direction-read-write-cursors",
    "cat-madp-b2-partition-swap-two-boundary",
    "cat-madp-b2-width-height-advance-cheaper-side",
]


def test_list_categories_has_two_pointers():
    cats = list_categories()
    assert len(cats) >= 1
    ids = {c.category_id for c in cats}
    assert "two-pointers" in ids


def test_get_category_two_pointers():
    cat = get_category("two-pointers")
    assert cat.id == "cat-index-madp-b2-two-pointers"
    assert cat.band == "B2"
    assert len(cat.case_ids) == 5


def test_list_cases_two_pointers_count():
    cases = list_cases("two-pointers")
    assert len(cases) == 5
    assert {c.id for c in cases} == set(PILOT_IDS)


def test_get_case_each_id():
    for cid in PILOT_IDS:
        case = get_case(cid)
        assert case.id == cid
        assert case.category_id == "two-pointers"
        assert case.band == "B2"
        assert case.meta_ids
        assert all(m.startswith("note-madp-meta-") for m in case.meta_ids)
        assert case.demo is not None


def test_get_case_missing():
    with pytest.raises(KeyError, match="unknown case_id"):
        get_case("cat-madp-b2-does-not-exist")


def test_get_category_missing():
    with pytest.raises(KeyError, match="unknown category_id"):
        get_category("no-such-category")


def test_demo_has_pair_sum_fixture():
    assert has_pair_sum([1, 2, 4, 7, 11], 9) is True
    assert has_pair_sum([1, 2, 3], 100) is False


def test_demo_max_container_area_fixture():
    assert max_container_area([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
    assert max_container_area([1, 1]) == 1


def test_demo_closest_and_compact():
    assert closest_pair_sum([1, 2, 4, 7, 11], 9) == 9
    buf = [0, 1, 0, 2, 0]
    n = compact_keep(buf, lambda x: x != 0)
    assert n == 2
    assert buf[:n] == [1, 2]


def test_demo_partition():
    xs = [3, 1, 4, 1, 5, 9, 2, 6]
    b = partition_pred(xs, lambda x: x % 2 == 0)
    assert b == 3
    assert all(x % 2 == 0 for x in xs[:b])


def test_case_demo_callables_run():
    for cid in PILOT_IDS:
        case = get_case(cid)
        result = case.demo()
        assert result is not None
