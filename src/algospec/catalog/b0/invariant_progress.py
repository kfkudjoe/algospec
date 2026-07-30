"""Invariant & progress B0: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b0/invariant-progress/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled I + μ process)
# ---------------------------------------------------------------------------


def prefix_max(a: list[int]) -> list[int]:
    """Return list M where M[i] = max(a[0..i]). Empty → [].

    I: after i, out[i] == max(a[0..i]); μ: remaining suffix length.
    """
    if not a:
        return []
    n = len(a)
    out: list[int] = [0] * n
    best = a[0]
    out[0] = best
    i = 1
    while i < n:
        if a[i] > best:
            best = a[i]
        out[i] = best
        i += 1
    return out


def reverse_meet(a: list[int]) -> list[int]:
    """Copy-safe reverse via meet-in-middle; return reversed list.

    I: outer ends final relative to full reverse; μ: hi - lo.
    Does not mutate the caller's list.
    """
    xs = list(a)
    lo, hi = 0, len(xs) - 1
    while lo < hi:
        xs[lo], xs[hi] = xs[hi], xs[lo]
        lo += 1
        hi -= 1
    return xs


def longest_sum_leq(a: list[int], budget: int) -> int:
    """Longest length of subarray with sum ≤ budget (a[i] >= 0).

    I: after adjust, window [L..R] is valid (or empty); μ: L only advances.
    """
    n = len(a)
    L = 0
    s = 0
    best = 0
    for R in range(n):
        s += a[R]
        while s > budget and L <= R:
            s -= a[L]
            L += 1
        length = R - L + 1
        if L <= R and length > best:
            best = length
    return best


def partition_evens_first(a: list[int]) -> int:
    """Copy-safe partition: evens before odds. Return boundary b = count of evens.

    I: a[0..b) even; a[b..i) odd; scan i. Works on a copy; input unchanged.
    """
    xs = list(a)
    b = 0
    n = len(xs)
    i = 0
    while i < n:
        if xs[i] % 2 == 0:
            xs[b], xs[i] = xs[i], xs[b]
            b += 1
        i += 1
    return b


def balanced_parens(s: str) -> bool:
    """True iff s is balanced () only. I: depth never negative; end depth 0."""
    depth = 0
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                return False
        else:
            return False
    return depth == 0


# ---------------------------------------------------------------------------
# Trace steppers (copy-on-mutate; result must match solvers)
# ---------------------------------------------------------------------------


def trace_prefix_max(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through running-max prefix scan."""
    events: list[TraceEvent] = []
    step = 0
    if not a:
        events.append(
            TraceEvent(step, {"i": None, "best": None, "out": []}, "empty → []")
        )
        return [], events
    n = len(a)
    out: list[int] = [0] * n
    best = a[0]
    out[0] = best
    events.append(
        TraceEvent(
            step,
            {"i": 0, "a_i": a[0], "best": best, "out": list(out[:1]), "mu": n - 1},
            "seed best from a[0]",
        )
    )
    i = 1
    while i < n:
        if a[i] > best:
            best = a[i]
            note = f"raise best → {best}"
        else:
            note = "keep best"
        out[i] = best
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "a_i": a[i],
                    "best": best,
                    "out": list(out[: i + 1]),
                    "mu": n - (i + 1),
                },
                note,
            )
        )
        i += 1
    return out, events


def trace_reverse_meet(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through meet-in-middle reverse (copy-safe)."""
    events: list[TraceEvent] = []
    xs = list(a)
    n = len(xs)
    lo, hi = 0, n - 1
    step = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "mu": hi - lo if n else 0, "xs": list(xs)},
            "init",
        )
    )
    if n < 2:
        events.append(
            TraceEvent(
                1,
                {"lo": lo, "hi": hi, "mu": 0, "xs": list(xs)},
                "n<2 → already reversed",
            )
        )
        return xs, events
    while lo < hi:
        xs[lo], xs[hi] = xs[hi], xs[lo]
        lo += 1
        hi -= 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "lo": lo,
                    "hi": hi,
                    "mu": hi - lo,
                    "xs": list(xs),
                },
                "swap ends · advance both",
            )
        )
    return xs, events


def trace_longest_sum_leq(
    a: list[int], budget: int
) -> tuple[int, list[TraceEvent]]:
    """Step through expand-right / cut-left sum ≤ budget."""
    events: list[TraceEvent] = []
    n = len(a)
    L = 0
    s = 0
    best = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"L": L, "R": None, "sum": s, "best": best, "budget": budget},
            "init",
        )
    )
    if n == 0:
        events.append(
            TraceEvent(
                1,
                {"L": 0, "R": None, "sum": 0, "best": 0, "budget": budget},
                "empty → 0",
            )
        )
        return 0, events
    for R in range(n):
        s += a[R]
        note = f"expand R={R} sum={s}"
        while s > budget and L <= R:
            s -= a[L]
            L += 1
            note = f"{note} · cut L→{L} sum={s}"
        length = R - L + 1
        if L <= R and length > best:
            best = length
            note = f"{note} · best={best}"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"L": L, "R": R, "sum": s, "best": best, "budget": budget},
                note,
            )
        )
    return best, events


def trace_partition_evens_first(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through even/odd partition on a copy; return boundary."""
    events: list[TraceEvent] = []
    xs = list(a)
    b = 0
    n = len(xs)
    i = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": i, "b": b, "xs": list(xs), "mu": n},
            "init",
        )
    )
    while i < n:
        if xs[i] % 2 == 0:
            xs[b], xs[i] = xs[i], xs[b]
            b += 1
            note = f"even → swap into b={b - 1}; b→{b}"
        else:
            note = "odd → leave"
        i += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "b": b, "xs": list(xs), "mu": n - i},
                note,
            )
        )
    return b, events


def trace_balanced_parens(s: str) -> tuple[bool, list[TraceEvent]]:
    """Step through depth-counter balance scan."""
    events: list[TraceEvent] = []
    depth = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "ch": None, "depth": depth, "mu": len(s)},
            "init",
        )
    )
    if not s:
        events.append(
            TraceEvent(
                1,
                {"i": None, "ch": None, "depth": 0, "mu": 0},
                "empty → True",
            )
        )
        return True, events
    for i, ch in enumerate(s):
        if ch == "(":
            depth += 1
            note = "open · depth += 1"
        elif ch == ")":
            depth -= 1
            if depth < 0:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "i": i,
                            "ch": ch,
                            "depth": depth,
                            "mu": len(s) - (i + 1),
                        },
                        "depth < 0 → False",
                    )
                )
                return False, events
            note = "close · depth -= 1"
        else:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "ch": ch,
                        "depth": depth,
                        "mu": len(s) - (i + 1),
                    },
                    "non-paren → False",
                )
            )
            return False, events
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "ch": ch,
                    "depth": depth,
                    "mu": len(s) - (i + 1),
                },
                note,
            )
        )
    ok = depth == 0
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": len(s), "ch": None, "depth": depth, "mu": 0},
            f"end depth==0 → {ok}",
        )
    )
    return ok, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_prefix_max() -> list[int]:
    result = prefix_max([2, 5, 1, 8, 4])
    assert result == [2, 5, 5, 8, 8]
    assert prefix_max([]) == []
    assert prefix_max([3]) == [3]
    assert prefix_max([9, 7, 7, 1]) == [9, 9, 9, 9]
    return result


def demo_reverse_meet() -> list[int]:
    src = [1, 2, 3, 4, 5]
    result = reverse_meet(src)
    assert result == [5, 4, 3, 2, 1]
    assert src == [1, 2, 3, 4, 5]  # copy-safe
    assert reverse_meet([10, 20]) == [20, 10]
    assert reverse_meet([]) == []
    assert reverse_meet([7]) == [7]
    return result


def demo_longest_sum_leq() -> int:
    result = longest_sum_leq([1, 2, 3, 1, 1, 1], 3)
    assert result == 3  # e.g. [1,1,1]
    assert longest_sum_leq([5, 5, 5], 2) == 0
    assert longest_sum_leq([], 10) == 0
    return result


def demo_partition_evens_first() -> int:
    src = [3, 1, 4, 1, 5, 9, 2, 6]
    b = partition_evens_first(src)
    assert b == 3
    assert src == [3, 1, 4, 1, 5, 9, 2, 6]  # copy-safe
    # boundary on a working copy matches even count
    work = list(src)
    # re-run partition logic on work to inspect regions
    bb = 0
    for i in range(len(work)):
        if work[i] % 2 == 0:
            work[bb], work[i] = work[i], work[bb]
            bb += 1
    assert bb == b
    assert sorted(work[:b]) == [2, 4, 6]
    assert all(x % 2 == 1 for x in work[b:])
    assert partition_evens_first([1, 3, 5]) == 0
    assert partition_evens_first([2, 4]) == 2
    return b


def demo_balanced_parens() -> bool:
    result = balanced_parens("(()())")
    assert result is True
    assert balanced_parens("") is True
    assert balanced_parens("()") is True
    assert balanced_parens("(()") is False
    assert balanced_parens("())(") is False
    assert balanced_parens(")(") is False
    assert balanced_parens("a") is False
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_INV = ["note-madp-meta-invariant-progress"]
_META_INV_PROC = [
    "note-madp-meta-invariant-progress",
    "note-madp-meta-process-machine",
]
_META_INV_RES = [
    "note-madp-meta-invariant-progress",
    "note-madp-meta-resource-model",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b0-prefix-max-invariant",
        band="B0",
        kind="pattern",
        category_id="invariant-progress",
        meta_ids=list(_META_INV_PROC),
        title="Prefix max invariant",
        problem=(
            "Scan left→right keeping best = max of the prefix seen so far. "
            "After index i, best == max(a[0..i]); return the full prefix-max list. "
            "μ: remaining unprocessed suffix."
        ),
        steps=[
            "Empty → []; else seed best and out[0] from a[0]",
            "For each new a[i]: best = max(best, a[i]); out[i] = best",
            "I holds for prefix [0..i] after each step",
            "μ = n − (i+1) decreases by 1 each iteration",
            "Return out",
        ],
        input_kind="array_only",
        demo=demo_prefix_max,
        trace_fn=trace_prefix_max,
    ),
    Case(
        id="cat-madp-b0-meet-in-middle-measure",
        band="B0",
        kind="pattern",
        category_id="invariant-progress",
        meta_ids=list(_META_INV),
        title="Meet-in-middle measure",
        problem=(
            "Two indices lo, hi start at ends; each step swaps and shrinks the "
            "open interval. Copy-safe reverse: return reversed list. "
            "μ = hi − lo strictly decreases."
        ),
        steps=[
            "Copy input; seed lo=0, hi=n−1",
            "While lo < hi: swap ends, lo += 1, hi −= 1",
            "I: outer ends final relative to full reverse",
            "μ = hi − lo decreases by ≥2 each iteration",
            "Return reversed copy",
        ],
        input_kind="array_only",
        demo=demo_reverse_meet,
        trace_fn=trace_reverse_meet,
    ),
    Case(
        id="cat-madp-b0-window-validity-cut",
        band="B0",
        kind="pattern",
        category_id="invariant-progress",
        meta_ids=list(_META_INV_RES),
        title="Window validity cut",
        problem=(
            "Longest subarray length with sum ≤ k (budget; non-negative a). "
            "Right expands; cut left while invalid. Return best length. "
            "μ: L only moves right (amortised O(n))."
        ),
        steps=[
            "Expand R; add a[R] into running sum",
            "While sum > k and L ≤ R: subtract a[L], L += 1",
            "Record length of current valid window",
            "I: after adjust, window[L..R] valid or empty",
            "Return best length",
        ],
        input_kind="array_k",
        demo=demo_longest_sum_leq,
        trace_fn=trace_longest_sum_leq,
    ),
    Case(
        id="cat-madp-b0-partition-boundary-advance",
        band="B0",
        kind="pattern",
        category_id="invariant-progress",
        meta_ids=list(_META_INV_PROC),
        title="Partition boundary advance",
        problem=(
            "Single-pass partition: boundary b marks end of even region. "
            "Work on a copy; return boundary int (count of evens). "
            "I: a[0..b) even, a[b..i) odd; μ = n − i."
        ),
        steps=[
            "Copy input; b=0, scan i from 0..n−1",
            "If even(a[i]): swap with a[b], b += 1",
            "Always i += 1 (μ advances even on no-swap)",
            "Post: b is first index that fails even (or n)",
            "Return b; caller list unchanged",
        ],
        input_kind="array_only",
        demo=demo_partition_evens_first,
        trace_fn=trace_partition_evens_first,
    ),
    Case(
        id="cat-madp-b0-balance-counter-invariant",
        band="B0",
        kind="pattern",
        category_id="invariant-progress",
        meta_ids=list(_META_INV),
        title="Balance counter invariant",
        problem=(
            "Parentheses balance via integer depth. After each char, depth ≥ 0; "
            "opens increment, closes decrement. Accept only if end depth == 0 "
            "and never went negative. Non-paren alphabet refuses."
        ),
        steps=[
            "depth = 0",
            "On '(': depth += 1; on ')': depth −= 1",
            "If depth < 0 mid-scan → refuse immediately",
            "Non-paren char → refuse",
            "After scan: depth == 0 required",
        ],
        input_kind="string_only",
        demo=demo_balanced_parens,
        trace_fn=trace_balanced_parens,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b0-invariant-progress",
    band="B0",
    category_id="invariant-progress",
    title="Invariant & progress",
    case_ids=[c.id for c in CASES],
    summary=(
        "Loop truth + well-founded measures: prefix max, meet-in-middle reverse, "
        "window validity cut, partition boundary, balance counter. Pure-Python demos."
    ),
)
