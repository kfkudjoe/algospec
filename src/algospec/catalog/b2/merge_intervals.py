"""Merge-intervals B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/merge-intervals/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from typing import Any

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    """Merge overlapping/touching closed intervals after sort by start."""
    if not intervals:
        return []
    xs = sorted(intervals, key=lambda it: it[0])
    out = [[xs[0][0], xs[0][1]]]
    for s, e in xs[1:]:
        last = out[-1]
        if s <= last[1]:
            if e > last[1]:
                last[1] = e
        else:
            out.append([s, e])
    return out


def insert_interval(
    intervals: list[list[int]], new_interval: list[int]
) -> list[list[int]]:
    """Insert new into sorted non-overlapping list; three-zone merge."""
    ns, ne = new_interval[0], new_interval[1]
    out: list[list[int]] = []
    i = 0
    n = len(intervals)

    while i < n and intervals[i][1] < ns:
        out.append([intervals[i][0], intervals[i][1]])
        i += 1

    while i < n and intervals[i][0] <= ne:
        if intervals[i][0] < ns:
            ns = intervals[i][0]
        if intervals[i][1] > ne:
            ne = intervals[i][1]
        i += 1

    out.append([ns, ne])

    while i < n:
        out.append([intervals[i][0], intervals[i][1]])
        i += 1

    return out


def interval_intersection(
    a: list[list[int]], b: list[list[int]]
) -> list[list[int]]:
    """Intersect two sorted non-overlapping interval lists (closed)."""
    i = j = 0
    out: list[list[int]] = []
    while i < len(a) and j < len(b):
        as_, ae = a[i][0], a[i][1]
        bs, be = b[j][0], b[j][1]
        lo = as_ if as_ > bs else bs
        hi = ae if ae < be else be
        if lo <= hi:
            out.append([lo, hi])
        if ae < be:
            i += 1
        else:
            j += 1
    return out


def max_non_overlap(intervals: list[list[int]]) -> int:
    """Max count of mutually non-overlapping intervals; greedy by end.

    Policy: closed; touch (start == last_end) counts as non-overlap.
    """
    if not intervals:
        return 0
    xs = sorted(intervals, key=lambda it: (it[1], it[0]))
    count = 0
    last_end: int | None = None
    for s, e in xs:
        if last_end is None or s >= last_end:
            count += 1
            last_end = e
    return count


def _horizon_bounds(universe: list[Any]) -> tuple[int, int]:
    """Accept [lo, hi] or [[lo, hi], ...] (intervals_b single-horizon list)."""
    if not universe:
        raise ValueError("universe/horizon required")
    first = universe[0]
    if isinstance(first, (list, tuple)):
        return int(first[0]), int(first[1])
    return int(universe[0]), int(universe[1])


def free_gaps(
    busy: list[list[int]], universe: list[Any]
) -> list[list[int]]:
    """Extract free gaps inside horizon after merging busy.

    ``universe`` is either ``[lo, hi]`` or ``[[lo, hi]]`` (intervals_b form).
    """
    H0, H1 = _horizon_bounds(universe)
    if H0 >= H1:
        return []

    merged = merge_intervals(busy)
    free: list[list[int]] = []
    prev_end = H0

    for s, e in merged:
        if e <= H0 or s >= H1:
            continue
        cs = s if s > H0 else H0
        ce = e if e < H1 else H1
        if cs > prev_end:
            free.append([prev_end, cs])
        if ce > prev_end:
            prev_end = ce

    if prev_end < H1:
        free.append([prev_end, H1])
    return free


# ---------------------------------------------------------------------------
# Trace steppers (copy-on-mutate; result must match solvers)
# ---------------------------------------------------------------------------


def trace_merge_intervals(
    intervals: list[list[int]],
) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not intervals:
        events.append(TraceEvent(0, {"out": [], "cur": None}, "empty → []"))
        return [], events
    xs = sorted(([it[0], it[1]] for it in intervals), key=lambda it: it[0])
    out = [[xs[0][0], xs[0][1]]]
    step = 0
    events.append(
        TraceEvent(step, {"sorted": list(xs), "out": [list(x) for x in out], "cur": None}, "sort+seed")
    )
    for s, e in xs[1:]:
        last = out[-1]
        if s <= last[1]:
            if e > last[1]:
                last[1] = e
            note = "overlap/touch → extend"
        else:
            out.append([s, e])
            note = "gap → append"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"cur": [s, e], "out": [list(x) for x in out]},
                note,
            )
        )
    return [list(x) for x in out], events


def trace_insert_interval(
    intervals: list[list[int]], new_interval: list[int]
) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    ns, ne = new_interval[0], new_interval[1]
    out: list[list[int]] = []
    i = 0
    n = len(intervals)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": i, "ns": ns, "ne": ne, "out": [], "zone": "init"},
            "init",
        )
    )
    while i < n and intervals[i][1] < ns:
        out.append([intervals[i][0], intervals[i][1]])
        i += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "ns": ns, "ne": ne, "out": [list(x) for x in out], "zone": "left"},
                "left append",
            )
        )
    while i < n and intervals[i][0] <= ne:
        if intervals[i][0] < ns:
            ns = intervals[i][0]
        if intervals[i][1] > ne:
            ne = intervals[i][1]
        i += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "ns": ns, "ne": ne, "out": [list(x) for x in out], "zone": "mid"},
                "mid expand",
            )
        )
    out.append([ns, ne])
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": i, "ns": ns, "ne": ne, "out": [list(x) for x in out], "zone": "emit"},
            "emit merged new",
        )
    )
    while i < n:
        out.append([intervals[i][0], intervals[i][1]])
        i += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "ns": ns, "ne": ne, "out": [list(x) for x in out], "zone": "right"},
                "right append",
            )
        )
    return out, events


def trace_interval_intersection(
    a: list[list[int]], b: list[list[int]]
) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    i = j = 0
    out: list[list[int]] = []
    step = 0
    events.append(
        TraceEvent(step, {"i": i, "j": j, "out": [], "lo": None, "hi": None}, "init")
    )
    while i < len(a) and j < len(b):
        as_, ae = a[i][0], a[i][1]
        bs, be = b[j][0], b[j][1]
        lo = as_ if as_ > bs else bs
        hi = ae if ae < be else be
        note_parts: list[str] = []
        if lo <= hi:
            out.append([lo, hi])
            note_parts.append("emit ∩")
        if ae < be:
            i += 1
            note_parts.append("advance A")
        else:
            j += 1
            note_parts.append("advance B")
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "j": j,
                    "lo": lo,
                    "hi": hi,
                    "out": [list(x) for x in out],
                },
                " · ".join(note_parts) if note_parts else "step",
            )
        )
    return out, events


def trace_max_non_overlap(
    intervals: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not intervals:
        events.append(
            TraceEvent(0, {"count": 0, "last_end": None, "cur": None}, "empty → 0")
        )
        return 0, events
    xs = sorted(([it[0], it[1]] for it in intervals), key=lambda it: (it[1], it[0]))
    count = 0
    last_end: int | None = None
    step = 0
    events.append(
        TraceEvent(
            step,
            {"sorted": list(xs), "count": 0, "last_end": None, "cur": None},
            "sort by end",
        )
    )
    for s, e in xs:
        if last_end is None or s >= last_end:
            count += 1
            last_end = e
            note = "take"
        else:
            note = "skip overlap"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"cur": [s, e], "count": count, "last_end": last_end},
                note,
            )
        )
    return count, events


def trace_free_gaps(
    busy: list[list[int]], universe: list[Any]
) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    H0, H1 = _horizon_bounds(universe)
    if H0 >= H1:
        events.append(
            TraceEvent(0, {"H0": H0, "H1": H1, "free": []}, "empty horizon")
        )
        return [], events
    merged = merge_intervals(busy)
    free: list[list[int]] = []
    prev_end = H0
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "H0": H0,
                "H1": H1,
                "merged": [list(x) for x in merged],
                "prev_end": prev_end,
                "free": [],
            },
            "merge busy + seed prev_end",
        )
    )
    for s, e in merged:
        if e <= H0 or s >= H1:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "cur": [s, e],
                        "prev_end": prev_end,
                        "free": [list(x) for x in free],
                    },
                    "outside horizon → skip",
                )
            )
            continue
        cs = s if s > H0 else H0
        ce = e if e < H1 else H1
        note = "busy clip"
        if cs > prev_end:
            free.append([prev_end, cs])
            note = "emit gap before busy"
        if ce > prev_end:
            prev_end = ce
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "cur": [s, e],
                    "cs": cs,
                    "ce": ce,
                    "prev_end": prev_end,
                    "free": [list(x) for x in free],
                },
                note,
            )
        )
    if prev_end < H1:
        free.append([prev_end, H1])
        step += 1
        events.append(
            TraceEvent(
                step,
                {"prev_end": prev_end, "H1": H1, "free": [list(x) for x in free]},
                "trailing free",
            )
        )
    return free, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_merge_intervals() -> list[list[int]]:
    result = merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]])
    assert result == [[1, 6], [8, 10], [15, 18]]
    assert merge_intervals([[1, 4], [4, 5]]) == [[1, 5]]
    assert merge_intervals([[1, 4], [0, 4]]) == [[0, 4]]
    assert merge_intervals([]) == []
    return result


def demo_insert_interval() -> list[list[int]]:
    result = insert_interval([[1, 3], [6, 9]], [2, 5])
    assert result == [[1, 5], [6, 9]]
    assert insert_interval(
        [[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]
    ) == [[1, 2], [3, 10], [12, 16]]
    assert insert_interval([], [5, 7]) == [[5, 7]]
    assert insert_interval([[1, 5]], [6, 8]) == [[1, 5], [6, 8]]
    return result


def demo_interval_intersection() -> list[list[int]]:
    result = interval_intersection(
        [[0, 2], [5, 10], [13, 23], [24, 25]],
        [[1, 5], [8, 12], [15, 24], [25, 26]],
    )
    assert result == [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]
    assert interval_intersection([[1, 3], [5, 9]], []) == []
    assert interval_intersection([[1, 7]], [[3, 10]]) == [[3, 7]]
    assert interval_intersection([[1, 2]], [[3, 4]]) == []
    return result


def demo_max_non_overlap() -> int:
    result = max_non_overlap([[1, 2], [2, 3], [3, 4], [1, 3]])
    assert result == 3
    assert max_non_overlap([[1, 2], [1, 2], [1, 2]]) == 1
    assert max_non_overlap([[1, 100], [2, 3], [3, 4], [4, 5]]) == 3
    assert max_non_overlap([]) == 0
    return result


def demo_free_gaps() -> list[list[int]]:
    # horizon as [lo, hi]
    result = free_gaps([[1, 3], [2, 4], [7, 9]], [0, 10])
    assert result == [[0, 1], [4, 7], [9, 10]]
    # horizon as intervals_b single-interval list
    assert free_gaps([[1, 3], [2, 4], [7, 9]], [[0, 10]]) == [
        [0, 1],
        [4, 7],
        [9, 10],
    ]
    assert free_gaps([], [0, 5]) == [[0, 5]]
    assert free_gaps([[0, 10]], [0, 10]) == []
    assert free_gaps([[2, 3], [5, 6]], [0, 8]) == [[0, 2], [3, 5], [6, 8]]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_MOTION_INV = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-sort-key-then-linear-overlap-merge",
        band="B2",
        kind="pattern",
        category_id="merge-intervals",
        meta_ids=list(_META_MOTION_INV),
        title="Sort key then linear overlap merge",
        problem=(
            "Given closed intervals [start, end], sort by start then one linear "
            "pass: extend last merged if overlap/touch (start ≤ last_end), else "
            "append. Output disjoint sorted cover of the union."
        ),
        steps=[
            "Sort intervals by start ascending",
            "Seed out with a copy of the first interval",
            "For each next: if s ≤ last_end → last_end = max(last_end, e)",
            "Else append [s, e] as a new disjoint segment",
            "Empty input → empty output; touch merges under closed policy",
        ],
        input_kind="intervals",
        demo=demo_merge_intervals,
        trace_fn=trace_merge_intervals,
    ),
    Case(
        id="cat-madp-b2-insert-interval-left-overlap-right",
        band="B2",
        kind="pattern",
        category_id="merge-intervals",
        meta_ids=list(_META_MOTION_INV),
        title="Insert interval left-overlap-right",
        problem=(
            "Intervals are sorted and pairwise non-overlapping. Insert one new "
            "interval, merging any it overlaps. Three zones: left (strictly "
            "before), mid (overlap → fold into new), right (strictly after)."
        ),
        steps=[
            "Scan left zone: end < new.start → append as-is",
            "Mid zone: start ≤ new.end → expand [ns, ne] over mid intervals",
            "Emit the merged [ns, ne] once",
            "Append remaining right-zone intervals",
            "Invariant: out is sorted non-overlapping covering union with new",
        ],
        input_kind="intervals_new",
        demo=demo_insert_interval,
        trace_fn=trace_insert_interval,
    ),
    Case(
        id="cat-madp-b2-intersect-two-sorted-interval-lists",
        band="B2",
        kind="pattern",
        category_id="merge-intervals",
        meta_ids=list(_META_MOTION_INV),
        title="Intersect two sorted interval lists",
        problem=(
            "Both lists sorted and non-overlapping within list. Two cursors: "
            "intersection = [max(starts), min(ends)]; emit if nonempty (lo ≤ hi); "
            "advance the interval that ends first."
        ),
        steps=[
            "i = j = 0 on A and B",
            "lo = max(A[i].s, B[j].s); hi = min(A[i].e, B[j].e)",
            "If lo ≤ hi: emit [lo, hi] (closed)",
            "Advance the side with the smaller end",
            "Stop when either stream exhausts; measure i+j increases each step",
        ],
        input_kind="intervals_b",
        demo=demo_interval_intersection,
        trace_fn=trace_interval_intersection,
    ),
    Case(
        id="cat-madp-b2-free-busy-gap-extract-scan",
        band="B2",
        kind="pattern",
        category_id="merge-intervals",
        meta_ids=list(_META_MOTION_INV),
        title="Free-busy gap extract scan",
        problem=(
            "Given busy intervals and a horizon [H0, H1], merge busy then extract "
            "free gaps. Track prev_end as the free-region left edge while scanning "
            "merged busy. Universe may be [lo, hi] or [[lo, hi]] (intervals_b)."
        ),
        steps=[
            "Merge busy (sort by start + linear extend)",
            "prev_end = H0",
            "For each busy clipped to horizon: if cs > prev_end emit [prev_end, cs]",
            "Advance prev_end to max(prev_end, ce)",
            "If prev_end < H1 emit trailing free [prev_end, H1]",
        ],
        input_kind="intervals_b",
        demo=demo_free_gaps,
        trace_fn=trace_free_gaps,
    ),
    Case(
        id="cat-madp-b2-max-non-overlap-greedy-end-sort",
        band="B2",
        kind="pattern",
        category_id="merge-intervals",
        meta_ids=list(_META_MOTION_INV),
        title="Max non-overlap greedy end-sort",
        problem=(
            "Select the maximum number of mutually non-overlapping intervals. "
            "Greedy activity selection: sort by end ascending; take interval if "
            "start ≥ last_taken_end (touch allowed as non-overlap)."
        ),
        steps=[
            "Sort by end ascending (tie-break start)",
            "last_end = None; count = 0",
            "For each interval: if first take or s ≥ last_end → take; last_end = e",
            "Else skip (overlaps last taken)",
            "Return count; taken ends are non-decreasing",
        ],
        input_kind="intervals",
        demo=demo_max_non_overlap,
        trace_fn=trace_max_non_overlap,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-merge-intervals",
    band="B2",
    category_id="merge-intervals",
    title="Merge intervals",
    case_ids=[c.id for c in CASES],
    summary=(
        "Interval algebra on a line: sort-then-merge, three-zone insert, "
        "two-list intersection, free-gap extract, greedy max non-overlap. "
        "Pure-Python process demos only."
    ),
)
