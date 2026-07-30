"""B0 band structural tests: 5 categories · 25 cases · demos · multi-band totals."""

from __future__ import annotations

from algospec.catalog import get_case, list_cases, list_categories
from algospec.catalog.cli_kinds import KIND_SPECS

B0_CATEGORY_IDS = {
    "problem-contract",
    "process-machine",
    "invariant-progress",
    "resource-model",
    "select-and-trace",
}

# MVP4 smoke sample case ids (one per B0 category)
EMPTY_DOMAIN = "cat-madp-b0-empty-domain-refuse"
PHASE_SHELL = "cat-madp-b0-phase-shell-linear-scan"
PREFIX_MAX = "cat-madp-b0-prefix-max-invariant"
WORST_CASE = "cat-madp-b0-worst-case-honesty"
WRONG_FAMILY = "cat-madp-b0-wrong-family-detect"

B0_SAMPLE_IDS = {
    EMPTY_DOMAIN,
    PHASE_SHELL,
    PREFIX_MAX,
    WORST_CASE,
    WRONG_FAMILY,
}


def _b0_categories():
    return [c for c in list_categories() if c.band == "B0"]


def _b0_cases():
    return [c for c in list_cases() if c.band == "B0"]


def test_list_categories_b0_count_5():
    cats = _b0_categories()
    assert len(cats) == 5
    assert {c.category_id for c in cats} == B0_CATEGORY_IDS


def test_list_cases_b0_count_25():
    cases = _b0_cases()
    assert len(cases) == 25
    for case in cases:
        assert case.band == "B0"
        assert case.category_id in B0_CATEGORY_IDS


def test_multi_band_totals_40_200():
    """B0 (5×5) + B1 (11×5) + B2 (13×5) + B3 (11×5) = 40 categories · 200 cases."""
    assert len(list_categories()) == 40
    assert len(list_cases()) == 200


def test_every_b0_case_has_demo_trace_fn_and_known_kind():
    for case in _b0_cases():
        assert case.demo is not None, f"{case.id}: missing demo"
        assert case.trace_fn is not None, f"{case.id}: missing trace_fn"
        assert case.input_kind in KIND_SPECS, (
            f"{case.id}: unknown input_kind {case.input_kind!r}"
        )


def test_every_b0_case_demo_runs():
    for case in _b0_cases():
        result = case.demo()
        assert result is not None or result is False or result == 0 or result == []


def test_b0_sample_ids_present():
    ids = {c.id for c in _b0_cases()}
    assert B0_SAMPLE_IDS <= ids
    for cid in B0_SAMPLE_IDS:
        case = get_case(cid)
        assert case.band == "B0"
        assert case.trace_fn is not None
        assert case.demo is not None


def test_b0_sample_demos_and_traces():
    """Smoke fixtures used in scripts/smoke.sh stay green."""
    assert get_case(EMPTY_DOMAIN).demo() == 5
    r, ev = get_case(EMPTY_DOMAIN).trace_fn([3, 1, 4, 1, 5])
    assert r == 5 and ev

    assert get_case(PHASE_SHELL).demo() == 10
    r, ev = get_case(PHASE_SHELL).trace_fn([1, 2, 3, 4])
    assert r == 10 and ev

    assert get_case(PREFIX_MAX).demo() == [2, 5, 5, 8, 8]
    r, ev = get_case(PREFIX_MAX).trace_fn([2, 5, 1, 8, 4])
    assert r == [2, 5, 5, 8, 8] and ev

    assert get_case(WORST_CASE).demo() == 10
    r, ev = get_case(WORST_CASE).trace_fn(5)
    assert r == 5 and ev

    assert get_case(WRONG_FAMILY).demo() == "binary-search"
    r, ev = get_case(WRONG_FAMILY).trace_fn([1, 3, 2])
    assert r == "linear-scan" and ev
