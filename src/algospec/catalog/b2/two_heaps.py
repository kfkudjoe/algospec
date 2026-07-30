"""Two-heaps B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/two-heaps/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Uses hand-rolled MinHeap/MaxHeap from algospec.util.heap.
"""

from __future__ import annotations

from typing import Any

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.heap import MaxHeap, MinHeap

# ---------------------------------------------------------------------------
# Dual-heap helpers + MedianStream + LazyMinHeap
# ---------------------------------------------------------------------------


def rebalance(lo: MaxHeap, hi: MinHeap) -> None:
    """Enforce |len(lo)-len(hi)| <= 1 with lo allowed one extra."""
    if len(lo) > len(hi) + 1:
        hi.push(lo.pop())
    elif len(hi) > len(lo):
        lo.push(hi.pop())


def sizes_ok(lo: MaxHeap, hi: MinHeap) -> bool:
    return abs(len(lo) - len(hi)) <= 1 and len(lo) >= len(hi)


def order_split_ok(lo: MaxHeap, hi: MinHeap) -> bool:
    """Every lower value <= every upper — checked via roots after rebalance."""
    if not lo or not hi:
        return True
    return lo.peek() <= hi.peek()


class MedianStream:
    """Lower max-heap + upper min-heap; lower holds the extra on odd count."""

    def __init__(self) -> None:
        self.lo = MaxHeap()
        self.hi = MinHeap()

    def add(self, x: int) -> None:
        if not self.lo or x <= self.lo.peek():
            self.lo.push(x)
        else:
            self.hi.push(x)
        rebalance(self.lo, self.hi)

    def median(self) -> float:
        if not self.lo:
            raise ValueError("empty")
        if len(self.lo) > len(self.hi):
            return float(self.lo.peek())
        return (self.lo.peek() + self.hi.peek()) / 2.0


class LazyMinHeap:
    """Min-heap of (value, id) with lazy stale skip on extract/peek."""

    def __init__(self) -> None:
        self._h = MinHeap()
        self.alive: set[int] = set()

    def __len__(self) -> int:
        return len(self.alive)

    def push(self, value: int, id_: int) -> None:
        self._h.push((value, id_))
        self.alive.add(id_)

    def _skip_stale(self) -> None:
        while self._h and self._h.peek()[1] not in self.alive:
            self._h.pop()

    def invalidate(self, id_: int) -> None:
        self.alive.discard(id_)

    def peek(self) -> int:
        self._skip_stale()
        if not self._h:
            raise IndexError("empty")
        return self._h.peek()[0]

    def pop(self) -> int:
        self._skip_stale()
        if not self._h:
            raise IndexError("empty")
        value, id_ = self._h.pop()
        self.alive.discard(id_)
        return value


# ---------------------------------------------------------------------------
# Pure solvers (array_only input_kind)
# ---------------------------------------------------------------------------


def median_of_pair_setup(values: list[int]) -> float:
    """Insert all into lo(max)/hi(min); return median. lo holds extra on odd."""
    ms = MedianStream()
    for x in values:
        ms.add(x)
    return ms.median()


def rebalance_demo(a: list[int]) -> bool:
    """Insert each element; True iff sizes_ok after every insert+rebalance."""
    lo, hi = MaxHeap(), MinHeap()
    all_ok = True
    for x in a:
        if not lo or x <= lo.peek():
            lo.push(x)
        else:
            hi.push(x)
        rebalance(lo, hi)
        if not sizes_ok(lo, hi):
            all_ok = False
    return all_ok


def running_medians(a: list[int]) -> list[float]:
    """Median after each insert into the dual-heap stream."""
    ms = MedianStream()
    out: list[float] = []
    for x in a:
        ms.add(x)
        out.append(ms.median())
    return out


def order_split_demo(a: list[int]) -> bool:
    """True iff lower-root ≤ upper-root after every insert+rebalance."""
    lo, hi = MaxHeap(), MinHeap()
    all_ok = True
    for x in a:
        if not lo or x <= lo.peek():
            lo.push(x)
        else:
            hi.push(x)
        rebalance(lo, hi)
        if not order_split_ok(lo, hi):
            all_ok = False
    return all_ok


def lazy_stale_demo(a: list[int]) -> list[int]:
    """Push a with sequential ids; invalidate middle id; return pop sequence."""
    h = LazyMinHeap()
    for i, x in enumerate(a):
        h.push(x, i)
    if a:
        h.invalidate(len(a) // 2)
    out: list[int] = []
    while len(h):
        out.append(h.pop())
    return out


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_median_of_pair_setup(
    a: list[int],
) -> tuple[float, list[TraceEvent]]:
    events: list[TraceEvent] = []
    ms = MedianStream()
    step = 0
    events.append(
        TraceEvent(
            step,
            {"x": None, "len_lo": 0, "len_hi": 0, "median": None},
            "init",
        )
    )
    for x in a:
        ms.add(x)
        med = ms.median()
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "len_lo": len(ms.lo),
                    "len_hi": len(ms.hi),
                    "lo_peek": ms.lo.peek() if ms.lo else None,
                    "hi_peek": ms.hi.peek() if ms.hi else None,
                    "median": med,
                },
                "insert+rebalance",
            )
        )
    return ms.median(), events


def trace_rebalance_demo(a: list[int]) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    lo, hi = MaxHeap(), MinHeap()
    all_ok = True
    step = 0
    events.append(
        TraceEvent(
            step,
            {"x": None, "len_lo": 0, "len_hi": 0, "sizes_ok": True},
            "init",
        )
    )
    for x in a:
        if not lo or x <= lo.peek():
            lo.push(x)
            note = "route lo"
        else:
            hi.push(x)
            note = "route hi"
        rebalance(lo, hi)
        ok = sizes_ok(lo, hi)
        if not ok:
            all_ok = False
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "len_lo": len(lo),
                    "len_hi": len(hi),
                    "sizes_ok": ok,
                },
                f"{note} · rebalance",
            )
        )
    return all_ok, events


def trace_running_medians(
    a: list[int],
) -> tuple[list[float], list[TraceEvent]]:
    events: list[TraceEvent] = []
    ms = MedianStream()
    out: list[float] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"x": None, "median": None, "running": []},
            "init",
        )
    )
    for x in a:
        ms.add(x)
        med = ms.median()
        out.append(med)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "len_lo": len(ms.lo),
                    "len_hi": len(ms.hi),
                    "median": med,
                    "running": list(out),
                },
                "insert · median",
            )
        )
    return out, events


def trace_order_split_demo(a: list[int]) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    lo, hi = MaxHeap(), MinHeap()
    all_ok = True
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "x": None,
                "lo_peek": None,
                "hi_peek": None,
                "order_ok": True,
            },
            "init",
        )
    )
    for x in a:
        if not lo or x <= lo.peek():
            lo.push(x)
            note = "route lo"
        else:
            hi.push(x)
            note = "route hi"
        rebalance(lo, hi)
        ok = order_split_ok(lo, hi)
        if not ok:
            all_ok = False
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "len_lo": len(lo),
                    "len_hi": len(hi),
                    "lo_peek": lo.peek() if lo else None,
                    "hi_peek": hi.peek() if hi else None,
                    "order_ok": ok,
                },
                f"{note} · rebalance · check roots",
            )
        )
    return all_ok, events


def trace_lazy_stale_demo(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    h = LazyMinHeap()
    step = 0
    events.append(
        TraceEvent(step, {"op": "init", "value": None, "id": None, "out": []}, "init")
    )
    for i, x in enumerate(a):
        h.push(x, i)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "op": "push",
                    "value": x,
                    "id": i,
                    "alive": sorted(h.alive),
                    "out": [],
                },
                "push (value,id)",
            )
        )
    mid: int | None = None
    if a:
        mid = len(a) // 2
        h.invalidate(mid)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "op": "invalidate",
                    "value": a[mid],
                    "id": mid,
                    "alive": sorted(h.alive),
                    "out": [],
                },
                "mark middle stale",
            )
        )
    out: list[int] = []
    while len(h):
        v = h.pop()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "op": "pop",
                    "value": v,
                    "id": None,
                    "alive": sorted(h.alive),
                    "out": list(out),
                },
                "pop live root (skip stale)",
            )
        )
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_median_of_pair_setup() -> float:
    result = median_of_pair_setup([1, 2, 3])
    assert result == 2.0
    assert median_of_pair_setup([1, 2, 3, 4]) == 2.5
    assert median_of_pair_setup([5]) == 5.0
    return result


def demo_rebalance_demo() -> bool:
    result = rebalance_demo([1, 2, 3, 4])
    assert result is True
    assert rebalance_demo([5, 15, 1, 3]) is True
    return result


def demo_running_medians() -> list[float]:
    result = running_medians([5, 15, 1, 3])
    assert result == [5.0, 10.0, 5.0, 4.0]
    return result


def demo_order_split_demo() -> bool:
    result = order_split_demo([4, 1, 7, 3, 9, 2, 6])
    assert result is True
    # full extract check on same fixture
    lo, hi = MaxHeap(), MinHeap()
    for x in [4, 1, 7, 3, 9, 2, 6]:
        if not lo or x <= lo.peek():
            lo.push(x)
        else:
            hi.push(x)
        rebalance(lo, hi)
    lower_vals: list[int] = []
    while lo:
        lower_vals.append(lo.pop())
    upper_vals: list[int] = []
    while hi:
        upper_vals.append(hi.pop())
    assert max(lower_vals) <= min(upper_vals)
    assert abs(len(lower_vals) - len(upper_vals)) <= 1
    return result


def demo_lazy_stale_demo() -> list[int]:
    # push [5,3,4] ids 0,1,2; invalidate mid=1 (value 3); pop → [4,5]
    result = lazy_stale_demo([5, 3, 4])
    assert result == [4, 5]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_MOTION_ADT = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-adt-structure",
]
_META_MOTION_INV = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-maxheap-minheap-median-pair",
        band="B2",
        kind="pattern",
        category_id="two-heaps",
        meta_ids=list(_META_MOTION_ADT),
        title="Maxheap minheap median pair",
        problem=(
            "Lower = max-heap (negate), upper = min-heap; insert by compare to "
            "roots, rebalance sizes, read median from roots (odd: lo root; "
            "even: average of both roots)."
        ),
        steps=[
            "Push to lo if empty or x ≤ lo.max else hi",
            "Rebalance: |len(lo)-len(hi)| ≤ 1 with lo allowed one extra",
            "Odd count: median = lo.peek(); even: avg of both roots",
            "Contract: dual-heap pair setup yields correct median",
        ],
        input_kind="array_only",
        demo=demo_median_of_pair_setup,
        trace_fn=trace_median_of_pair_setup,
    ),
    Case(
        id="cat-madp-b2-rebalance-size-diff-at-most-one",
        band="B2",
        kind="pattern",
        category_id="two-heaps",
        meta_ids=list(_META_MOTION_INV),
        title="Rebalance size diff at most one",
        problem=(
            "After each insert+rebalance, |len(lo)-len(hi)| ≤ 1 and lo size ≥ hi "
            "(odd policy). Never skip rebalance; size drift breaks median."
        ),
        steps=[
            "Route insert to lo or hi by root compare",
            "If lo > hi+1: move lo→hi; if hi > lo: move hi→lo",
            "Assert sizes_ok after every insert",
            "Return True iff all steps kept the size invariant",
        ],
        input_kind="array_only",
        demo=demo_rebalance_demo,
        trace_fn=trace_rebalance_demo,
    ),
    Case(
        id="cat-madp-b2-running-median-stream-insert",
        band="B2",
        kind="pattern",
        category_id="two-heaps",
        meta_ids=list(_META_MOTION_INV),
        title="Running median stream insert",
        problem=(
            "Stream inserts update dual heaps; after each insert, median query "
            "is O(1) from roots (even policy: average)."
        ),
        steps=[
            "add(x): route + rebalance",
            "median from roots (odd lo; even avg)",
            "Emit running list of medians after each insert",
        ],
        input_kind="array_only",
        demo=demo_running_medians,
        trace_fn=trace_running_medians,
    ),
    Case(
        id="cat-madp-b2-order-split-lower-upper-invariants",
        band="B2",
        kind="pattern",
        category_id="two-heaps",
        meta_ids=list(_META_MOTION_INV),
        title="Order split lower upper invariants",
        problem=(
            "After rebalance, lo.peek() ≤ hi.peek() (when both non-empty). "
            "Size balance alone is not enough — values must not cross halves."
        ),
        steps=[
            "Insert with route by root compare",
            "Rebalance sizes",
            "Assert root order lo.max ≤ hi.min",
            "Return True iff order invariant held after every insert",
        ],
        input_kind="array_only",
        demo=demo_order_split_demo,
        trace_fn=trace_order_split_demo,
    ),
    Case(
        id="cat-madp-b2-lazy-stale-skip-on-extract",
        band="B2",
        kind="pattern",
        category_id="two-heaps",
        meta_ids=list(_META_MOTION_ADT),
        title="Lazy stale skip on extract",
        problem=(
            "Push (value, id); mark middle id stale; on peek/pop skip roots whose "
            "id is not alive. Avoid hard mid-array delete."
        ),
        steps=[
            "push (value, id); add id to alive",
            "invalidate middle id",
            "_skip_stale before peek/pop",
            "Return pop sequence of live values only",
        ],
        input_kind="array_only",
        demo=demo_lazy_stale_demo,
        trace_fn=trace_lazy_stale_demo,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-two-heaps",
    band="B2",
    category_id="two-heaps",
    title="Two heaps",
    case_ids=[c.id for c in CASES],
    summary=(
        "Lower max-heap + upper min-heap: median stream, size rebalance, "
        "order-split invariants, lazy stale-skip. Hand-rolled heaps only."
    ),
)
