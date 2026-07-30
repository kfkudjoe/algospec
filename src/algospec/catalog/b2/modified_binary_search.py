"""Modified binary search B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/modified-binary-search/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled half-open / first-true / peak / rotated)
# ---------------------------------------------------------------------------


def binary_find(a: list[int], target: int) -> int:
    """Index of target in sorted a, or -1. Half-open [lo, hi) invariant."""
    lo = 0
    hi = len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] < target:
            lo = mid + 1
        elif a[mid] > target:
            hi = mid
        else:
            return mid
    return -1


def first_ge(a: list[int], x: int) -> int:
    """First index i with a[i] >= x, or n if none. Pre: a nondecreasing."""
    lo = 0
    hi = len(a)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] >= x:
            hi = mid
        else:
            lo = mid + 1
    return lo


def find_peak_index(a: list[int]) -> int:
    """Index of a peak: a[i] >= neighbors (ends use one side). Pre: n >= 1."""
    n = len(a)
    if n == 0:
        raise ValueError("empty")
    lo = 0
    hi = n - 1
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if a[mid] < a[mid + 1]:
            lo = mid + 1
        else:
            hi = mid
    return lo


def search_rotated(a: list[int], target: int) -> int:
    """Index of target in rotated sorted distinct array, or -1."""
    lo = 0
    hi = len(a) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if a[mid] == target:
            return mid
        if a[lo] <= a[mid]:
            if a[lo] <= target < a[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            if a[mid] < target <= a[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


def min_max_load(weights: list[int], k: int) -> int:
    """Min possible max sum when splitting weights into ≤ k contiguous parts."""
    n = len(weights)
    if n == 0:
        return 0

    def feasible(cap: int) -> bool:
        parts = 1
        acc = 0
        for x in weights:
            if x > cap:
                return False
            if acc + x <= cap:
                acc += x
            else:
                parts += 1
                acc = x
                if parts > k:
                    return False
        return True

    lo = 0
    hi = 0
    for x in weights:
        if x > lo:
            lo = x
        hi += x
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_binary_find(
    a: list[int], target: int
) -> tuple[int, list[TraceEvent]]:
    """Step through half-open [lo, hi) binary find."""
    events: list[TraceEvent] = []
    lo = 0
    hi = len(a)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "mid": None, "a_mid": None},
            "init [lo,hi)",
        )
    )
    while lo < hi:
        mid = lo + (hi - lo) // 2
        a_mid = a[mid]
        if a_mid < target:
            note = "a[mid]<t → lo=mid+1"
            lo = mid + 1
        elif a_mid > target:
            note = "a[mid]>t → hi=mid"
            hi = mid
        else:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"lo": lo, "hi": hi, "mid": mid, "a_mid": a_mid},
                    "found",
                )
            )
            return mid, events
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "mid": mid, "a_mid": a_mid},
                note,
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "mid": None, "a_mid": None},
            "absent → -1",
        )
    )
    return -1, events


def trace_first_ge(a: list[int], x: int) -> tuple[int, list[TraceEvent]]:
    """Step through first-true lower bound a[i] >= x."""
    events: list[TraceEvent] = []
    lo = 0
    hi = len(a)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "mid": None, "a_mid": None, "pred": None},
            "init first-true",
        )
    )
    while lo < hi:
        mid = lo + (hi - lo) // 2
        a_mid = a[mid]
        pred = a_mid >= x
        if pred:
            note = "pred True → hi=mid"
            hi = mid
        else:
            note = "pred False → lo=mid+1"
            lo = mid + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "lo": lo,
                    "hi": hi,
                    "mid": mid,
                    "a_mid": a_mid,
                    "pred": pred,
                },
                note,
            )
        )
    return lo, events


def trace_find_peak_index(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through peak neighbor climb."""
    events: list[TraceEvent] = []
    n = len(a)
    if n == 0:
        events.append(
            TraceEvent(0, {"lo": None, "hi": None, "mid": None}, "empty refuse")
        )
        raise ValueError("empty")
    lo = 0
    hi = n - 1
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "lo": lo,
                "hi": hi,
                "mid": None,
                "a_mid": None,
                "a_mid1": None,
            },
            "init peak",
        )
    )
    while lo < hi:
        mid = lo + (hi - lo) // 2
        a_mid = a[mid]
        a_mid1 = a[mid + 1]
        if a_mid < a_mid1:
            note = "rising → lo=mid+1"
            lo = mid + 1
        else:
            note = "non-ascent → hi=mid"
            hi = mid
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "lo": lo,
                    "hi": hi,
                    "mid": mid,
                    "a_mid": a_mid,
                    "a_mid1": a_mid1,
                },
                note,
            )
        )
    return lo, events


def trace_search_rotated(
    a: list[int], target: int
) -> tuple[int, list[TraceEvent]]:
    """Step through rotated sorted half-pick search."""
    events: list[TraceEvent] = []
    lo = 0
    hi = len(a) - 1
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "lo": lo,
                "hi": hi,
                "mid": None,
                "a_mid": None,
                "left_sorted": None,
            },
            "init rotated",
        )
    )
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        a_mid = a[mid]
        if a_mid == target:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "lo": lo,
                        "hi": hi,
                        "mid": mid,
                        "a_mid": a_mid,
                        "left_sorted": None,
                    },
                    "found",
                )
            )
            return mid, events
        left_sorted = a[lo] <= a_mid
        if left_sorted:
            if a[lo] <= target < a_mid:
                note = "left sorted · t in range → hi=mid-1"
                hi = mid - 1
            else:
                note = "left sorted · t out → lo=mid+1"
                lo = mid + 1
        else:
            if a_mid < target <= a[hi]:
                note = "right sorted · t in range → lo=mid+1"
                lo = mid + 1
            else:
                note = "right sorted · t out → hi=mid-1"
                hi = mid - 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "lo": lo,
                    "hi": hi,
                    "mid": mid,
                    "a_mid": a_mid,
                    "left_sorted": left_sorted,
                },
                note,
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "lo": lo,
                "hi": hi,
                "mid": None,
                "a_mid": None,
                "left_sorted": None,
            },
            "absent → -1",
        )
    )
    return -1, events


def trace_min_max_load(
    weights: list[int], k: int
) -> tuple[int, list[TraceEvent]]:
    """Step through answer-space feasibility binary search."""
    events: list[TraceEvent] = []
    n = len(weights)
    if n == 0:
        events.append(
            TraceEvent(0, {"lo": 0, "hi": 0, "mid": None, "feas": None}, "empty → 0")
        )
        return 0, events

    def feasible(cap: int) -> bool:
        parts = 1
        acc = 0
        for x in weights:
            if x > cap:
                return False
            if acc + x <= cap:
                acc += x
            else:
                parts += 1
                acc = x
                if parts > k:
                    return False
        return True

    lo = 0
    hi = 0
    for x in weights:
        if x > lo:
            lo = x
        hi += x
    step = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "mid": None, "feas": None},
            "init answer-space",
        )
    )
    while lo < hi:
        mid = lo + (hi - lo) // 2
        feas = feasible(mid)
        if feas:
            note = "feasible → hi=mid"
            hi = mid
        else:
            note = "infeasible → lo=mid+1"
            lo = mid + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "mid": mid, "feas": feas},
                note,
            )
        )
    return lo, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_binary_find() -> int:
    result = binary_find([1, 3, 5, 7, 9], 7)
    assert result == 3
    assert binary_find([1, 3, 5, 7, 9], 2) == -1
    assert binary_find([], 1) == -1
    assert binary_find([4], 4) == 0
    assert binary_find([1, 1, 1], 1) in (0, 1, 2)
    return result


def demo_first_ge() -> int:
    result = first_ge([1, 3, 3, 5, 8], 3)
    assert result == 1
    assert first_ge([1, 3, 3, 5, 8], 9) == 5
    assert first_ge([1, 3, 3, 5, 8], 0) == 0
    assert first_ge([], 1) == 0
    return result


def demo_find_peak_index() -> int:
    result = find_peak_index([1, 2, 3, 1])
    assert result == 2

    def is_peak(arr: list[int], i: int) -> bool:
        n = len(arr)
        left_ok = (i == 0) or (arr[i] >= arr[i - 1])
        right_ok = (i == n - 1) or (arr[i] >= arr[i + 1])
        return left_ok and right_ok

    for arr in [[1, 2, 3, 1], [1, 2, 1, 3, 5, 6, 4], [1], [2, 1], [1, 2]]:
        i = find_peak_index(arr)
        assert is_peak(arr, i)
    return result


def demo_search_rotated() -> int:
    result = search_rotated([4, 5, 6, 7, 0, 1, 2], 0)
    assert result == 4
    assert search_rotated([4, 5, 6, 7, 0, 1, 2], 3) == -1
    assert search_rotated([1], 1) == 0
    assert search_rotated([1, 3], 3) == 1
    assert search_rotated([3, 1], 1) == 1
    assert search_rotated([], 1) == -1
    return result


def demo_min_max_load() -> int:
    result = min_max_load([7, 2, 5, 10, 8], 2)
    assert result == 18  # [7,2,5] | [10,8]
    assert min_max_load([1, 2, 3, 4], 1) == 10
    assert min_max_load([1, 2, 3, 4], 4) == 4
    assert min_max_load([5], 1) == 5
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
_META_MOTION_INV_RES = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
    "note-madp-meta-resource-model",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-half-open-lo-hi-invariant-pin",
        band="B2",
        kind="pattern",
        category_id="modified-binary-search",
        meta_ids=list(_META_MOTION_ADT),
        title="Half-open lo/hi invariant pin",
        problem=(
            "Search target in sorted ascending array using half-open range [lo, hi). "
            "I: if target present, it lies in a[lo:hi). Return index or −1. "
            "No bisect module."
        ),
        steps=[
            "Pin lo=0, hi=n on sorted array",
            "While lo < hi: mid = lo + (hi−lo)//2",
            "a[mid] < t → lo = mid+1; a[mid] > t → hi = mid; else return mid",
            "Exit lo≥hi → −1",
            "Invariant: target, if present, is always in a[lo:hi)",
        ],
        input_kind="pair_sum",
        demo=demo_binary_find,
        trace_fn=trace_binary_find,
    ),
    Case(
        id="cat-madp-b2-first-true-predicate-bisect",
        band="B2",
        kind="pattern",
        category_id="modified-binary-search",
        meta_ids=list(_META_MOTION_INV),
        title="First-true predicate bisect",
        problem=(
            "Given monotone predicate F…F T…T on indices, return smallest i with "
            "p(i), or n if none. Demo: first_ge — first index with a[i] >= x. "
            "Manual lower_bound — no bisect."
        ),
        steps=[
            "lo=0, hi=n (answer in [lo, hi])",
            "While lo < hi: mid = lo+(hi−lo)//2",
            "If a[mid] >= x: hi = mid else lo = mid+1",
            "Return lo as first true / lower bound",
            "I: all j < lo are False; all j ≥ hi are True (or past end)",
        ],
        input_kind="pair_sum",
        demo=demo_first_ge,
        trace_fn=trace_first_ge,
    ),
    Case(
        id="cat-madp-b2-peak-neighbor-climb-mid",
        band="B2",
        kind="pattern",
        category_id="modified-binary-search",
        meta_ids=list(_META_MOTION_INV),
        title="Peak neighbor climb mid",
        problem=(
            "Return index of a peak element (a[i] ≥ neighbors; ends have one "
            "neighbor). Climb toward the strictly larger neighbor from mid so a "
            "peak remains in the kept side."
        ),
        steps=[
            "lo=0, hi=n−1",
            "While lo < hi: mid = lo+(hi−lo)//2",
            "If a[mid] < a[mid+1]: lo = mid+1 else hi = mid",
            "Return lo (a peak)",
            "I: a peak exists in [lo, hi]",
        ],
        input_kind="array_only",
        demo=demo_find_peak_index,
        trace_fn=trace_find_peak_index,
    ),
    Case(
        id="cat-madp-b2-rotated-sorted-sorted-half-pick",
        band="B2",
        kind="pattern",
        category_id="modified-binary-search",
        meta_ids=list(_META_MOTION_INV),
        title="Rotated sorted sorted-half pick",
        problem=(
            "Array was sorted ascending then rotated once (distinct elements). "
            "Find target index or −1. At mid, at least one half is sorted; decide "
            "which half can hold target."
        ),
        steps=[
            "lo=0, hi=n−1 inclusive",
            "While lo ≤ hi: mid = …; if a[mid]==t return mid",
            "If a[lo] ≤ a[mid]: left sorted; if t in [a[lo], a[mid]) then hi=mid−1 else lo=mid+1",
            "Else right sorted; mirror test",
            "I: if target present, it lies in a[lo..hi]",
        ],
        input_kind="pair_sum",
        demo=demo_search_rotated,
        trace_fn=trace_search_rotated,
    ),
    Case(
        id="cat-madp-b2-answer-space-feasibility-binsearch",
        band="B2",
        kind="pattern",
        category_id="modified-binary-search",
        meta_ids=list(_META_MOTION_INV_RES),
        title="Answer-space feasibility binsearch",
        problem=(
            "Split array into ≤ k contiguous parts minimizing the max part sum. "
            "Binary search the answer (max load); feasibility = can pack with ≤ k "
            "parts under capacity mid. Cost O(n log sum)."
        ),
        steps=[
            "lo = max(a); hi = sum(a)",
            "While lo < hi: mid = lo+(hi−lo)//2",
            "If feas(mid): hi = mid else lo = mid+1",
            "feas: greedy pack, count parts needed ≤ k",
            "Return lo; cost ≈ O(n log(sum))",
        ],
        input_kind="array_k",
        demo=demo_min_max_load,
        trace_fn=trace_min_max_load,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-modified-binary-search",
    band="B2",
    category_id="modified-binary-search",
    title="Modified binary search",
    case_ids=[c.id for c in CASES],
    summary=(
        "Halve a feasible domain: half-open pin, first-true boundary, rotated "
        "half-pick, unimodal peak, answer-space feasibility. Pure-Python demos only."
    ),
)
