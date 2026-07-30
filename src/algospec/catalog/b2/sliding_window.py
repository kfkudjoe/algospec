"""Sliding-window B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/sliding-window/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from typing import Any, Hashable, Sequence

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled sliding-window process)
# ---------------------------------------------------------------------------


def longest_at_most_k_kinds(a: Sequence[Hashable], k: int) -> int:
    """Longest subarray length with ≤ k distinct values.

    Pre:  k int; a any hashable elements (list or str).
    Post: max length; 0 if k <= 0 or a empty.
    """
    if k <= 0 or not a:
        return 0
    freq: dict[Hashable, int] = {}
    L = 0
    best = 0
    for R, x in enumerate(a):
        freq[x] = freq.get(x, 0) + 1
        while len(freq) > k:
            y = a[L]
            freq[y] -= 1
            if freq[y] == 0:
                del freq[y]
            L += 1
        length = R - L + 1
        if length > best:
            best = length
    return best


def longest_sum_leq(a: list[int], budget: int) -> int:
    """Longest length of subarray with sum ≤ budget (a[i] >= 0).

    Pre:  non-negative ints; budget may be any int.
    Post: max length (0 if none).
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


def window_sums(a: list[int], k: int) -> list[int]:
    """Sums of every contiguous window of width k.

    Pre:  k integer; a list of ints.
    Post: length n-k+1 sums if 1 <= k <= n else [].
    """
    n = len(a)
    if k <= 0 or k > n:
        return []
    s = 0
    for i in range(k):
        s += a[i]
    out = [s]
    for R in range(k, n):
        s += a[R] - a[R - k]
        out.append(s)
    return out


def longest_no_repeat(seq: Sequence[Hashable]) -> int:
    """Longest length of contiguous segment with all unique elements.

    Pre:  seq of hashables (list or str).
    Post: max length (0 if empty).
    """
    last: dict[Hashable, int] = {}
    L = 0
    best = 0
    for R, ch in enumerate(seq):
        if ch in last and last[ch] >= L:
            L = last[ch] + 1
        last[ch] = R
        length = R - L + 1
        if length > best:
            best = length
    return best


def min_window_cover(s: Sequence[Hashable], t: Sequence[Hashable]) -> int:
    """Min length of contiguous window of s covering multiset t; 0 if none.

    Pre:  s, t sequences of hashables (list or str).
    Post: min length or 0.
    """
    if not t:
        return 0
    need: dict[Hashable, int] = {}
    for c in t:
        need[c] = need.get(c, 0) + 1
    missing = len(t)
    L = 0
    best = 0  # 0 means none yet
    for R, ch in enumerate(s):
        if ch in need:
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1
        while missing == 0:
            length = R - L + 1
            if best == 0 or length < best:
                best = length
            left = s[L]
            if left in need:
                need[left] += 1
                if need[left] > 0:
                    missing += 1
            L += 1
    return best


# ---------------------------------------------------------------------------
# Trace steppers (copy-on-mutate; result must match solvers)
# ---------------------------------------------------------------------------


def trace_longest_at_most_k_kinds(
    a: Sequence[Hashable], k: int
) -> tuple[int, list[TraceEvent]]:
    """Step through at-most-k kinds expand/shrink."""
    events: list[TraceEvent] = []
    if k <= 0 or not a:
        events.append(
            TraceEvent(
                0,
                {"L": 0, "R": None, "kinds": 0, "best": 0, "freq": {}},
                "k<=0 or empty → 0",
            )
        )
        return 0, events
    freq: dict[Hashable, int] = {}
    L = 0
    best = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"L": L, "R": None, "kinds": 0, "best": best, "freq": dict(freq)},
            "init",
        )
    )
    for R, x in enumerate(a):
        freq[x] = freq.get(x, 0) + 1
        note = f"expand R={R} +{x!r}"
        while len(freq) > k:
            y = a[L]
            freq[y] -= 1
            if freq[y] == 0:
                del freq[y]
            L += 1
            note = f"{note} · shrink L→{L}"
        length = R - L + 1
        if length > best:
            best = length
            note = f"{note} · best={best}"
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "L": L,
                    "R": R,
                    "kinds": len(freq),
                    "best": best,
                    "freq": dict(freq),
                },
                note,
            )
        )
    return best, events


def trace_longest_sum_leq(
    a: list[int], budget: int
) -> tuple[int, list[TraceEvent]]:
    """Step through expand-right / shrink-left sum ≤ budget."""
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
            note = f"{note} · shrink L→{L} sum={s}"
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


def trace_window_sums(
    a: list[int], k: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step through fixed-width roll aggregate."""
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"k": k, "n": n, "sum": None, "out": [], "R": None},
            "init",
        )
    )
    if k <= 0 or k > n:
        events.append(
            TraceEvent(
                1,
                {"k": k, "n": n, "sum": None, "out": [], "R": None},
                "k invalid → []",
            )
        )
        return [], events
    s = 0
    for i in range(k):
        s += a[i]
    out = [s]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"k": k, "n": n, "sum": s, "out": list(out), "R": k - 1},
            "seed first window",
        )
    )
    for R in range(k, n):
        leave = a[R - k]
        s += a[R] - leave
        out.append(s)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "k": k,
                    "n": n,
                    "sum": s,
                    "out": list(out),
                    "R": R,
                    "leave": leave,
                    "enter": a[R],
                },
                f"roll R={R} −{leave} +{a[R]}",
            )
        )
    return out, events


def trace_longest_no_repeat(
    seq: Sequence[Hashable],
) -> tuple[int, list[TraceEvent]]:
    """Step through longest unique-element window."""
    events: list[TraceEvent] = []
    last: dict[Hashable, int] = {}
    L = 0
    best = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"L": L, "R": None, "best": best, "last": dict(last)},
            "init",
        )
    )
    if not seq:
        events.append(
            TraceEvent(
                1,
                {"L": 0, "R": None, "best": 0, "last": {}},
                "empty → 0",
            )
        )
        return 0, events
    for R, ch in enumerate(seq):
        note = f"expand R={R} ch={ch!r}"
        if ch in last and last[ch] >= L:
            L = last[ch] + 1
            note = f"{note} · jump L→{L}"
        last[ch] = R
        length = R - L + 1
        if length > best:
            best = length
            note = f"{note} · best={best}"
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "L": L,
                    "R": R,
                    "best": best,
                    "last": dict(last),
                    "ch": ch,
                },
                note,
            )
        )
    return best, events


def trace_min_window_cover(
    streams: Sequence[Sequence[Hashable]],
) -> tuple[int, list[TraceEvent]]:
    """Step through min cover; CLI lists kind passes [s, t] as one arg."""
    events: list[TraceEvent] = []
    s: Sequence[Hashable] = streams[0] if streams else []
    t: Sequence[Hashable] = streams[1] if len(streams) > 1 else []
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "L": 0,
                "R": None,
                "missing": len(t) if t else 0,
                "best": 0,
                "need": {},
            },
            "init",
        )
    )
    if not t:
        events.append(
            TraceEvent(
                1,
                {"L": 0, "R": None, "missing": 0, "best": 0, "need": {}},
                "empty t → 0",
            )
        )
        return 0, events
    need: dict[Hashable, int] = {}
    for c in t:
        need[c] = need.get(c, 0) + 1
    missing = len(t)
    L = 0
    best = 0
    for R, ch in enumerate(s):
        note = f"expand R={R} ch={ch!r}"
        if ch in need:
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1
            note = f"{note} · need[{ch!r}]={need[ch]} missing={missing}"
        while missing == 0:
            length = R - L + 1
            if best == 0 or length < best:
                best = length
                note = f"{note} · best={best}"
            left = s[L]
            if left in need:
                need[left] += 1
                if need[left] > 0:
                    missing += 1
                note = f"{note} · contract L={L} missing={missing}"
            L += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "L": L,
                    "R": R,
                    "missing": missing,
                    "best": best,
                    "need": dict(need),
                },
                note,
            )
        )
    return best, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_longest_at_most_k_kinds() -> int:
    result = longest_at_most_k_kinds([1, 2, 1, 2, 3], 2)
    assert result == 4  # [1,2,1,2]
    assert longest_at_most_k_kinds([1, 2, 3], 1) == 1
    assert longest_at_most_k_kinds("eceba", 2) == 3  # "ece"
    assert longest_at_most_k_kinds([1], 0) == 0
    assert longest_at_most_k_kinds([], 3) == 0
    return result


def demo_longest_sum_leq() -> int:
    result = longest_sum_leq([1, 2, 3, 1, 1, 1], 3)
    assert result == 3
    assert longest_sum_leq([5, 5, 5], 2) == 0
    assert longest_sum_leq([], 10) == 0
    assert longest_sum_leq([0, 0, 0], 0) == 3
    return result


def demo_window_sums() -> list[int]:
    result = window_sums([1, 2, 3, 4, 5], 3)
    assert result == [6, 9, 12]
    assert window_sums([1, 2], 3) == []
    assert window_sums([7], 1) == [7]
    assert window_sums([], 1) == []
    assert window_sums([1, -1, 1], 2) == [0, 0]
    return result


def demo_longest_no_repeat() -> int:
    result = longest_no_repeat(list("abcabcbb"))
    assert result == 3
    assert longest_no_repeat(list("bbbbb")) == 1
    assert longest_no_repeat(list("pwwkew")) == 3
    assert longest_no_repeat([]) == 0
    assert longest_no_repeat("au") == 2
    assert longest_no_repeat("a") == 1
    return result


def demo_min_window_cover() -> int:
    result = min_window_cover(list("ADOBECODEBANC"), list("ABC"))
    assert result == 4  # BANC
    assert min_window_cover(list("a"), list("a")) == 1
    assert min_window_cover(list("a"), list("aa")) == 0
    assert min_window_cover(list("ab"), list("b")) == 1
    assert min_window_cover([], list("a")) == 0
    # trace_fn lists signature must agree with solver
    tr, _ = trace_min_window_cover(
        [list("ADOBECODEBANC"), list("ABC")]
    )
    assert tr == result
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
        id="cat-madp-b2-at-most-k-kind-freq-shrink",
        band="B2",
        kind="pattern",
        category_id="sliding-window",
        meta_ids=list(_META_MOTION_ADT),
        title="At-most-k kind freq shrink",
        problem=(
            "Longest subarray with at most k distinct values. "
            "Maintain freq map; shrink while kinds > k. "
            "Zero-freq keys deleted so kind count stays exact."
        ),
        steps=[
            "L=0, freq={}, best=0",
            "Expand R: freq[a[R]] += 1",
            "While len(freq) > k: drop a[L], delete key if 0, L += 1",
            "best = max(best, R−L+1)",
            "k ≤ 0 or empty → 0",
        ],
        input_kind="array_k",
        demo=demo_longest_at_most_k_kinds,
        trace_fn=trace_longest_at_most_k_kinds,
    ),
    Case(
        id="cat-madp-b2-expand-right-shrink-left-valid",
        band="B2",
        kind="pattern",
        category_id="sliding-window",
        meta_ids=list(_META_MOTION_INV),
        title="Expand right shrink left valid",
        problem=(
            "Longest subarray length with sum ≤ budget (non-negative a). "
            "Expand R; while invalid, shrink L. Amortized O(n)."
        ),
        steps=[
            "L=0, s=0, best=0",
            "For R in 0..n−1: s += a[R]",
            "While s > budget and L ≤ R: s −= a[L]; L += 1",
            "best = max(best, R−L+1) when window non-empty valid",
            "Moves ≤ 2n",
        ],
        input_kind="pair_sum",
        demo=demo_longest_sum_leq,
        trace_fn=trace_longest_sum_leq,
    ),
    Case(
        id="cat-madp-b2-fixed-width-roll-aggregate",
        band="B2",
        kind="pattern",
        category_id="sliding-window",
        meta_ids=list(_META_MOTION_INV),
        title="Fixed-width roll aggregate",
        problem=(
            "Fixed width k; return list of window sums. "
            "Roll: add a[R], drop a[R−k] when R≥k. Empty if k > n or k ≤ 0."
        ),
        steps=[
            "Refuse k≤0 or k>n → []",
            "Seed sum of first k cells",
            "For R = k .. n−1: sum += a[R] − a[R−k]; record",
            "First record after seed",
            "Emit all n−k+1 window sums",
        ],
        input_kind="array_k",
        demo=demo_window_sums,
        trace_fn=trace_window_sums,
    ),
    Case(
        id="cat-madp-b2-longest-valid-window-length-emit",
        band="B2",
        kind="pattern",
        category_id="sliding-window",
        meta_ids=list(_META_MOTION_INV),
        title="Longest valid window length emit",
        problem=(
            "Longest contiguous segment with all unique elements. "
            "Expand R; if duplicate in window, jump L past prior occurrence. "
            "Emit max length only."
        ),
        steps=[
            "L=0, last={}, best=0",
            "Expand R; if ch already in window, L = last[ch]+1",
            "last[ch] = R",
            "After valid, best = max(best, R−L+1)",
            "Empty → 0",
        ],
        input_kind="array_only",
        demo=demo_longest_no_repeat,
        trace_fn=trace_longest_no_repeat,
    ),
    Case(
        id="cat-madp-b2-min-cover-deficit-map-contract",
        band="B2",
        kind="pattern",
        category_id="sliding-window",
        meta_ids=list(_META_MOTION_ADT),
        title="Min cover deficit-map contract",
        problem=(
            "Shortest contiguous window of s covering multiset need of t. "
            "Deficit map: need[c] remaining; missing = total still needed. "
            "When missing==0, contract L and track min length."
        ),
        steps=[
            "Build need counts from t; missing = len(t)",
            "Expand R: if need[s[R]] > 0 before dec, missing −= 1; need −= 1",
            "While missing==0: update best; restore need[s[L]]; L+=1",
            "Emit best length (0 if impossible)",
            "Extra chars: need goes negative (slack)",
        ],
        input_kind="lists",
        demo=demo_min_window_cover,
        trace_fn=trace_min_window_cover,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-sliding-window",
    band="B2",
    category_id="sliding-window",
    title="Sliding window",
    case_ids=[c.id for c in CASES],
    summary=(
        "Contiguous validity cuts: fixed-width roll, expand/shrink sum, "
        "at-most-k kinds, longest unique, min multiset cover. "
        "Pure-Python process demos only."
    ),
)
