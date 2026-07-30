"""Divide-and-conquer recurse B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/divide-conquer-recurse/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Mergesort shell + linear merge combine; CLI returns sorted lists
(depth/work pinned in demos only).
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def merge_two_sorted(left: list[int], right: list[int]) -> list[int]:
    """Stable linear merge; left wins ties (left[i] <= right[j])."""
    i = j = 0
    out: list[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    while i < len(left):
        out.append(left[i])
        i += 1
    while j < len(right):
        out.append(right[j])
        j += 1
    return out


def merge_two_sorted_lists(streams: list[list[int]]) -> list[int]:
    """CLI ``lists`` kind: merge first two streams (missing → [])."""
    a = streams[0] if len(streams) > 0 else []
    b = streams[1] if len(streams) > 1 else []
    return merge_two_sorted(a, b)


def mergesort(a: list[int]) -> list[int]:
    """Divide-and-conquer mergesort shell (returns new list)."""
    n = len(a)
    if n <= 1:
        return list(a)
    mid = n // 2
    left = mergesort(a[:mid])
    right = mergesort(a[mid:])
    return merge_two_sorted(left, right)


def mergesort_base_unit(a: list[int]) -> list[int]:
    """Mergesort emphasizing base copy discipline (n==0 / n==1)."""
    n = len(a)
    if n == 0:
        return []
    if n == 1:
        return [a[0]]
    mid = n // 2
    left = mergesort_base_unit(a[:mid])
    right = mergesort_base_unit(a[mid:])
    return merge_two_sorted(left, right)


def mergesort_trace_core(a: list[int]) -> tuple[list[int], int, int]:
    """Return (sorted, max_depth, combine_work)."""
    max_depth = [0]
    work = [0]

    def merge(left: list[int], right: list[int]) -> list[int]:
        i = j = 0
        out: list[int] = []
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                out.append(left[i])
                i += 1
            else:
                out.append(right[j])
                j += 1
        while i < len(left):
            out.append(left[i])
            i += 1
        while j < len(right):
            out.append(right[j])
            j += 1
        work[0] += len(out)
        return out

    def ms(x: list[int], depth: int) -> list[int]:
        if depth > max_depth[0]:
            max_depth[0] = depth
        if len(x) <= 1:
            return list(x)
        mid = len(x) // 2
        return merge(ms(x[:mid], depth + 1), ms(x[mid:], depth + 1))

    out = ms(a, 1)
    return out, max_depth[0], work[0]


def mergesort_trace(a: list[int]) -> list[int]:
    """CLI: return sorted list only (depth/work in demo)."""
    out, _d, _w = mergesort_trace_core(a)
    return out


def mergesort_inplace_ranges(a: list[int]) -> list[int]:
    """In-array mergesort by half-open ranges; returns sorted a (mutates)."""
    n = len(a)
    aux = [0] * n

    def merge(lo: int, mid: int, hi: int) -> None:
        i, j, k = lo, mid, lo
        while i < mid and j < hi:
            if a[i] <= a[j]:
                aux[k] = a[i]
                i += 1
            else:
                aux[k] = a[j]
                j += 1
            k += 1
        while i < mid:
            aux[k] = a[i]
            i += 1
            k += 1
        while j < hi:
            aux[k] = a[j]
            j += 1
            k += 1
        for t in range(lo, hi):
            a[t] = aux[t]

    def ms(lo: int, hi: int) -> None:
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        ms(lo, mid)
        ms(mid, hi)
        merge(lo, mid, hi)

    ms(0, n)
    return a


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_mergesort(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0

    def merge(left: list[int], right: list[int]) -> list[int]:
        nonlocal step
        i = j = 0
        out: list[int] = []
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                out.append(left[i])
                i += 1
            else:
                out.append(right[j])
                j += 1
        while i < len(left):
            out.append(left[i])
            i += 1
        while j < len(right):
            out.append(right[j])
            j += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "merge", "left": list(left), "right": list(right), "out": list(out)},
                "combine",
            )
        )
        return out

    def ms(x: list[int]) -> list[int]:
        nonlocal step
        n = len(x)
        if n <= 1:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "base", "x": list(x)},
                    "unit/empty base",
                )
            )
            return list(x)
        mid = n // 2
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "split", "x": list(x), "mid": mid},
                "split mid",
            )
        )
        left = ms(x[:mid])
        right = ms(x[mid:])
        return merge(left, right)

    events.append(TraceEvent(step, {"phase": "state", "a": list(a)}, "mergesort shell"))
    out = ms(a)
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "out": list(out)}, "emit sorted"))
    return out, events


def trace_merge_two_sorted_lists(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    left = streams[0] if len(streams) > 0 else []
    right = streams[1] if len(streams) > 1 else []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "left": list(left), "right": list(right)},
            "two streams",
        )
    )
    i = j = 0
    out: list[int] = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
            note = "take left"
        else:
            out.append(right[j])
            j += 1
            note = "take right"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "progress", "i": i, "j": j, "out": list(out)},
                note,
            )
        )
    while i < len(left):
        out.append(left[i])
        i += 1
        step += 1
        events.append(
            TraceEvent(step, {"phase": "drain_left", "out": list(out)}, "drain left")
        )
    while j < len(right):
        out.append(right[j])
        j += 1
        step += 1
        events.append(
            TraceEvent(step, {"phase": "drain_right", "out": list(out)}, "drain right")
        )
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "out": list(out)}, "emit merge"))
    return out, events


def trace_mergesort_base_unit(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0

    def ms(x: list[int]) -> list[int]:
        nonlocal step
        n = len(x)
        if n == 0:
            step += 1
            events.append(TraceEvent(step, {"phase": "base0", "out": []}, "n==0 → []"))
            return []
        if n == 1:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "base1", "val": x[0], "out": [x[0]]},
                    "n==1 → fresh copy",
                )
            )
            return [x[0]]
        mid = n // 2
        step += 1
        events.append(
            TraceEvent(step, {"phase": "split", "x": list(x), "mid": mid}, "split")
        )
        return merge_two_sorted(ms(x[:mid]), ms(x[mid:]))

    events.append(TraceEvent(step, {"phase": "state", "a": list(a)}, "base-unit mergesort"))
    out = ms(a)
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "out": list(out)}, "emit"))
    return out, events


def trace_mergesort_trace(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    max_depth = [0]
    work = [0]
    step = 0

    def merge(left: list[int], right: list[int]) -> list[int]:
        nonlocal step
        i = j = 0
        out: list[int] = []
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                out.append(left[i])
                i += 1
            else:
                out.append(right[j])
                j += 1
        while i < len(left):
            out.append(left[i])
            i += 1
        while j < len(right):
            out.append(right[j])
            j += 1
        work[0] += len(out)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "merge",
                    "out": list(out),
                    "work": work[0],
                },
                "combine work += len",
            )
        )
        return out

    def ms(x: list[int], depth: int) -> list[int]:
        nonlocal step
        if depth > max_depth[0]:
            max_depth[0] = depth
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "enter",
                    "depth": depth,
                    "n": len(x),
                    "max_depth": max_depth[0],
                },
                "recurse depth",
            )
        )
        if len(x) <= 1:
            return list(x)
        mid = len(x) // 2
        return merge(ms(x[:mid], depth + 1), ms(x[mid:], depth + 1))

    events.append(TraceEvent(step, {"phase": "state", "a": list(a)}, "depth/work trace"))
    out = ms(a, 1)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "emit",
                "out": list(out),
                "max_depth": max_depth[0],
                "work": work[0],
            },
            "emit sorted (CLI oracle = list only)",
        )
    )
    return out, events


def trace_mergesort_inplace_ranges(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    buf = list(a)
    n = len(buf)
    aux = [0] * n
    step = 0

    def merge(lo: int, mid: int, hi: int) -> None:
        nonlocal step
        i, j, k = lo, mid, lo
        while i < mid and j < hi:
            if buf[i] <= buf[j]:
                aux[k] = buf[i]
                i += 1
            else:
                aux[k] = buf[j]
                j += 1
            k += 1
        while i < mid:
            aux[k] = buf[i]
            i += 1
            k += 1
        while j < hi:
            aux[k] = buf[j]
            j += 1
            k += 1
        for t in range(lo, hi):
            buf[t] = aux[t]
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "merge_range",
                    "lo": lo,
                    "mid": mid,
                    "hi": hi,
                    "a": list(buf),
                },
                "merge half-open ranges",
            )
        )

    def ms(lo: int, hi: int) -> None:
        nonlocal step
        if hi - lo <= 1:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "base_range", "lo": lo, "hi": hi},
                    "unit range",
                )
            )
            return
        mid = (lo + hi) // 2
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "split_range", "lo": lo, "mid": mid, "hi": hi},
                "independent halves",
            )
        )
        ms(lo, mid)
        ms(mid, hi)
        merge(lo, mid, hi)

    events.append(TraceEvent(step, {"phase": "state", "a": list(buf)}, "inplace ranges"))
    ms(0, n)
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "a": list(buf)}, "emit sorted a"))
    return buf, events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_mergesort() -> list[int]:
    result = mergesort([3, 1, 2])
    assert result == [1, 2, 3]
    assert mergesort([]) == []
    assert mergesort([1]) == [1]
    assert mergesort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]
    assert mergesort([2, 2, 1]) == [1, 2, 2]
    return result


def demo_merge_two_sorted_lists() -> list[int]:
    result = merge_two_sorted_lists([[1, 3, 5], [2, 4, 6]])
    assert result == [1, 2, 3, 4, 5, 6]
    assert merge_two_sorted([], [1, 2]) == [1, 2]
    assert merge_two_sorted([1, 2], []) == [1, 2]
    assert merge_two_sorted([1, 1], [1, 1]) == [1, 1, 1, 1]
    assert merge_two_sorted([1, 3], [1, 2]) == [1, 1, 2, 3]
    assert merge_two_sorted_lists([[1, 4]]) == [1, 4]  # missing right → []
    return result


def demo_mergesort_base_unit() -> list[int]:
    src = [1]
    got = mergesort_base_unit(src)
    assert got == [1] and got is not src
    src[0] = 99
    assert got == [1]
    assert mergesort_base_unit([]) == []
    assert mergesort_base_unit([4, 2]) == [2, 4]
    result = mergesort_base_unit([3, 1, 2, 1])
    assert result == [1, 1, 2, 3]
    return result


def demo_mergesort_trace() -> list[int]:
    out, d, w = mergesort_trace_core([5, 4, 3, 2, 1, 0, 9, 8])
    assert out == [0, 1, 2, 3, 4, 5, 8, 9]
    assert d == 4
    assert w == 24
    out1, d1, w1 = mergesort_trace_core([1])
    assert out1 == [1] and d1 == 1 and w1 == 0
    out0, d0, w0 = mergesort_trace_core([])
    assert out0 == [] and d0 == 1 and w0 == 0
    # CLI oracle is sorted list only
    result = mergesort_trace([5, 4, 3, 2, 1, 0, 9, 8])
    assert result == [0, 1, 2, 3, 4, 5, 8, 9]
    return result


def demo_mergesort_inplace_ranges() -> list[int]:
    result = mergesort_inplace_ranges([3, 1, 4, 1, 5])
    assert result == [1, 1, 3, 4, 5]
    assert mergesort_inplace_ranges([]) == []
    assert mergesort_inplace_ranges([2]) == [2]
    assert mergesort_inplace_ranges([2, 1]) == [1, 2]
    b = [4, 3, 2, 1]
    assert mergesort_inplace_ranges(b) == [1, 2, 3, 4]
    assert b == [1, 2, 3, 4]  # mutates
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_REC = ["note-madp-meta-recursive-combinatorics"]
_META_REC_PROC = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-process-machine",
]
_META_REC_MOTION = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-iterative-motion",
]
_META_REC_RES = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-resource-model",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-split-mid-conquer-merge-shell",
        band="B3",
        kind="pattern",
        category_id="divide-conquer-recurse",
        meta_ids=list(_META_REC_PROC),
        title="Split mid conquer merge shell",
        problem=(
            "Merge-sort shell: base n<=1, split mid, conquer left/right, "
            "linear merge. Returns a new sorted list."
        ),
        steps=[
            "if n <= 1: return copy",
            "mid = n // 2",
            "L = mergesort(a[:mid]); R = mergesort(a[mid:])",
            "return merge(L, R)",
            "Emit sorted permutation",
        ],
        input_kind="array_only",
        demo=demo_mergesort,
        trace_fn=trace_mergesort,
    ),
    Case(
        id="cat-madp-b3-merge-two-sorted-linear-combine",
        band="B3",
        kind="pattern",
        category_id="divide-conquer-recurse",
        meta_ids=list(_META_REC_MOTION),
        title="Merge two sorted linear combine",
        problem=(
            "Linear two-pointer merge of two nondecreasing streams. "
            "CLI ``lists``: first two streams; left wins ties."
        ),
        steps=[
            "i,j = 0 on two sorted streams",
            "Take min of heads; advance that cursor (left on tie)",
            "Drain remainder",
            "len(out) == len(L)+len(R)",
            "Emit merged list",
        ],
        input_kind="lists",
        demo=demo_merge_two_sorted_lists,
        trace_fn=trace_merge_two_sorted_lists,
    ),
    Case(
        id="cat-madp-b3-base-unit-length-return-copy",
        band="B3",
        kind="pattern",
        category_id="divide-conquer-recurse",
        meta_ids=list(_META_REC),
        title="Base unit length return copy",
        problem=(
            "Base cases n==0 and n==1 return a fresh copy (or empty), never "
            "recurse and never alias the caller's buffer."
        ),
        steps=[
            "if n==0: return []",
            "if n==1: return [a[0]] (fresh)",
            "else split/conquer/merge",
            "Assert identity: base result is not input object",
            "Emit sorted list",
        ],
        input_kind="array_only",
        demo=demo_mergesort_base_unit,
        trace_fn=trace_mergesort_base_unit,
    ),
    Case(
        id="cat-madp-b3-recurrence-depth-work-trace",
        band="B3",
        kind="pattern",
        category_id="divide-conquer-recurse",
        meta_ids=list(_META_REC_RES),
        title="Recurrence depth work trace",
        problem=(
            "Instrument mergesort for max depth and combine work. CLI oracle "
            "is the sorted list only; demo pins depth≈log n and work."
        ),
        steps=[
            "Recurse with depth+1; track max_depth",
            "On merge: work += len(L)+len(R)",
            "Expect depth ~ log2 n; work O(n log n)",
            "No DP table",
            "Emit sorted list (CLI)",
        ],
        input_kind="array_only",
        demo=demo_mergesort_trace,
        trace_fn=trace_mergesort_trace,
    ),
    Case(
        id="cat-madp-b3-independent-subproblem-no-overlap",
        band="B3",
        kind="pattern",
        category_id="divide-conquer-recurse",
        meta_ids=list(_META_REC),
        title="Independent subproblem no overlap",
        problem=(
            "In-array mergesort by half-open ranges [lo,mid)/[mid,hi); "
            "subproblems disjoint. Mutates a; returns sorted a."
        ),
        steps=[
            "if hi-lo <= 1: return",
            "mid = (lo+hi)//2",
            "ms(lo,mid); ms(mid,hi) — independent",
            "merge ranges into aux then copy back",
            "Emit sorted a",
        ],
        input_kind="array_only",
        demo=demo_mergesort_inplace_ranges,
        trace_fn=trace_mergesort_inplace_ranges,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-divide-conquer-recurse",
    band="B3",
    category_id="divide-conquer-recurse",
    title="Divide & conquer recurse",
    case_ids=[c.id for c in CASES],
    summary=(
        "D&C mergesort shell: split-mid conquer merge, linear combine, base copy, "
        "depth/work recurrence, independent half-open ranges."
    ),
)
