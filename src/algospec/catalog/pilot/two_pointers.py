"""Two-pointers pilot: category + 5 pure-Python cases.

Stable ids match the madp KB pilot under catalog/b2/two-pointers/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled two-pointer process)
# ---------------------------------------------------------------------------


def has_pair_sum(a: list[int], target: int) -> bool:
    """Sorted ascending a: True iff some i < j with a[i]+a[j] == target."""
    n = len(a)
    L, R = 0, n - 1
    while L < R:
        s = a[L] + a[R]
        if s == target:
            return True
        if s < target:
            L += 1
        else:
            R -= 1
    return False


def closest_pair_sum(a: list[int], target: int) -> int | None:
    """Sorted a: sum of pair whose sum is closest to target."""
    n = len(a)
    if n < 2:
        return None
    L, R = 0, n - 1
    best_sum = a[L] + a[R]
    best_diff = abs(best_sum - target)
    while L < R:
        s = a[L] + a[R]
        d = abs(s - target)
        if d < best_diff:
            best_diff = d
            best_sum = s
        if s < target:
            L += 1
        elif s > target:
            R -= 1
        else:
            return s
    return best_sum


def compact_keep(a: list[int], keep) -> int:
    """In-place compact: keep(a[i]) elements move left in order; return new length."""
    w = 0
    for r in range(len(a)):
        if keep(a[r]):
            a[w] = a[r]
            w += 1
    return w


def partition_pred(a: list[int], pred) -> int:
    """In-place partition: pred-true before pred-false; return boundary."""
    b = 0
    for i in range(len(a)):
        if pred(a[i]):
            a[b], a[i] = a[i], a[b]
            b += 1
    return b


def max_container_area(h: list[int]) -> int:
    """Max area of water container between two vertical lines."""
    n = len(h)
    if n < 2:
        return 0
    L, R = 0, n - 1
    best = 0
    while L < R:
        width = R - L
        if h[L] <= h[R]:
            area = h[L] * width
            L += 1
        else:
            area = h[R] * width
            R -= 1
        if area > best:
            best = area
    return best


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_has_pair_sum() -> bool:
    result = has_pair_sum([1, 2, 4, 7, 11], 9)
    assert result is True  # 2+7
    assert has_pair_sum([1, 2, 3], 100) is False
    return result


def demo_closest_pair_sum() -> int:
    # target 10: 2+7=9 and 4+7=11 both |diff|=1; first-best keeps 9
    result = closest_pair_sum([1, 2, 4, 7, 11], 10)
    assert result == 9
    assert closest_pair_sum([1, 2, 4, 7, 11], 9) == 9
    return result  # type: ignore[return-value]


def demo_compact_keep() -> int:
    buf = [1, 2, 3, 4, 5, 6]
    n = compact_keep(buf, lambda x: x % 2 == 0)
    assert n == 3
    assert buf[:n] == [2, 4, 6]
    return n


def demo_partition_pred() -> int:
    xs = [3, 1, 4, 1, 5, 9, 2, 6]
    b = partition_pred(xs, lambda x: x % 2 == 0)
    assert all(x % 2 == 0 for x in xs[:b])
    assert all(x % 2 == 1 for x in xs[b:])
    assert b == 3
    return b


def demo_max_container_area() -> int:
    result = max_container_area([1, 8, 6, 2, 5, 4, 8, 3, 7])
    assert result == 49
    assert max_container_area([1, 1]) == 1
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_MOTION_INV = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
]
_META_MOTION_ADT = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-adt-structure",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-opposite-ends-predicate-meet",
        band="B2",
        kind="pattern",
        category_id="two-pointers",
        meta_ids=list(_META_MOTION_INV),
        title="Opposite ends predicate meet",
        problem=(
            "Given a sorted ascending list, find whether two ends can meet under "
            "a monotone predicate (demo: pair with sum == target exists). "
            "L starts at 0, R at n−1; each step advances exactly one pointer."
        ),
        steps=[
            "Pin L=0, R=n−1 on pre-sorted array",
            "While L < R: compare a[L]+a[R] to target",
            "Too small → L += 1; too big → R −= 1",
            "Equal → found; L≥R exit → absent",
            "Invariant: unexamined candidates lie only in (L, R)",
        ],
        demo=demo_has_pair_sum,
    ),
    Case(
        id="cat-madp-b2-sorted-pair-sum-shrink-bounds",
        band="B2",
        kind="pattern",
        category_id="two-pointers",
        meta_ids=list(_META_MOTION_INV),
        title="Sorted pair-sum shrink bounds",
        problem=(
            "Return the sum of the pair whose sum is closest to target "
            "(sorted ascending array). Shrink bounds by sum comparison."
        ),
        steps=[
            "L=0, R=n−1; track best (diff, sum)",
            "While L < R: s = a[L]+a[R]; update best if closer",
            "If s < target: L += 1 else R −= 1",
            "Emit best pair sum",
            "Bound: each iteration shrinks; O(n) steps",
        ],
        demo=demo_closest_pair_sum,
    ),
    Case(
        id="cat-madp-b2-same-direction-read-write-cursors",
        band="B2",
        kind="pattern",
        category_id="two-pointers",
        meta_ids=list(_META_MOTION_ADT),
        title="Same-direction read/write cursors",
        problem=(
            "In-place compact: keep elements matching predicate; return new length. "
            "Read cursor runs ahead of write cursor in one pass."
        ),
        steps=[
            "w = 0 write head; scan r over array",
            "If keep(a[r]): a[w] = a[r]; w += 1",
            "Maintain w ≤ r+1 always",
            "Return w as new logical length",
            "Invariant: a[:w] is compact of examined kept set",
        ],
        demo=demo_compact_keep,
    ),
    Case(
        id="cat-madp-b2-partition-swap-two-boundary",
        band="B2",
        kind="pattern",
        category_id="two-pointers",
        meta_ids=list(_META_MOTION_ADT),
        title="Partition swap two-boundary",
        problem=(
            "In-place partition by predicate: true elements before false; "
            "return boundary index. Scan once; swap expands true prefix."
        ),
        steps=[
            "b = 0 true-prefix boundary",
            "For each i: if pred(a[i]) swap with a[b] and b += 1",
            "After scan: a[:b] true, a[b:] false",
            "Return b",
            "Invariant: a[:b] true, a[b:i] false, a[i:] unexamined",
        ],
        demo=demo_partition_pred,
    ),
    Case(
        id="cat-madp-b2-width-height-advance-cheaper-side",
        band="B2",
        kind="pattern",
        category_id="two-pointers",
        meta_ids=list(_META_MOTION_INV),
        title="Width-height advance cheaper side",
        problem=(
            "Max water container area between two vertical lines. "
            "Advance the side with the smaller height each step."
        ),
        steps=[
            "L=0, R=n−1; track best area",
            "While L < R: area = min(h[L], h[R]) * (R − L)",
            "Update best; advance the shorter side",
            "Shorter-side argument: discarded side cannot beat current",
            "Return best",
        ],
        demo=demo_max_container_area,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-two-pointers",
    band="B2",
    category_id="two-pointers",
    title="Two pointers",
    case_ids=[c.id for c in CASES],
    summary=(
        "Dual cursors: opposite-ends shrink, same-direction rewrite, "
        "partition boundary, width–height trade. Pure-Python process demos only."
    ),
)
