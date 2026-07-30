"""Top-k B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/top-k/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Heaps: ``algospec.util.heap`` only.
"""

from __future__ import annotations

from typing import Any, Iterable

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.heap import MaxHeap, MinHeap  # noqa: F401 — MaxHeap reserved; MinHeap used

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled bounded heap / select)
# Multiset results are sorted ascending for assertability.
# ---------------------------------------------------------------------------


def k_largest_bounded(a: list[int], k: int) -> list[int]:
    """Min-heap of size ≤k holding k largest. Returns sorted ascending multiset."""
    if k <= 0:
        return []
    h = MinHeap()
    for x in a:
        if len(h) < k:
            h.push(x)
        elif x > h.peek():
            h.pop()
            h.push(x)
    return sorted(h.a)


def stream_top_k(a: Iterable[int], k: int) -> list[int]:
    """Online stream: same bounded min-heap; evict root when full and x > root.

    Accepts any iterable (list or stream). Returns sorted ascending multiset.
    """
    if k <= 0:
        return []
    h = MinHeap()
    for x in a:
        if len(h) < k:
            h.push(x)
        elif x > h.peek():
            h.pop()
            h.push(x)
    return sorted(h.a)


def top_k_frequent(a: list[int], k: int) -> list[int]:
    """Freq map then min-heap of (freq, value) size k for highest-freq keys.

    Returns sorted ascending list of keys (assertable multiset of keys).
    """
    if k <= 0:
        return []
    freq: dict[int, int] = {}
    for x in a:
        freq[x] = freq.get(x, 0) + 1
    h = MinHeap()  # stores (freq, value); tuple order works
    for val, f in freq.items():
        if len(h) < k:
            h.push((f, val))
        elif f > h.peek()[0]:
            h.pop()
            h.push((f, val))
    return sorted(val for _f, val in h.a)


def _partition(a: list[int], lo: int, hi: int) -> int:
    """Lomuto partition; pivot = a[hi]; return final pivot index."""
    pivot = a[hi]
    i = lo
    for j in range(lo, hi):
        if a[j] <= pivot:
            a[i], a[j] = a[j], a[i]
            i += 1
    a[i], a[hi] = a[hi], a[i]
    return i


def kth_largest(a: list[int], k: int) -> int:
    """Iterative quickselect: kth largest (1-based k). Average O(n). Mutates a copy."""
    if not a or k < 1 or k > len(a):
        raise ValueError("bad k")
    buf = list(a)
    # kth largest == index target = n-k in ascending order
    target = len(buf) - k
    lo, hi = 0, len(buf) - 1
    while lo <= hi:
        p = _partition(buf, lo, hi)
        if p == target:
            return buf[p]
        if p < target:
            lo = p + 1
        else:
            hi = p - 1
    raise RuntimeError("unreachable")


def top_k_multiset(a: list[int], k: int) -> list[int]:
    """Top-k largest multiset via bounded min-heap; sorted ascending for assertability.

    Oracle: multiset equals sorted(a, reverse=True)[:k] as multiset; heap layout
    is not a full sort of the input.
    """
    if k <= 0:
        return []
    h = MinHeap()
    for x in a:
        if len(h) < k:
            h.push(x)
        elif x > h.peek():
            h.pop()
            h.push(x)
    return sorted(h.a)


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers on same inputs)
# ---------------------------------------------------------------------------


def trace_k_largest_bounded(
    a: list[int], k: int
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    if k <= 0:
        events.append(TraceEvent(0, {"k": k, "heap": []}, "k<=0 → []"))
        return [], events
    h = MinHeap()
    step = 0
    events.append(TraceEvent(step, {"k": k, "heap": [], "x": None}, "init"))
    for x in a:
        note = "skip"
        if len(h) < k:
            h.push(x)
            note = "push fill"
        elif x > h.peek():
            h.pop()
            h.push(x)
            note = "evict+push"
        step += 1
        events.append(
            TraceEvent(step, {"k": k, "heap": list(h.a), "x": x}, note)
        )
    out = sorted(h.a)
    step += 1
    events.append(TraceEvent(step, {"result": out}, "emit sorted"))
    return out, events


def trace_stream_top_k(
    a: list[int], k: int
) -> tuple[list[int], list[TraceEvent]]:
    return trace_k_largest_bounded(a, k)


def trace_top_k_frequent(
    a: list[int], k: int
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    if k <= 0:
        events.append(TraceEvent(0, {"k": k}, "k<=0 → []"))
        return [], events
    freq: dict[int, int] = {}
    for x in a:
        freq[x] = freq.get(x, 0) + 1
    events.append(TraceEvent(0, {"freq": dict(freq)}, "freq map"))
    h = MinHeap()
    step = 0
    for val, f in freq.items():
        note = "skip"
        if len(h) < k:
            h.push((f, val))
            note = "push fill"
        elif f > h.peek()[0]:
            h.pop()
            h.push((f, val))
            note = "evict+push"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"heap": list(h.a), "val": val, "f": f},
                note,
            )
        )
    out = sorted(val for _f, val in h.a)
    step += 1
    events.append(TraceEvent(step, {"result": out}, "emit sorted keys"))
    return out, events


def trace_kth_largest(a: list[int], k: int) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not a or k < 1 or k > len(a):
        events.append(TraceEvent(0, {"k": k, "n": len(a)}, "bad k"))
        raise ValueError("bad k")
    buf = list(a)
    target = len(buf) - k
    lo, hi = 0, len(buf) - 1
    step = 0
    events.append(
        TraceEvent(
            step,
            {"target": target, "lo": lo, "hi": hi, "a": list(buf)},
            "init",
        )
    )
    while lo <= hi:
        p = _partition(buf, lo, hi)
        step += 1
        if p == target:
            events.append(
                TraceEvent(
                    step,
                    {
                        "p": p,
                        "lo": lo,
                        "hi": hi,
                        "val": buf[p],
                        "a": list(buf),
                    },
                    "p==target",
                )
            )
            return buf[p], events
        if p < target:
            lo = p + 1
            note = "lo = p+1"
        else:
            hi = p - 1
            note = "hi = p-1"
        events.append(
            TraceEvent(
                step,
                {"p": p, "lo": lo, "hi": hi, "a": list(buf)},
                note,
            )
        )
    raise RuntimeError("unreachable")


def trace_top_k_multiset(
    a: list[int], k: int
) -> tuple[list[int], list[TraceEvent]]:
    out, events = trace_k_largest_bounded(a, k)
    expect = sorted(a, reverse=True)[:k]
    events.append(
        TraceEvent(
            len(events),
            {"got": out, "expect_desc_prefix": expect},
            "oracle multiset vs reverse-sorted prefix",
        )
    )
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_k_largest_bounded() -> list[int]:
    result = k_largest_bounded([3, 1, 5, 12, 2, 11], 3)
    assert result == [5, 11, 12]
    assert k_largest_bounded([7, 6], 5) == [6, 7]
    assert k_largest_bounded([1, 2, 3], 0) == []
    assert k_largest_bounded([4, 4, 4], 2) == [4, 4]
    return result


def demo_stream_top_k() -> list[int]:
    result = stream_top_k([3, 1, 5, 12, 2, 11], 3)
    assert result == [5, 11, 12]
    assert stream_top_k(iter([9, 8, 7, 6]), 2) == [8, 9]
    assert stream_top_k(iter([]), 3) == []
    return result


def demo_top_k_frequent() -> list[int]:
    result = top_k_frequent([1, 1, 1, 2, 2, 3], 2)
    assert result == [1, 2]
    assert top_k_frequent([4, 4, 4, 5], 1) == [4]
    assert top_k_frequent([1, 2, 3], 3) == [1, 2, 3]
    return result


def demo_kth_largest() -> int:
    result = kth_largest([3, 2, 1, 5, 6, 4], 2)
    assert result == 5
    assert kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4
    assert kth_largest([1], 1) == 1
    try:
        kth_largest([1, 2], 0)
        assert False, "must raise"
    except ValueError:
        pass
    return result


def demo_top_k_multiset() -> list[int]:
    nums = [3, 1, 5, 12, 2, 11]
    result = top_k_multiset(nums, 3)
    assert result == [5, 11, 12]
    expect = sorted(nums, reverse=True)[:3]
    assert sorted(result, reverse=True) == expect
    # not a full sort of the input
    assert result != sorted(nums)
    assert top_k_multiset([9, 8, 7], 3) == [7, 8, 9]
    assert top_k_multiset([1], 1) == [1]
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
        id="cat-madp-b2-handroll-minheap-bounded-k",
        band="B2",
        kind="pattern",
        category_id="top-k",
        meta_ids=list(_META_MOTION_ADT),
        title="Handroll minheap bounded k",
        problem=(
            "Hand-roll min-heap size ≤k; for k largest, root is smallest of the "
            "elite; return sorted multiset of k largest values."
        ),
        steps=[
            "Empty MinHeap",
            "If size < k: push x",
            "Elif x > peek: pop then push",
            "Invariant: heap holds min(k, seen) largest of processed prefix",
            "Emit sorted heap cells",
        ],
        input_kind="array_k",
        demo=demo_k_largest_bounded,
        trace_fn=trace_k_largest_bounded,
    ),
    Case(
        id="cat-madp-b2-stream-evict-root-when-full",
        band="B2",
        kind="pattern",
        category_id="top-k",
        meta_ids=list(_META_MOTION_INV),
        title="Stream evict root when full",
        problem=(
            "One-pass stream top-k: when full, new x > root ⇒ evict root and "
            "insert. Same bounded heap; final multiset sorted ascending."
        ),
        steps=[
            "For x in stream",
            "Fill until size k",
            "Else compare to root; evict if x > root",
            "Final heap = top-k multiset",
            "Emit sorted",
        ],
        input_kind="array_k",
        demo=demo_stream_top_k,
        trace_fn=trace_stream_top_k,
    ),
    Case(
        id="cat-madp-b2-freq-map-then-top-k-heap",
        band="B2",
        kind="pattern",
        category_id="top-k",
        meta_ids=list(_META_MOTION_ADT),
        title="Freq map then top-k heap",
        problem=(
            "Count frequencies; bounded min-heap of (freq, val) for k most "
            "frequent keys. Return sorted list of keys."
        ),
        steps=[
            "Freq map one pass",
            "Heap of (f, val) size k",
            "Evict smallest freq",
            "Emit sorted keys",
        ],
        input_kind="array_k",
        demo=demo_top_k_frequent,
        trace_fn=trace_top_k_frequent,
    ),
    Case(
        id="cat-madp-b2-iterative-partition-kth-select",
        band="B2",
        kind="pattern",
        category_id="top-k",
        meta_ids=list(_META_MOTION_ADT),
        title="Iterative partition kth select",
        problem=(
            "Iterative Lomuto partition select for kth largest; only enter the "
            "side holding the target index. Return int."
        ),
        steps=[
            "target = n − k (ascending index of kth largest)",
            "Partition around pivot",
            "If p == target return a[p]",
            "Else shrink lo/hi toward the side holding target",
        ],
        input_kind="array_k",
        demo=demo_kth_largest,
        trace_fn=trace_kth_largest,
    ),
    Case(
        id="cat-madp-b2-k-extremes-not-full-sort-oracle",
        band="B2",
        kind="pattern",
        category_id="top-k",
        meta_ids=list(_META_MOTION_INV),
        title="K extremes not full sort oracle",
        problem=(
            "Top-k multiset equals reverse-sorted prefix as multiset; heap "
            "layout is not a full sort of the input. Emit sorted multiset."
        ),
        steps=[
            "Compute top-k multiset via bounded min-heap",
            "Compare to reverse-sorted prefix as multiset",
            "Do not require full array sort order",
            "Pin oracle vs cost class (n log k vs n log n)",
        ],
        input_kind="array_k",
        demo=demo_top_k_multiset,
        trace_fn=trace_top_k_multiset,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-top-k",
    band="B2",
    category_id="top-k",
    title="Top K",
    case_ids=[c.id for c in CASES],
    summary=(
        "Bounded min-heap k-largest, stream eviction, freq→heap, iterative "
        "partition select, multiset≠full-sort oracle. Hand-roll heaps only."
    ),
)
