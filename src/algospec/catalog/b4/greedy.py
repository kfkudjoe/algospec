"""Greedy B4: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b4/greedy/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _pack_cap_vw(
    streams: list[list[int]],
) -> tuple[int, list[int], list[int]]:
    """lists kind: stream0=[cap], rest=[v, w] pairs → (cap, values, weights)."""
    if not streams:
        return 0, [], []
    head = streams[0]
    cap = int(head[0]) if head else 0
    values: list[int] = []
    weights: list[int] = []
    for s in streams[1:]:
        if len(s) >= 2:
            values.append(int(s[0]))
            weights.append(int(s[1]))
    return cap, values, weights


def _sort_indices_by_end(intervals: list[list[int]]) -> list[int]:
    """Insertion-sort indices by (end, start) ascending — pure process, no bisect."""
    n = len(intervals)
    order = list(range(n))
    for i in range(1, n):
        j = i
        while j > 0:
            a = intervals[order[j - 1]]
            b = intervals[order[j]]
            if (a[1], a[0]) <= (b[1], b[0]):
                break
            order[j - 1], order[j] = order[j], order[j - 1]
            j -= 1
    return order


# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def activity_select_count(intervals: list[list[int]]) -> int:
    """Max non-overlapping activities via earliest-finish greedy (count).

    Pre:  intervals [start, end] with start <= end (closed).
    Post: maximum cardinality of a non-overlapping subset.
    Policy: touch allowed (start == last_end is OK).
    """
    n = len(intervals)
    if n == 0:
        return 0
    order = _sort_indices_by_end(intervals)
    count = 0
    last_end: int | None = None
    for idx in order:
        s, e = intervals[idx][0], intervals[idx][1]
        if last_end is None or s >= last_end:
            count += 1
            last_end = e
    return count


def max_activities_by_exchange_shape(
    intervals: list[list[int]],
) -> list[list[int]]:
    """Max non-overlapping subset via earliest-end greedy (exchange-safe).

    Pre/Post as activity_select_count, but returns one maximum subset.
    """
    n = len(intervals)
    if n == 0:
        return []
    order = _sort_indices_by_end(intervals)
    taken: list[list[int]] = []
    last_end: int | None = None
    for idx in order:
        s, e = intervals[idx][0], intervals[idx][1]
        if last_end is None or s >= last_end:
            taken.append([s, e])
            last_end = e
    return taken


def boats_to_save(weights: list[int], limit: int) -> int:
    """Min boats: at most 2 people, total weight <= limit.

    Pre:  every weight in 1..limit; limit >= 1 (empty weights OK).
    Post: minimum boat count under the two-per-boat rule.
    Process: sort by weight, then irrevocable lo/hi commits.
    """
    n = len(weights)
    if n == 0:
        return 0
    w = list(weights)
    for i in range(1, n):
        j = i
        while j > 0 and w[j - 1] > w[j]:
            w[j - 1], w[j] = w[j], w[j - 1]
            j -= 1

    lo, hi = 0, n - 1
    boats = 0
    while lo <= hi:
        if lo < hi and w[lo] + w[hi] <= limit:
            lo += 1
        hi -= 1
        boats += 1
    return boats


def fractional_knapsack(
    values: list[float], weights: list[float], capacity: float
) -> float:
    """Max value with fractional takes allowed (density greedy).

    Pre:  len(values)==len(weights); weights[i] > 0; capacity >= 0.
    Post: maximum attainable value (float).
    """
    n = len(values)
    if n == 0 or capacity <= 0:
        return 0.0

    rows: list[tuple[float, float, float]] = []
    for i in range(n):
        rows.append((values[i] / weights[i], values[i], weights[i]))

    for i in range(1, n):
        j = i
        while j > 0 and rows[j - 1][0] < rows[j][0]:
            rows[j - 1], rows[j] = rows[j], rows[j - 1]
            j -= 1

    rem = float(capacity)
    total = 0.0
    for dens, val, wt in rows:
        if rem <= 0:
            break
        if wt <= rem:
            total += val
            rem -= wt
        else:
            total += dens * rem
            rem = 0.0
    return total


def fractional_knapsack_lists(streams: list[list[int]]) -> float:
    """CLI (lists): stream0=[cap], rest=[v, w] pairs → fractional knapsack value."""
    cap, values, weights = _pack_cap_vw(streams)
    return fractional_knapsack(
        [float(v) for v in values],
        [float(w) for w in weights],
        float(cap),
    )


def density_greedy_01(
    values: list[int], weights: list[int], capacity: int
) -> int:
    """0/1 pack by density; may be suboptimal (process under test as failer)."""
    n = len(values)
    rows = [(values[i] / weights[i], values[i], weights[i]) for i in range(n)]
    for i in range(1, n):
        j = i
        while j > 0 and rows[j - 1][0] < rows[j][0]:
            rows[j - 1], rows[j] = rows[j], rows[j - 1]
            j -= 1
    rem = capacity
    total = 0
    for _d, v, w in rows:
        if w <= rem:
            total += v
            rem -= w
    return total


def knapsack_01_dp(
    values: list[int], weights: list[int], capacity: int
) -> int:
    """True 0/1 optimum via 1D DP (capacity reverse walk per item)."""
    if capacity < 0:
        return 0
    dp = [0] * (capacity + 1)
    n = len(values)
    for i in range(n):
        v, w = values[i], weights[i]
        for c in range(capacity, w - 1, -1):
            cand = dp[c - w] + v
            if cand > dp[c]:
                dp[c] = cand
    return dp[capacity]


def greedy_fail_witness(streams: list[list[int]]) -> list[int]:
    """CLI (lists): stream0=[cap], rest=[v,w] → [density_greedy_01, knapsack_01_dp]."""
    cap, values, weights = _pack_cap_vw(streams)
    g = density_greedy_01(values, weights, cap)
    opt = knapsack_01_dp(values, weights, cap)
    return [g, opt]


# ---------------------------------------------------------------------------
# Trace steppers (result must match CLI primary solvers)
# ---------------------------------------------------------------------------


def trace_activity_select_count(
    intervals: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    """Step through earliest-finish activity selection (count)."""
    events: list[TraceEvent] = []
    step = 0
    n = len(intervals)
    events.append(
        TraceEvent(step, {"n": n, "intervals": [list(x) for x in intervals]}, "init")
    )
    if n == 0:
        return 0, events
    order = _sort_indices_by_end(intervals)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"order": list(order), "ends": [intervals[i][1] for i in order]},
            "sort by end",
        )
    )
    count = 0
    last_end: int | None = None
    for idx in order:
        s, e = intervals[idx][0], intervals[idx][1]
        take = last_end is None or s >= last_end
        if take:
            count += 1
            last_end = e
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "idx": idx,
                    "interval": [s, e],
                    "take": take,
                    "count": count,
                    "last_end": last_end,
                },
                "take" if take else "skip overlap",
            )
        )
    return count, events


def trace_boats_to_save(
    weights: list[int], limit: int
) -> tuple[int, list[TraceEvent]]:
    """Step through sort + irrevocable lo/hi boat commits."""
    events: list[TraceEvent] = []
    step = 0
    n = len(weights)
    events.append(
        TraceEvent(step, {"weights": list(weights), "limit": limit}, "init")
    )
    if n == 0:
        return 0, events
    w = list(weights)
    for i in range(1, n):
        j = i
        while j > 0 and w[j - 1] > w[j]:
            w[j - 1], w[j] = w[j], w[j - 1]
            j -= 1
    step += 1
    events.append(TraceEvent(step, {"sorted": list(w)}, "sort ascending"))
    lo, hi = 0, n - 1
    boats = 0
    while lo <= hi:
        paired = lo < hi and w[lo] + w[hi] <= limit
        note = "pair light+heavy" if paired else "heavy alone"
        if paired:
            lo += 1
        hi -= 1
        boats += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "boats": boats, "paired": paired},
                note,
            )
        )
    return boats, events


def trace_fractional_knapsack_lists(
    streams: list[list[int]],
) -> tuple[float, list[TraceEvent]]:
    """Step through density-order fractional pack from lists packing."""
    events: list[TraceEvent] = []
    step = 0
    cap, values, weights = _pack_cap_vw(streams)
    events.append(
        TraceEvent(
            step,
            {"cap": cap, "values": list(values), "weights": list(weights)},
            "unpack lists",
        )
    )
    n = len(values)
    if n == 0 or cap <= 0:
        return 0.0, events
    rows: list[tuple[float, float, float]] = []
    for i in range(n):
        rows.append((values[i] / weights[i], float(values[i]), float(weights[i])))
    for i in range(1, n):
        j = i
        while j > 0 and rows[j - 1][0] < rows[j][0]:
            rows[j - 1], rows[j] = rows[j], rows[j - 1]
            j -= 1
    step += 1
    events.append(
        TraceEvent(
            step,
            {"densities": [r[0] for r in rows]},
            "sort density desc",
        )
    )
    rem = float(cap)
    total = 0.0
    for dens, val, wt in rows:
        if rem <= 0:
            break
        if wt <= rem:
            total += val
            rem -= wt
            note = "take whole"
        else:
            total += dens * rem
            rem = 0.0
            note = "fractional fill"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"dens": dens, "val": val, "wt": wt, "rem": rem, "total": total},
                note,
            )
        )
    return total, events


def trace_greedy_fail_witness(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    """Step through density greedy vs DP opt on witness packing."""
    events: list[TraceEvent] = []
    step = 0
    cap, values, weights = _pack_cap_vw(streams)
    events.append(
        TraceEvent(
            step,
            {"cap": cap, "values": list(values), "weights": list(weights)},
            "unpack lists",
        )
    )
    g = density_greedy_01(values, weights, cap)
    step += 1
    events.append(TraceEvent(step, {"greedy": g}, "density 0/1 greedy"))
    opt = knapsack_01_dp(values, weights, cap)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"greedy": g, "opt": opt, "fails": g < opt},
            "0/1 DP opt; witness if greedy < opt",
        )
    )
    return [g, opt], events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg; full KB asserts)
# ---------------------------------------------------------------------------


def _approx(a: float, b: float, eps: float = 1e-9) -> bool:
    return abs(a - b) <= eps


def demo_exchange_argument() -> int:
    assert max_activities_by_exchange_shape([]) == []
    assert max_activities_by_exchange_shape([[1, 2]]) == [[1, 2]]
    got = max_activities_by_exchange_shape([[1, 4], [2, 3], [3, 5], [0, 6]])
    assert len(got) == 2
    assert got == [[2, 3], [3, 5]]
    assert len(max_activities_by_exchange_shape([[1, 2], [2, 3], [3, 4]])) == 3
    assert len(max_activities_by_exchange_shape([[1, 10], [2, 3], [4, 5], [6, 7]])) == 3
    # CLI primary: count
    result = activity_select_count([[1, 4], [2, 3], [3, 5], [0, 6]])
    assert result == 2
    assert activity_select_count([]) == 0
    assert activity_select_count([[1, 2], [2, 3], [3, 4]]) == 3
    return result


def demo_boats_to_save() -> int:
    assert boats_to_save([], 10) == 0
    assert boats_to_save([1, 2], 3) == 1
    result = boats_to_save([3, 2, 2, 1], 3)
    assert result == 3
    assert boats_to_save([3, 5, 3, 4], 5) == 4
    assert boats_to_save([5], 5) == 1
    assert boats_to_save([1, 1, 1, 1], 2) == 2
    return result


def demo_earliest_finish() -> int:
    assert activity_select_count([]) == 0
    assert activity_select_count([[1, 2]]) == 1
    classic = [
        [1, 4],
        [3, 5],
        [0, 6],
        [5, 7],
        [3, 9],
        [5, 9],
        [6, 10],
        [8, 11],
        [8, 12],
        [2, 14],
        [12, 16],
    ]
    result = activity_select_count(classic)
    assert result == 4
    assert activity_select_count([[1, 2], [2, 3], [3, 4]]) == 3
    assert activity_select_count([[1, 100], [2, 3], [4, 5]]) == 2
    return result


def demo_fractional_knapsack() -> float:
    assert _approx(fractional_knapsack([], [], 10), 0.0)
    assert _approx(fractional_knapsack([60, 100, 120], [10, 20, 30], 50), 240.0)
    assert _approx(fractional_knapsack([10], [5], 2), 4.0)
    assert _approx(fractional_knapsack([10, 20], [2, 5], 0), 0.0)
    assert _approx(fractional_knapsack([30, 20, 10], [10, 5, 5], 10), 35.0)
    # CLI lists packing: [cap] | [v,w] | ...
    result = fractional_knapsack_lists(
        [[50], [60, 10], [100, 20], [120, 30]]
    )
    assert _approx(result, 240.0)
    return result


def demo_greedy_fail_witness() -> list[int]:
    values = [60, 100, 120]
    weights = [10, 20, 30]
    cap = 50
    g = density_greedy_01(values, weights, cap)
    opt = knapsack_01_dp(values, weights, cap)
    assert g == 160
    assert opt == 220
    assert g < opt
    assert density_greedy_01([10], [5], 5) == knapsack_01_dp([10], [5], 5) == 10
    assert density_greedy_01([], [], 10) == knapsack_01_dp([], [], 10) == 0
    assert knapsack_01_dp([1, 2, 3], [4, 5, 6], 3) == 0
    result = greedy_fail_witness([[50], [60, 10], [100, 20], [120, 30]])
    assert result == [160, 220]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_OPT_INV = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-invariant-progress",
]
_META_OPT_RES = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-resource-model",
]
_META_OPT_MOTION = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-iterative-motion",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b4-exchange-argument-local-to-global",
        band="B4",
        kind="pattern",
        category_id="greedy",
        meta_ids=list(_META_OPT_INV),
        title="Exchange argument local to global",
        problem=(
            "Select a maximum-cardinality set of non-overlapping closed intervals "
            "by always taking the feasible interval with earliest end. Correctness: "
            "any optimal that disagrees can exchange its first differing pick for "
            "the greedy pick without losing feasibility or size. CLI: count."
        ),
        steps=[
            "Sort intervals by end ascending (tie-break start)",
            "Greedy scan: take if start >= last_taken_end",
            "Exchange pin: first differ index — OPT end >= greedy end",
            "Replace OPT's with greedy's → still feasible, |O| preserved",
            "CLI primary returns cardinality (int)",
        ],
        input_kind="intervals",
        demo=demo_exchange_argument,
        trace_fn=trace_activity_select_count,
    ),
    Case(
        id="cat-madp-b4-sort-key-then-irrevocable-commit",
        band="B4",
        kind="pattern",
        category_id="greedy",
        meta_ids=list(_META_OPT_RES),
        title="Sort key then irrevocable commit",
        problem=(
            "One sort by weight, then a single lo/hi pass that commits each boat "
            "assignment forever (no backtrack). Pair lightest remaining with "
            "heaviest that still fits limit; each seat is irrevocable."
        ),
        steps=[
            "Copy weights; sort ascending",
            "lo, hi cursors at ends",
            "Always seat hi (heaviest remaining) on a new boat",
            "If w[lo]+w[hi] <= limit: also seat lo; lo++",
            "Always hi--; boats++; no reordering after sort",
        ],
        input_kind="array_k",
        demo=demo_boats_to_save,
        trace_fn=trace_boats_to_save,
    ),
    Case(
        id="cat-madp-b4-earliest-finish-leaves-max-room",
        band="B4",
        kind="pattern",
        category_id="greedy",
        meta_ids=list(_META_OPT_MOTION),
        title="Earliest finish leaves max room",
        problem=(
            "Classic activity selection: maximize number of non-overlapping "
            "activities. The activity that finishes first among remaining "
            "feasible options leaves maximum room for the rest. Sort by end; "
            "scan once."
        ),
        steps=[
            "Sort by finish time ascending",
            "last_end = −∞; count = 0",
            "For each activity: if start >= last_end → take; last_end = end",
            "Return count",
            "Teaching focus: earliest-finish room (same shell as interval max-non-overlap)",
        ],
        input_kind="intervals",
        demo=demo_earliest_finish,
        trace_fn=trace_activity_select_count,
    ),
    Case(
        id="cat-madp-b4-density-order-fractional-fill",
        band="B4",
        kind="pattern",
        category_id="greedy",
        meta_ids=list(_META_OPT_RES),
        title="Density order fractional fill",
        problem=(
            "Fractional knapsack: items may be taken in any real fraction in [0,1]. "
            "Sort by value/weight density descending, pack whole items while capacity "
            "remains, then one fractional fill of the next item. CLI lists: "
            "stream0=[cap], rest=[v,w] pairs → float value."
        ),
        steps=[
            "Build (density, value, weight) rows; sort density desc",
            "rem = capacity; total = 0",
            "For each item: if weight <= rem → take all; rem −= w; total += v",
            "Else: total += density * rem; rem = 0; break",
            "Return total value (float OK)",
        ],
        input_kind="lists",
        demo=demo_fractional_knapsack,
        trace_fn=trace_fractional_knapsack_lists,
    ),
    Case(
        id="cat-madp-b4-greedy-choice-fail-counterexample",
        band="B4",
        kind="pattern",
        category_id="greedy",
        meta_ids=list(_META_OPT_RES),
        title="Greedy choice fail counterexample",
        problem=(
            "Exhibit a witness where density-order 0/1 packing is suboptimal, and "
            "compute the true optimum with a small DP. Fractional permission was "
            "essential in the sibling; drop it → greedy choice property fails. "
            "CLI lists: stream0=[cap], rest=[v,w] → [greedy, opt]."
        ),
        steps=[
            "Instance: capacity W; items with high density that leave bad residual",
            "Greedy 0/1: sort density desc; take whole if fits; never fraction",
            "Optimal 0/1 via reverse-walk DP",
            "Assert greedy_value < opt_value on the witness",
            "Teaching exit: when fail → DP / search, not try another sort",
        ],
        input_kind="lists",
        demo=demo_greedy_fail_witness,
        trace_fn=trace_greedy_fail_witness,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b4-greedy",
    band="B4",
    category_id="greedy",
    title="Greedy",
    case_ids=[c.id for c in CASES],
    summary=(
        "Exchange-proof activity select, sort-then-irrevocable boats, earliest "
        "finish, density fractional knapsack, and 0/1 density-greedy fail CE."
    ),
)
