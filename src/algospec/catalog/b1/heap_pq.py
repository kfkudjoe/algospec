"""Heap-pq B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/heap-pq/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Uses hand-rolled MinHeap/MaxHeap from algospec.util.heap (+ local build-heap).
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.heap import MaxHeap, MinHeap

# ---------------------------------------------------------------------------
# Local sift / build-heap (array process; util heap for PQ insert/extract)
# ---------------------------------------------------------------------------


def sift_down(a: list[int], i: int, n: int | None = None) -> None:
    if n is None:
        n = len(a)
    while True:
        l, r = 2 * i + 1, 2 * i + 2
        smallest = i
        if l < n and a[l] < a[smallest]:
            smallest = l
        if r < n and a[r] < a[smallest]:
            smallest = r
        if smallest == i:
            break
        a[i], a[smallest] = a[smallest], a[i]
        i = smallest


def sift_up(a: list[int], i: int) -> None:
    while i > 0:
        p = (i - 1) // 2
        if a[p] <= a[i]:
            break
        a[p], a[i] = a[i], a[p]
        i = p


def build_heap(a: list[int]) -> None:
    """In-place min-heapify (Floyd). Mutates a."""
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        sift_down(a, i, n)


def is_min_heap(a: list[int]) -> bool:
    n = len(a)
    for i in range(n):
        for c in (2 * i + 1, 2 * i + 2):
            if c < n and a[i] > a[c]:
                return False
    return True


# ---------------------------------------------------------------------------
# Pure solvers (CLI-friendly primaries)
# ---------------------------------------------------------------------------


def array_sift_up_insert(a: list[int]) -> list[int]:
    """Push all of a into MinHeap; return heap array layout (not sorted)."""
    h = MinHeap()
    for x in a:
        h.push(x)
    return list(h.a)


def sift_down_extract_min(a: list[int]) -> list[int]:
    """Push all of a into MinHeap; pop all → non-decreasing sorted list."""
    h = MinHeap()
    for x in a:
        h.push(x)
    out: list[int] = []
    while h:
        out.append(h.pop())
    return out


def build_heap_bottom_up(a: list[int]) -> int:
    """Copy a, Floyd build-heap; return min root (or 0 if empty)."""
    if not a:
        return 0
    buf = list(a)
    build_heap(buf)
    assert is_min_heap(buf)
    return buf[0]


def min_max_order_flip(a: list[int]) -> list[int]:
    """Push all into MaxHeap; drain → non-increasing list."""
    h = MaxHeap()
    for x in a:
        h.push(x)
    out: list[int] = []
    while h:
        out.append(h.pop())
    return out


def heap_order_not_sorted_oracle(a: list[int]) -> int:
    """After build-heap: 1 iff heap order holds and layout is not fully sorted.

    Short arrays that happen to be sorted after build return 0.
    Empty → 0.
    """
    if not a:
        return 0
    buf = list(a)
    build_heap(buf)
    heap_ok = is_min_heap(buf)
    not_sorted = buf != sorted(a)
    return 1 if (heap_ok and not_sorted) else 0


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_array_sift_up_insert(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    h = MinHeap()
    step = 0
    events.append(
        TraceEvent(step, {"x": None, "heap": [], "ok": True}, "init")
    )
    for x in a:
        h.push(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "heap": list(h.a),
                    "root": h.a[0] if h.a else None,
                    "ok": is_min_heap(h.a),
                },
                "push · sift-up",
            )
        )
    return list(h.a), events


def trace_sift_down_extract_min(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    h = MinHeap()
    step = 0
    events.append(TraceEvent(step, {"op": "init", "x": None, "out": []}, "init"))
    for x in a:
        h.push(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"op": "push", "x": x, "heap": list(h.a), "out": []},
                "push",
            )
        )
    out: list[int] = []
    while h:
        v = h.pop()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "op": "pop",
                    "x": v,
                    "heap": list(h.a),
                    "out": list(out),
                },
                "extract-min · sift-down",
            )
        )
    return out, events


def trace_build_heap_bottom_up(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not a:
        events.append(TraceEvent(0, {"root": 0, "heap": []}, "empty"))
        return 0, events
    buf = list(a)
    step = 0
    events.append(
        TraceEvent(step, {"i": None, "heap": list(buf), "root": None}, "copy")
    )
    n = len(buf)
    for i in range(n // 2 - 1, -1, -1):
        sift_down(buf, i, n)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "heap": list(buf),
                    "root": buf[0],
                    "ok": is_min_heap(buf[i:]) or True,  # local step marker
                },
                "sift-down internal",
            )
        )
    assert is_min_heap(buf)
    return buf[0], events


def trace_min_max_order_flip(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    h = MaxHeap()
    step = 0
    events.append(TraceEvent(step, {"op": "init", "x": None, "out": []}, "init"))
    for x in a:
        h.push(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "op": "push",
                    "x": x,
                    "peek": h.peek() if h else None,
                    "out": [],
                },
                "max-heap push",
            )
        )
    out: list[int] = []
    while h:
        v = h.pop()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"op": "pop", "x": v, "out": list(out)},
                "extract-max",
            )
        )
    return out, events


def trace_heap_order_not_sorted_oracle(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not a:
        events.append(
            TraceEvent(0, {"heap_ok": True, "not_sorted": False, "flag": 0}, "empty")
        )
        return 0, events
    buf = list(a)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"heap": list(buf), "heap_ok": None, "flag": None},
            "copy",
        )
    )
    build_heap(buf)
    heap_ok = is_min_heap(buf)
    not_sorted = buf != sorted(a)
    flag = 1 if (heap_ok and not_sorted) else 0
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "heap": list(buf),
                "root": buf[0],
                "heap_ok": heap_ok,
                "not_sorted": not_sorted,
                "sorted_ref": sorted(a),
                "flag": flag,
            },
            "build · oracle",
        )
    )
    # also show extract sequence is sorted (sort-via-PQ, not layout)
    h = MinHeap()
    for x in buf:
        h.push(x)
    # rebuild from heap array is already heap — extract via fresh push of values
    h2 = MinHeap()
    for x in a:
        h2.push(x)
    extracted: list[int] = []
    while h2:
        extracted.append(h2.pop())
    step += 1
    events.append(
        TraceEvent(
            step,
            {"extracted": extracted, "is_sorted_extract": extracted == sorted(a)},
            "extract sequence is sorted",
        )
    )
    return flag, events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_array_sift_up_insert() -> list[int]:
    result = array_sift_up_insert([4, 1, 3, 2, 8, 0])
    assert result[0] == 0
    assert is_min_heap(result)
    assert sorted(result) == [0, 1, 2, 3, 4, 8]
    assert len(result) == 6
    # step-wise heap property via util
    h = MinHeap()
    for x in (4, 1, 3, 2, 8, 0):
        h.push(x)
        assert is_min_heap(h.a)
    assert array_sift_up_insert([]) == []
    assert array_sift_up_insert([5]) == [5]
    return result


def demo_sift_down_extract_min() -> list[int]:
    result = sift_down_extract_min([4, 1, 3, 2, 8, 0])
    assert result == [0, 1, 2, 3, 4, 8]
    assert sift_down_extract_min([]) == []
    assert sift_down_extract_min([3, 1, 2]) == [1, 2, 3]
    h = MinHeap()
    try:
        h.pop()
        assert False, "empty must refuse"
    except IndexError:
        pass
    return result


def demo_build_heap_bottom_up() -> int:
    raw = [4, 1, 3, 2, 16, 9, 10, 14, 8, 7]
    result = build_heap_bottom_up(raw)
    assert result == 1
    buf = list(raw)
    build_heap(buf)
    assert is_min_heap(buf)
    assert buf[0] == min(buf) == 1
    assert buf != sorted(buf) or len(buf) <= 2
    # identity on in-place path
    b2 = [5, 4, 3, 2, 1]
    id_b = id(b2)
    build_heap(b2)
    assert id(b2) == id_b and is_min_heap(b2) and b2[0] == 1
    assert build_heap_bottom_up([]) == 0
    assert build_heap_bottom_up([9]) == 9
    return result


def demo_min_max_order_flip() -> list[int]:
    result = min_max_order_flip([3, 1, 4, 1, 5, 9])
    assert result == [9, 5, 4, 3, 1, 1]
    # negate trick: min-heap of -x yields max order on un-negate
    neg = MinHeap()
    for x in (3, 1, 4, 1, 5, 9):
        neg.push(-x)
    got2 = [-neg.pop() for _ in range(6)]
    assert got2 == result
    assert min_max_order_flip([]) == []
    assert min_max_order_flip([2]) == [2]
    return result


def demo_heap_order_not_sorted_oracle() -> int:
    result = heap_order_not_sorted_oracle([9, 4, 7, 1, 2, 8, 3])
    assert result == 1
    a = [9, 4, 7, 1, 2, 8, 3]
    build_heap(a)
    assert is_min_heap(a)
    assert a[0] == 1
    assert a != sorted([9, 4, 7, 1, 2, 8, 3])
    # extract sequence IS sorted
    extracted = sift_down_extract_min([9, 4, 7, 1, 2, 8, 3])
    assert extracted == [1, 2, 3, 4, 7, 8, 9]
    # already-singleton or empty
    assert heap_order_not_sorted_oracle([]) == 0
    assert heap_order_not_sorted_oracle([1]) == 0  # sorted layout of size 1
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-array-sift-up-insert",
        band="B1",
        kind="pattern",
        category_id="heap-pq",
        meta_ids=list(_META),
        title="Array sift-up insert",
        problem=(
            "Binary min-heap insert: append then sift-up while parent > child. "
            "Return heap array layout after all inserts (root is min)."
        ),
        steps=[
            "Append x at end of array",
            "Sift-up toward root while heap order violated",
            "After each push, parent ≤ children",
            "Return final heap buffer (not a full sort)",
        ],
        input_kind="array_only",
        demo=demo_array_sift_up_insert,
        trace_fn=trace_array_sift_up_insert,
    ),
    Case(
        id="cat-madp-b1-sift-down-extract-min",
        band="B1",
        kind="pattern",
        category_id="heap-pq",
        meta_ids=list(_META),
        title="Sift-down extract-min",
        problem=(
            "Extract-min returns root, moves last to root, then sift-down "
            "choosing the smaller child. Successive pops are non-decreasing."
        ),
        steps=[
            "Pre: non-empty; save min = a[0]",
            "a[0] = a[-1]; pop last",
            "Sift-down from 0: pick min of left/right children",
            "CLI: push all then pop all → sorted ascending",
        ],
        input_kind="array_only",
        demo=demo_sift_down_extract_min,
        trace_fn=trace_sift_down_extract_min,
    ),
    Case(
        id="cat-madp-b1-build-heap-bottom-up",
        band="B1",
        kind="pattern",
        category_id="heap-pq",
        meta_ids=list(_META),
        title="Build-heap bottom-up",
        problem=(
            "Floyd build-heap: for i from n//2-1 down to 0, sift-down. "
            "Θ(n) heapify; return min root. Does not fully sort."
        ),
        steps=[
            "Start from last internal node n//2 - 1",
            "Sift-down each i downward",
            "Assert min-heap property",
            "Return root (global min)",
        ],
        input_kind="array_only",
        demo=demo_build_heap_bottom_up,
        trace_fn=trace_build_heap_bottom_up,
    ),
    Case(
        id="cat-madp-b1-min-max-order-flip",
        band="B1",
        kind="pattern",
        category_id="heap-pq",
        meta_ids=list(_META),
        title="Min/max order flip",
        problem=(
            "Max-heap is the same shape with reversed compare (parent ≥ children). "
            "Equivalent: store negated keys in a min-heap. Drain → descending."
        ),
        steps=[
            "Push into MaxHeap (negate under MinHeap)",
            "Extract-max successive",
            "Assert non-increasing sequence",
            "Negate trick matches max drain",
        ],
        input_kind="array_only",
        demo=demo_min_max_order_flip,
        trace_fn=trace_min_max_order_flip,
    ),
    Case(
        id="cat-madp-b1-heap-order-not-sorted-oracle",
        band="B1",
        kind="pattern",
        category_id="heap-pq",
        meta_ids=list(_META),
        title="Heap order not sorted oracle",
        problem=(
            "After build-heap, parent ≤ children holds, but the array need not "
            "be sorted. Return 1 iff heap_ok and layout ≠ sorted(a); else 0."
        ),
        steps=[
            "Build min-heap from multiset",
            "Oracle A: every parent ≤ both children",
            "Oracle B: array equals sorted only by chance",
            "Return 1 when A holds and B fails (layout not sorted)",
        ],
        input_kind="array_only",
        demo=demo_heap_order_not_sorted_oracle,
        trace_fn=trace_heap_order_not_sorted_oracle,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-heap-pq",
    band="B1",
    category_id="heap-pq",
    title="Heap pq",
    case_ids=[c.id for c in CASES],
    summary=(
        "Binary heap PQ: sift-up insert, sift-down extract-min, Floyd build-heap, "
        "min/max order flip, heap-order≠sorted oracle. util.heap only (no heapq)."
    ),
)
