"""Knowing-what-to-track B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/knowing-what-to-track/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (prefix, maps, running extrema)
# ---------------------------------------------------------------------------


def first_last_seen(a: list[int]) -> tuple[dict[int, int], dict[int, int]]:
    """Build first-seen and last-seen index maps in one pass."""
    first: dict[int, int] = {}
    last: dict[int, int] = {}
    for i, x in enumerate(a):
        if x not in first:
            first[x] = i
        last[x] = i
    return first, last


def span(a: list[int], x: int) -> int:
    """Width of first..last inclusive for x; 0 if absent."""
    first, last = first_last_seen(a)
    if x not in first:
        return 0
    return last[x] - first[x] + 1


def pair_count_sum_t(a: list[int], t: int) -> int:
    """Count pairs i<j with a[i]+a[j]==t using online freq of complements."""
    freq: dict[int, int] = {}
    ans = 0
    for x in a:
        need = t - x
        if need in freq:
            ans += freq[need]
        freq[x] = freq.get(x, 0) + 1
    return ans


def max_so_far_with_argmin(a: list[int]) -> list[int]:
    """After full scan: [maximum value, index of minimum]. Empty refuses.

    Returns a list (not tuple) for drilldeck assertability.
    """
    if not a:
        raise ValueError("empty domain refuse")
    mx = a[0]
    amin_i = 0
    for i in range(1, len(a)):
        if a[i] > mx:
            mx = a[i]
        if a[i] < a[amin_i]:
            amin_i = i
    return [mx, amin_i]


def count_subarrays_sum_k(a: list[int], k: int) -> int:
    """Number of subarrays with sum == k via prefix-count map."""
    count: dict[int, int] = {0: 1}
    pref = 0
    ans = 0
    for x in a:
        pref += x
        need = pref - k
        if need in count:
            ans += count[need]
        count[pref] = count.get(pref, 0) + 1
    return ans


def build_prefix(a: list[int]) -> list[int]:
    """P[0]=0; P[i+1] = sum(a[0:i+1]). Length n+1."""
    P = [0]
    for x in a:
        P.append(P[-1] + x)
    return P


def range_sum(P: list[int], L: int, R: int) -> int:
    """Sum a[L:R) via prefix; pre 0<=L<=R<=n."""
    if not (0 <= L <= R < len(P)):
        raise ValueError("bad range")
    return P[R] - P[L]


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_span(a: list[int], x: int) -> tuple[int, list[TraceEvent]]:
    """Step through first/last seen build then span for x."""
    events: list[TraceEvent] = []
    first: dict[int, int] = {}
    last: dict[int, int] = {}
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "val": None, "first": dict(first), "last": dict(last)},
            "init maps",
        )
    )
    for i, val in enumerate(a):
        if val not in first:
            first[val] = i
            note = "write-once first"
        else:
            note = "first skip"
        last[val] = i
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "val": val,
                    "first": dict(first),
                    "last": dict(last),
                },
                note + " · last update",
            )
        )
    if x not in first:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"x": x, "span": 0, "first_x": None, "last_x": None},
                "absent → 0",
            )
        )
        return 0, events
    result = last[x] - first[x] + 1
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "x": x,
                "span": result,
                "first_x": first[x],
                "last_x": last[x],
            },
            "span = last-first+1",
        )
    )
    return result, events


def trace_pair_count_sum_t(
    a: list[int], t: int
) -> tuple[int, list[TraceEvent]]:
    """Step through online complement-freq pair count."""
    events: list[TraceEvent] = []
    freq: dict[int, int] = {}
    ans = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"x": None, "need": None, "ans": ans, "freq": dict(freq)},
            "init freq",
        )
    )
    for x in a:
        need = t - x
        hit = freq.get(need, 0)
        ans += hit
        freq[x] = freq.get(x, 0) + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "need": need,
                    "hit": hit,
                    "ans": ans,
                    "freq": dict(freq),
                },
                "query then write",
            )
        )
    return ans, events


def trace_max_so_far_with_argmin(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step through running max + argmin index."""
    events: list[TraceEvent] = []
    if not a:
        events.append(
            TraceEvent(
                0,
                {"i": None, "mx": None, "amin_i": None},
                "empty refuse",
            )
        )
        raise ValueError("empty domain refuse")
    mx = a[0]
    amin_i = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": 0, "val": a[0], "mx": mx, "amin_i": amin_i},
            "init from a[0]",
        )
    )
    for i in range(1, len(a)):
        val = a[i]
        notes: list[str] = []
        if val > mx:
            mx = val
            notes.append("update mx")
        if val < a[amin_i]:
            amin_i = i
            notes.append("update argmin")
        if not notes:
            notes.append("no change")
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "val": val, "mx": mx, "amin_i": amin_i},
                " · ".join(notes),
            )
        )
    return [mx, amin_i], events


def trace_count_subarrays_sum_k(
    a: list[int], k: int
) -> tuple[int, list[TraceEvent]]:
    """Step through prefix-count map subarray hits."""
    events: list[TraceEvent] = []
    count: dict[int, int] = {0: 1}
    pref = 0
    ans = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "pref": pref,
                "need": None,
                "ans": ans,
                "count": dict(count),
            },
            "seed count[0]=1",
        )
    )
    for x in a:
        pref += x
        need = pref - k
        hit = count.get(need, 0)
        ans += hit
        count[pref] = count.get(pref, 0) + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "pref": pref,
                    "need": need,
                    "hit": hit,
                    "ans": ans,
                    "count": dict(count),
                },
                "query pref-k then write",
            )
        )
    return ans, events


def trace_build_prefix(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through prefix array build P[0]=0, P[i+1]=sum(a[0:i+1])."""
    events: list[TraceEvent] = []
    P = [0]
    step = 0
    events.append(
        TraceEvent(step, {"i": None, "x": None, "P": list(P)}, "P=[0]")
    )
    for i, x in enumerate(a):
        P.append(P[-1] + x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "P": list(P)},
                "append running sum",
            )
        )
    return P, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_span() -> int:
    a = [1, 2, 1, 3, 2, 1]
    f, last = first_last_seen(a)
    assert f[1] == 0 and last[1] == 5
    assert f[2] == 1 and last[2] == 4
    result = span(a, 1)
    assert result == 6
    assert span(a, 9) == 0
    assert first_last_seen([]) == ({}, {})
    return result


def demo_pair_count_sum_t() -> int:
    result = pair_count_sum_t([1, 5, 3, 3, 3], 6)
    assert result == 4  # 1+5, and C(3,2)=3
    assert pair_count_sum_t([2, 7, 11, 15], 9) == 1
    assert pair_count_sum_t([1, 2, 3], 100) == 0
    assert pair_count_sum_t([], 0) == 0
    return result


def demo_max_so_far_with_argmin() -> list[int]:
    result = max_so_far_with_argmin([3, 1, 4, 1, 5])
    assert result == [5, 1]
    assert max_so_far_with_argmin([7]) == [7, 0]
    assert max_so_far_with_argmin([2, 2, 2]) == [2, 0]
    try:
        max_so_far_with_argmin([])
        assert False, "expected ValueError on empty"
    except ValueError:
        pass
    return result


def demo_count_subarrays_sum_k() -> int:
    result = count_subarrays_sum_k([1, 1, 1], 2)
    assert result == 2
    assert count_subarrays_sum_k([1, 2, 3], 3) == 2
    assert count_subarrays_sum_k([1, -1, 0], 0) == 3
    assert count_subarrays_sum_k([], 0) == 0
    return result


def demo_build_prefix() -> list[int]:
    a = [2, 3, 5, 7]
    P = build_prefix(a)
    assert P == [0, 2, 5, 10, 17]
    assert range_sum(P, 0, 4) == 17
    assert range_sum(P, 1, 3) == 8
    assert range_sum(P, 2, 2) == 0
    assert build_prefix([]) == [0]
    return P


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
        id="cat-madp-b2-first-last-seen-index-map",
        band="B2",
        kind="pattern",
        category_id="knowing-what-to-track",
        meta_ids=list(_META_MOTION_ADT),
        title="First last seen index map",
        problem=(
            "One pass builds first-seen (write-once) and last-seen (always) index "
            "maps. Demo: span(a, x) = last[x]−first[x]+1, or 0 if absent."
        ),
        steps=[
            "Empty first/last maps",
            "If x not in first: first[x]=i",
            "last[x]=i always",
            "span = last−first+1 (0 if absent)",
            "Invariant: first write-once; last is rightmost index",
        ],
        input_kind="array_x",
        demo=demo_span,
        trace_fn=trace_span,
    ),
    Case(
        id="cat-madp-b2-freq-complement-pair-track",
        band="B2",
        kind="pattern",
        category_id="knowing-what-to-track",
        meta_ids=list(_META_MOTION_INV),
        title="Freq complement pair track",
        problem=(
            "Count pairs i<j with sum t by online freq of complements among prior "
            "indices. Query then write order."
        ),
        steps=[
            "freq empty",
            "For each x: ans += freq[t−x]",
            "freq[x]++",
            "Order is query then write",
            "Emit ans",
        ],
        input_kind="pair_sum",
        demo=demo_pair_count_sum_t,
        trace_fn=trace_pair_count_sum_t,
    ),
    Case(
        id="cat-madp-b2-max-so-far-with-argmin-index",
        band="B2",
        kind="pattern",
        category_id="knowing-what-to-track",
        meta_ids=list(_META_MOTION_ADT),
        title="Max so far with argmin index",
        problem=(
            "Single pass returns global max value and index of minimum (first on "
            "ties); empty refuses. Returns [max_val, argmin_idx] list."
        ),
        steps=[
            "Init mx, amin_i from a[0]",
            "Scan i=1..n−1",
            "Update mx on >; update amin_i on strict <",
            "Refuse n=0",
            "Return [mx, amin_i]",
        ],
        input_kind="array_only",
        demo=demo_max_so_far_with_argmin,
        trace_fn=trace_max_so_far_with_argmin,
    ),
    Case(
        id="cat-madp-b2-prefix-count-map-subarray-hit",
        band="B2",
        kind="pattern",
        category_id="knowing-what-to-track",
        meta_ids=list(_META_MOTION_ADT),
        title="Prefix count map subarray hit",
        problem=(
            "Count subarrays with sum k; map prefix→count; query pref−k before "
            "write. Seed count[0]=1 for prefixes from start."
        ),
        steps=[
            "count={0:1}; pref=0",
            "pref += x",
            "ans += count.get(pref−k, 0)",
            "count[pref]++",
            "Return ans",
        ],
        input_kind="array_k",
        demo=demo_count_subarrays_sum_k,
        trace_fn=trace_count_subarrays_sum_k,
    ),
    Case(
        id="cat-madp-b2-running-prefix-sum-build-query",
        band="B2",
        kind="pattern",
        category_id="knowing-what-to-track",
        meta_ids=list(_META_MOTION_INV),
        title="Running prefix sum build query",
        problem=(
            "Build prefix array P with P[0]=0; range sum on half-open [L,R) is "
            "P[R]−P[L]. Demo returns full P (array_only); queries checked in demo."
        ),
        steps=[
            "P=[0]",
            "Append running sum for each a[i]",
            "Query P[R]−P[L] for half-open [L,R)",
            "Empty a → P=[0] only",
            "Emit P length n+1",
        ],
        input_kind="array_only",
        demo=demo_build_prefix,
        trace_fn=trace_build_prefix,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-knowing-what-to-track",
    band="B2",
    category_id="knowing-what-to-track",
    title="Knowing what to track",
    case_ids=[c.id for c in CASES],
    summary=(
        "Maintain the right state on a linear scan: prefix sums, first/last maps, "
        "complement freq, running max+argmin. Pure-Python demos only."
    ),
)
