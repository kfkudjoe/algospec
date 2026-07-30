"""MVP1 stepper layer: TraceEvent + pilot case.trace_fn parity."""

from __future__ import annotations

import dataclasses

import pytest

from algospec.catalog import get_case
from algospec.catalog.models import TraceEvent
from algospec.catalog.pilot.two_pointers import (
    closest_pair_sum,
    compact_keep,
    has_pair_sum,
    max_container_area,
    partition_pred,
    trace_closest_pair_sum,
    trace_compact_keep,
    trace_has_pair_sum,
    trace_max_container_area,
    trace_partition_pred,
)

PILOT_IDS = [
    "cat-madp-b2-opposite-ends-predicate-meet",
    "cat-madp-b2-sorted-pair-sum-shrink-bounds",
    "cat-madp-b2-same-direction-read-write-cursors",
    "cat-madp-b2-partition-swap-two-boundary",
    "cat-madp-b2-width-height-advance-cheaper-side",
]

OPPOSITE_ENDS_KEYS = {"L", "R", "aL", "aR", "sum"}


def _assert_steps_monotonic(events: list[TraceEvent]) -> None:
    assert events, "events must be non-empty"
    steps = [e.step for e in events]
    assert steps == list(range(len(events))) or all(
        steps[i] < steps[i + 1] for i in range(len(steps) - 1)
    ), f"steps not monotonic 0..n-1 or strictly increasing: {steps}"


# ---------------------------------------------------------------------------
# TraceEvent model
# ---------------------------------------------------------------------------


def test_trace_event_fields_and_frozen():
    ev = TraceEvent(step=0, state={"L": 0}, note="init")
    assert ev.step == 0
    assert ev.state == {"L": 0}
    assert ev.note == "init"
    assert dataclasses.is_dataclass(ev)
    assert ev.__dataclass_params__.frozen is True  # type: ignore[attr-defined]
    with pytest.raises(dataclasses.FrozenInstanceError):
        ev.step = 1  # type: ignore[misc]
    with pytest.raises(dataclasses.FrozenInstanceError):
        ev.note = "x"  # type: ignore[misc]


def test_trace_event_note_default_empty():
    ev = TraceEvent(step=1, state={})
    assert ev.note == ""


# ---------------------------------------------------------------------------
# All pilot cases wired with trace_fn
# ---------------------------------------------------------------------------


def test_all_pilot_cases_have_trace_fn():
    for cid in PILOT_IDS:
        case = get_case(cid)
        assert case.trace_fn is not None, f"{cid} missing trace_fn"


def test_get_case_trace_fn_callable_all_five():
    """case.trace_fn via get_case works for all 5 pilot ids."""
    for cid in PILOT_IDS:
        case = get_case(cid)
        assert callable(case.trace_fn)
        # smoke: each returns (result, list[TraceEvent])
        if cid == "cat-madp-b2-opposite-ends-predicate-meet":
            result, events = case.trace_fn([1, 2, 4, 7, 11], 9)
            assert result is True
        elif cid == "cat-madp-b2-sorted-pair-sum-shrink-bounds":
            result, events = case.trace_fn([1, 2, 4, 7, 11], 10)
            assert result == 9
        elif cid == "cat-madp-b2-same-direction-read-write-cursors":
            result, events = case.trace_fn([1, 2, 3, 4, 5, 6], "even")
            assert result == 3
        elif cid == "cat-madp-b2-partition-swap-two-boundary":
            result, events = case.trace_fn([3, 1, 4, 1, 5, 9, 2, 6], "even")
            assert result == 3
        else:
            result, events = case.trace_fn([1, 8, 6, 2, 5, 4, 8, 3, 7])
            assert result == 49
        assert isinstance(events, list)
        assert all(isinstance(e, TraceEvent) for e in events)
        _assert_steps_monotonic(events)


# ---------------------------------------------------------------------------
# Parity: trace_* result == solver on same inputs
# ---------------------------------------------------------------------------


def test_parity_has_pair_sum():
    a_true = [1, 2, 4, 7, 11]
    result, events = trace_has_pair_sum(a_true, 9)
    assert result is True
    assert result == has_pair_sum(a_true, 9)
    _assert_steps_monotonic(events)
    for e in events:
        assert OPPOSITE_ENDS_KEYS <= set(e.state.keys())

    a_false = [1, 2, 4, 7, 11]
    result_f, events_f = trace_has_pair_sum(a_false, 100)
    assert result_f is False
    assert result_f == has_pair_sum(a_false, 100)
    _assert_steps_monotonic(events_f)


def test_parity_closest_pair_sum():
    a = [1, 2, 4, 7, 11]
    result, events = trace_closest_pair_sum(a, 10)
    assert result == 9
    assert result == closest_pair_sum(a, 10)
    _assert_steps_monotonic(events)
    for e in events:
        assert OPPOSITE_ENDS_KEYS <= set(e.state.keys())

    result_none, events_none = trace_closest_pair_sum([1], 10)
    assert result_none is None
    assert result_none == closest_pair_sum([1], 10)
    _assert_steps_monotonic(events_none)


def test_parity_compact_keep_even_no_mutate_caller():
    src = [1, 2, 3, 4, 5, 6]
    src_copy = list(src)
    result, events = trace_compact_keep(src, "even")
    assert result == 3
    assert src == src_copy, "trace must not mutate caller list"
    # solver mutates — compare on a fresh buffer
    buf = list(src)
    assert result == compact_keep(buf, lambda x: x % 2 == 0)
    _assert_steps_monotonic(events)


def test_parity_partition_even_no_mutate_caller():
    src = [3, 1, 4, 1, 5, 9, 2, 6]
    src_copy = list(src)
    result, events = trace_partition_pred(src, "even")
    assert result == 3
    assert src == src_copy, "trace must not mutate caller list"
    buf = list(src)
    assert result == partition_pred(buf, lambda x: x % 2 == 0)
    _assert_steps_monotonic(events)


def test_parity_max_container():
    h = [1, 8, 6, 2, 5, 4, 8, 3, 7]
    result, events = trace_max_container_area(h)
    assert result == 49
    assert result == max_container_area(h)
    _assert_steps_monotonic(events)

    result2, events2 = trace_max_container_area([1, 1])
    assert result2 == 1
    assert result2 == max_container_area([1, 1])
    _assert_steps_monotonic(events2)


# ---------------------------------------------------------------------------
# Opposite-ends state keys (explicit)
# ---------------------------------------------------------------------------


def test_opposite_ends_state_keys_has_pair():
    _, events = trace_has_pair_sum([1, 2, 4, 7, 11], 9)
    assert events
    for e in events:
        assert OPPOSITE_ENDS_KEYS <= set(e.state.keys()), e.state


def test_opposite_ends_state_keys_closest():
    _, events = trace_closest_pair_sum([1, 2, 4, 7, 11], 10)
    assert events
    for e in events:
        assert OPPOSITE_ENDS_KEYS <= set(e.state.keys()), e.state
