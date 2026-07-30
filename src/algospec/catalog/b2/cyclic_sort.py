"""Cyclic-sort B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/cyclic-sort/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled cyclic-sort / partition process)
# ---------------------------------------------------------------------------


def cyclic_sort_place(a: list[int]) -> list[int]:
    """Place permutation of 1..n so result[i] == i+1 via swap-until.

    Pre:  a is a permutation of 1..len(a).
    Post: returned copy with a[i] == i+1 for all i. Does not mutate input.
    """
    buf = list(a)
    n = len(buf)
    i = 0
    while i < n:
        if buf[i] == i + 1:
            i += 1
        else:
            correct = buf[i] - 1
            buf[i], buf[correct] = buf[correct], buf[i]
    return buf


def find_missing(nums: list[int]) -> int:
    """Find the missing number in 1..n+1 given n distinct values from that range.

    Pre:  len(nums)=n; values distinct subset of 1..n+1 size n.
    Post: the unique missing integer in 1..n+1.
    """
    a = list(nums)
    n = len(a)
    i = 0
    while i < n:
        v = a[i]
        if 1 <= v <= n and a[v - 1] != v:
            a[i], a[v - 1] = a[v - 1], a[i]
        else:
            i += 1
    for i in range(n):
        if a[i] != i + 1:
            return i + 1
    return n + 1


def find_duplicate_cycle(nums: list[int]) -> int:
    """Find the repeated number in 1..n given length n+1 (one duplicate).

    Pre:  len(nums)=n+1; values in 1..n; exactly one value appears ≥2 times.
    Post: the duplicated value. O(1) aux; no mutation.
    Method: Floyd cycle on f(x) = nums[x].
    """
    slow = nums[0]
    fast = nums[0]
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break
    slow = nums[0]
    while slow != fast:
        slow = nums[slow]
        fast = nums[fast]
    return slow


def dutch_flag(a: list[int]) -> list[int]:
    """Three-way partition of values in {0,1,2}.

    Pre:  every a[i] in {0,1,2}.
    Post: all 0s, then 1s, then 2s on a copy; O(1) aux beyond the copy.
    """
    buf = list(a)
    lo = 0
    mid = 0
    hi = len(buf) - 1
    while mid <= hi:
        v = buf[mid]
        if v == 0:
            buf[lo], buf[mid] = buf[mid], buf[lo]
            lo += 1
            mid += 1
        elif v == 1:
            mid += 1
        else:
            buf[mid], buf[hi] = buf[hi], buf[mid]
            hi -= 1
    return buf


def find_corrupt_pair(nums: list[int]) -> list[int]:
    """Find [duplicate, missing] in a 1..n array with one of each.

    Pre:  len=n; values in 1..n; exactly one value duplicated, one missing.
    Post: [dup, missing]. Place then linear scan.
    """
    a = list(nums)
    n = len(a)
    i = 0
    while i < n:
        correct = a[i] - 1
        if a[i] != i + 1 and a[correct] != a[i]:
            a[i], a[correct] = a[correct], a[i]
        else:
            i += 1
    for i in range(n):
        if a[i] != i + 1:
            return [a[i], i + 1]
    raise ValueError("no corrupt pair under preconditions")


# ---------------------------------------------------------------------------
# Trace steppers (copy-on-mutate; result must match solvers)
# ---------------------------------------------------------------------------


def trace_cyclic_sort_place(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through swap-until placement of 1..n permutation."""
    buf = list(a)
    n = len(buf)
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"i": 0, "a": list(buf)}, "init")
    )
    i = 0
    while i < n:
        if buf[i] == i + 1:
            note = "home → i+=1"
            i += 1
        else:
            correct = buf[i] - 1
            note = f"swap i={i} ↔ home={correct}"
            buf[i], buf[correct] = buf[correct], buf[i]
        step += 1
        events.append(
            TraceEvent(step, {"i": i, "a": list(buf)}, note)
        )
    return buf, events


def trace_find_missing(nums: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through place-in-range then missing scan."""
    a = list(nums)
    n = len(a)
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"i": 0, "phase": "place", "a": list(a)}, "init")
    )
    i = 0
    while i < n:
        v = a[i]
        if 1 <= v <= n and a[v - 1] != v:
            a[i], a[v - 1] = a[v - 1], a[i]
            note = f"swap place v={v}"
        else:
            note = "advance"
            i += 1
        step += 1
        events.append(
            TraceEvent(
                step, {"i": i, "phase": "place", "v": v, "a": list(a)}, note
            )
        )
    for j in range(n):
        step += 1
        if a[j] != j + 1:
            missing = j + 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": j,
                        "phase": "scan",
                        "missing": missing,
                        "a": list(a),
                    },
                    f"hole → missing={missing}",
                )
            )
            return missing, events
        events.append(
            TraceEvent(
                step,
                {"i": j, "phase": "scan", "missing": None, "a": list(a)},
                "ok",
            )
        )
    missing = n + 1
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": n, "phase": "scan", "missing": missing, "a": list(a)},
            f"all placed → missing={missing}",
        )
    )
    return missing, events


def trace_find_duplicate_cycle(nums: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through Floyd meet then entrance walk on index graph."""
    events: list[TraceEvent] = []
    step = 0
    slow = nums[0]
    fast = nums[0]
    events.append(
        TraceEvent(
            step,
            {"phase": "meet", "slow": slow, "fast": fast},
            "init",
        )
    )
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        step += 1
        if slow == fast:
            events.append(
                TraceEvent(
                    step,
                    {"phase": "meet", "slow": slow, "fast": fast},
                    "meet",
                )
            )
            break
        events.append(
            TraceEvent(
                step,
                {"phase": "meet", "slow": slow, "fast": fast},
                "advance",
            )
        )
    slow = nums[0]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "entrance", "slow": slow, "fast": fast},
            "reset slow",
        )
    )
    while slow != fast:
        slow = nums[slow]
        fast = nums[fast]
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "entrance", "slow": slow, "fast": fast},
                "walk",
            )
        )
    events.append(
        TraceEvent(
            step,
            {"phase": "done", "dup": slow, "slow": slow, "fast": fast},
            f"entrance = dup = {slow}",
        )
    )
    return slow, events


def trace_dutch_flag(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through lo/mid/hi three-way partition on a copy."""
    buf = list(a)
    lo = 0
    mid = 0
    hi = len(buf) - 1
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "mid": mid, "hi": hi, "a": list(buf)},
            "init",
        )
    )
    while mid <= hi:
        v = buf[mid]
        if v == 0:
            buf[lo], buf[mid] = buf[mid], buf[lo]
            lo += 1
            mid += 1
            note = "0 → swap lo,mid; lo++; mid++"
        elif v == 1:
            mid += 1
            note = "1 → mid++"
        else:
            buf[mid], buf[hi] = buf[hi], buf[mid]
            hi -= 1
            note = "2 → swap mid,hi; hi-- (mid stays)"
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "mid": mid, "hi": hi, "v": v, "a": list(buf)},
                note,
            )
        )
    return buf, events


def trace_find_corrupt_pair(nums: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through place-with-dup-guard then mismatch scan."""
    a = list(nums)
    n = len(a)
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"i": 0, "phase": "place", "a": list(a)}, "init")
    )
    i = 0
    while i < n:
        correct = a[i] - 1
        if a[i] != i + 1 and a[correct] != a[i]:
            a[i], a[correct] = a[correct], a[i]
            note = f"swap i={i} ↔ {correct}"
        else:
            note = "advance"
            i += 1
        step += 1
        events.append(
            TraceEvent(
                step, {"i": i, "phase": "place", "a": list(a)}, note
            )
        )
    for j in range(n):
        step += 1
        if a[j] != j + 1:
            pair = [a[j], j + 1]
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": j,
                        "phase": "scan",
                        "dup": a[j],
                        "missing": j + 1,
                        "a": list(a),
                    },
                    f"corrupt pair {pair}",
                )
            )
            return pair, events
        events.append(
            TraceEvent(
                step,
                {"i": j, "phase": "scan", "a": list(a)},
                "ok",
            )
        )
    raise ValueError("no corrupt pair under preconditions")


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_cyclic_sort_place() -> list[int]:
    result = cyclic_sort_place([3, 1, 5, 4, 2])
    assert result == [1, 2, 3, 4, 5]
    assert cyclic_sort_place([1]) == [1]
    assert cyclic_sort_place([2, 1]) == [1, 2]
    assert cyclic_sort_place([1, 2, 3, 4]) == [1, 2, 3, 4]
    assert cyclic_sort_place([4, 3, 2, 1]) == [1, 2, 3, 4]
    return result


def demo_find_missing() -> int:
    result = find_missing([3, 1, 4])
    assert result == 2
    assert find_missing([1, 2, 3]) == 4
    assert find_missing([2]) == 1
    assert find_missing([1]) == 2
    assert find_missing([4, 1, 2]) == 3
    return result


def demo_find_duplicate_cycle() -> int:
    result = find_duplicate_cycle([1, 3, 4, 2, 2])
    assert result == 2
    assert find_duplicate_cycle([3, 1, 3, 4, 2]) == 3
    assert find_duplicate_cycle([1, 1]) == 1
    assert find_duplicate_cycle([2, 2, 2, 2, 2]) == 2
    assert find_duplicate_cycle([1, 4, 6, 3, 2, 5, 4]) == 4
    return result


def demo_dutch_flag() -> list[int]:
    result = dutch_flag([2, 0, 2, 1, 1, 0])
    assert result == [0, 0, 1, 1, 2, 2]
    assert dutch_flag([2, 0, 1]) == [0, 1, 2]
    assert dutch_flag([0]) == [0]
    assert dutch_flag([1, 1, 1]) == [1, 1, 1]
    assert dutch_flag([2, 2, 0, 0]) == [0, 0, 2, 2]
    assert dutch_flag([]) == []
    return result


def demo_find_corrupt_pair() -> list[int]:
    result = find_corrupt_pair([1, 2, 2, 4])
    assert result == [2, 3]
    assert find_corrupt_pair([3, 1, 2, 5, 2]) == [2, 4]
    assert find_corrupt_pair([1, 1]) == [1, 2]
    assert find_corrupt_pair([2, 2]) == [2, 1]
    assert find_corrupt_pair([4, 3, 2, 4]) == [4, 1]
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
        id="cat-madp-b2-swap-until-index-equals-value",
        band="B2",
        kind="pattern",
        category_id="cyclic-sort",
        meta_ids=list(_META_MOTION_INV),
        title="Swap until index equals value",
        problem=(
            "Given a permutation of 1..n, place each value at home so "
            "a[i] == i+1 by swap-until the value at i is correct. "
            "Do not advance i while the current cell is wrong."
        ),
        steps=[
            "i = 0 on permutation of 1..n",
            "While a[i] != i+1: swap a[i] with a[a[i]-1]",
            "When home: i += 1",
            "Post: a[i] == i+1 for all i",
            "Invariant: fixed homes only grow; O(n) swaps worst case",
        ],
        input_kind="array_only",
        demo=demo_cyclic_sort_place,
        trace_fn=trace_cyclic_sort_place,
    ),
    Case(
        id="cat-madp-b2-range-placement-missing-scan",
        band="B2",
        kind="pattern",
        category_id="cyclic-sort",
        meta_ids=list(_META_MOTION_INV),
        title="Range placement missing scan",
        problem=(
            "Array length n holds n distinct values from 1..n+1. "
            "Place in-range values at home, then scan for the hole "
            "(missing is n+1 if 1..n all placed)."
        ),
        steps=[
            "While placing: if a[i] in 1..n and not home, swap into a[v-1]",
            "Else i += 1 (fixed or out-of-range n+1)",
            "Scan first i with a[i] != i+1 → missing = i+1",
            "If all match → missing = n+1",
            "O(n) time, O(1) aux beyond work copy",
        ],
        input_kind="array_only",
        demo=demo_find_missing,
        trace_fn=trace_find_missing,
    ),
    Case(
        id="cat-madp-b2-duplicate-via-cycle-index-walk",
        band="B2",
        kind="pattern",
        category_id="cyclic-sort",
        meta_ids=list(_META_MOTION_INV),
        title="Duplicate via cycle index walk",
        problem=(
            "Array length n+1 with values in 1..n and exactly one duplicate. "
            "Treat f(x)=nums[x] as a functional graph; Floyd meet + entrance "
            "walk yields the duplicate without mutating the array."
        ),
        steps=[
            "slow = fast = nums[0]",
            "Advance slow 1 / fast 2 until meet",
            "Reset slow to nums[0]; walk both by 1 until equal",
            "Entrance value is the duplicate",
            "O(n) time, O(1) aux; no mutation",
        ],
        input_kind="array_only",
        demo=demo_find_duplicate_cycle,
        trace_fn=trace_find_duplicate_cycle,
    ),
    Case(
        id="cat-madp-b2-dutch-three-way-partition-bounds",
        band="B2",
        kind="pattern",
        category_id="cyclic-sort",
        meta_ids=list(_META_MOTION_INV),
        title="Dutch three-way partition bounds",
        problem=(
            "Three-way partition values in {0,1,2}: "
            "[0,lo)=0s, [lo,mid)=1s, [mid,hi] unprocessed, (hi,end]=2s. "
            "Do not advance mid after a swap with hi."
        ),
        steps=[
            "lo = mid = 0; hi = n-1",
            "a[mid]==0: swap lo/mid; lo++; mid++",
            "a[mid]==1: mid++",
            "a[mid]==2: swap mid/hi; hi-- (mid stays)",
            "Until mid > hi: 0s then 1s then 2s",
        ],
        input_kind="array_only",
        demo=demo_dutch_flag,
        trace_fn=trace_dutch_flag,
    ),
    Case(
        id="cat-madp-b2-corrupt-pair-find-after-place",
        band="B2",
        kind="pattern",
        category_id="cyclic-sort",
        meta_ids=list(_META_MOTION_INV),
        title="Corrupt pair find after place",
        problem=(
            "Length-n array should be a permutation of 1..n but has one "
            "duplicate and one missing. Place with dup-guard (no swap when "
            "a[i]==a[home]); scan mismatch → [dup, missing]."
        ),
        steps=[
            "Place: if not home and a[home] != a[i], swap; else i++",
            "Guard equal values at home slot (duplicate blocks)",
            "Scan first a[i] != i+1",
            "dup = a[i]; missing = i+1",
            "Return [dup, missing]",
        ],
        input_kind="array_only",
        demo=demo_find_corrupt_pair,
        trace_fn=trace_find_corrupt_pair,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-cyclic-sort",
    band="B2",
    category_id="cyclic-sort",
    title="Cyclic sort",
    case_ids=[c.id for c in CASES],
    summary=(
        "Place-by-value swaps for dense 1..n ranges: cycle place, missing/"
        "duplicate post-reads, Dutch three-way bounds. Pure-Python process demos only."
    ),
)
