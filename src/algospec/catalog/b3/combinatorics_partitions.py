"""Combinatorics · Partitions B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/combinatorics-partitions/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers (integer parts, Bell set, min-part, compositions, count)
# ---------------------------------------------------------------------------


def integer_partitions(n: int) -> list[list]:
    """Partitions of n as nonincreasing positive ints. Manual BT."""
    if n < 0:
        return []
    if n == 0:
        return [[]]
    out: list[list] = []
    buf: list = []

    def dfs(remain: int, max_part: int) -> None:
        if remain == 0:
            out.append(buf.copy())
            return
        p = max_part
        while p >= 1:
            if p > remain:
                p -= 1
                continue
            buf.append(p)
            dfs(remain - p, p)  # next part ≤ p
            buf.pop()
            p -= 1

    dfs(n, n)
    return out


def set_partitions(a: list) -> list[list]:
    """All set partitions (Bell). Each part is a list; order of parts by insert.

    Empty set → one empty partition [[]].
    """
    n = len(a)
    out: list[list] = []
    blocks: list[list] = []

    def snapshot() -> list[list]:
        return [b.copy() for b in blocks]

    def dfs(i: int) -> None:
        if i == n:
            out.append(snapshot())
            return
        # assign to each existing block
        for b in range(len(blocks)):
            blocks[b].append(a[i])
            dfs(i + 1)
            blocks[b].pop()
        # open new block
        blocks.append([a[i]])
        dfs(i + 1)
        blocks.pop()

    dfs(0)
    return out


def set_partition_count(a: list) -> int:
    """Bell number |set partitions of a| — count-only oracle (no list return)."""
    return len(set_partitions(a))


def partitions_min_part(n: int, min_size: int) -> list[list]:
    """Integer partitions of n with every part ≥ min_size."""
    if n < 0 or min_size <= 0:
        return []
    if n == 0:
        return [[]]
    out: list[list] = []
    buf: list = []

    def dfs(remain: int, max_part: int) -> None:
        if remain == 0:
            out.append(buf.copy())
            return
        if remain < min_size:
            return
        p = max_part if max_part <= remain else remain
        while p >= min_size:
            buf.append(p)
            dfs(remain - p, p)
            buf.pop()
            p -= 1

    dfs(n, n)
    return out


def compositions(n: int) -> list[list]:
    """Ordered compositions of n (parts ≥ 1). Contrast with partitions."""
    if n < 0:
        return []
    if n == 0:
        return [[]]
    out: list[list] = []
    buf: list = []

    def dfs(remain: int) -> None:
        if remain == 0:
            out.append(buf.copy())
            return
        for p in range(1, remain + 1):
            buf.append(p)
            dfs(remain - p)
            buf.pop()

    dfs(n)
    return out


def composition_count(n: int) -> int:
    """Count compositions of n: 2^{n-1} for n>=1; 1 for n==0; 0 for n<0."""
    if n < 0:
        return 0
    if n == 0:
        return 1
    return 1 << (n - 1)


def partition_count(n: int) -> int:
    """Count integer partitions p(n) by recursion only — no list, no DP table."""
    if n < 0:
        return 0
    if n == 0:
        return 1

    def cnt(remain: int, max_part: int) -> int:
        if remain == 0:
            return 1
        if remain < 0 or max_part == 0:
            return 0
        total = 0
        p = 1
        while p <= max_part and p <= remain:
            total += cnt(remain - p, p)
            p += 1
        return total

    return cnt(n, n)


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_integer_partitions(n: int) -> tuple[list[list], list[TraceEvent]]:
    """Step desc-parts integer partition BT; nested nonincreasing parts."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "remain": n, "buf": [], "out_len": 0}, "init")
    )
    if n < 0:
        return [], events
    if n == 0:
        step += 1
        events.append(
            TraceEvent(step, {"n": 0, "buf": [], "out_len": 1}, "n==0 → [[]]")
        )
        return [[]], events

    out: list[list] = []
    buf: list = []

    def dfs(remain: int, max_part: int) -> None:
        nonlocal step
        if remain == 0:
            out.append(buf.copy())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": 0,
                        "max_part": max_part,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    "emit partition",
                )
            )
            return
        p = max_part
        while p >= 1:
            if p > remain:
                p -= 1
                continue
            buf.append(p)
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": remain - p,
                        "max_part": p,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    f"take part {p}",
                )
            )
            dfs(remain - p, p)
            buf.pop()
            p -= 1

    dfs(n, n)
    return out, events


def trace_set_partitions(a: list) -> tuple[int, list[TraceEvent]]:
    """Step Bell assign-bin; oracle result is Bell count (int) for assertability."""
    events: list[TraceEvent] = []
    n = len(a)
    out: list[list] = []
    blocks: list[list] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "n": n, "n_blocks": 0, "bell": 0},
            "init",
        )
    )

    def snapshot() -> list[list]:
        return [b.copy() for b in blocks]

    def dfs(i: int) -> None:
        nonlocal step
        if i == n:
            out.append(snapshot())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "n": n,
                        "n_blocks": len(blocks),
                        "bell": len(out),
                        "blocks": snapshot(),
                    },
                    "emit set partition",
                )
            )
            return
        for b in range(len(blocks)):
            blocks[b].append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "n": n,
                        "n_blocks": len(blocks),
                        "bell": len(out),
                        "assign": b,
                        "x": a[i],
                    },
                    f"join block {b} with {a[i]}",
                )
            )
            dfs(i + 1)
            blocks[b].pop()
        blocks.append([a[i]])
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "n": n,
                    "n_blocks": len(blocks),
                    "bell": len(out),
                    "x": a[i],
                },
                f"open new block with {a[i]}",
            )
        )
        dfs(i + 1)
        blocks.pop()

    dfs(0)
    return len(out), events


def trace_partitions_min_part(
    n: int, min_size: int
) -> tuple[list[list], list[TraceEvent]]:
    """Step min-part-bound integer partitions; nested desc parts."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "min_size": min_size, "buf": [], "out_len": 0},
            "init",
        )
    )
    if n < 0 or min_size <= 0:
        return [], events
    if n == 0:
        step += 1
        events.append(
            TraceEvent(step, {"n": 0, "buf": [], "out_len": 1}, "n==0 → [[]]")
        )
        return [[]], events

    out: list[list] = []
    buf: list = []

    def dfs(remain: int, max_part: int) -> None:
        nonlocal step
        if remain == 0:
            out.append(buf.copy())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": 0,
                        "max_part": max_part,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    "emit",
                )
            )
            return
        if remain < min_size:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": remain,
                        "max_part": max_part,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    f"prune remain={remain} < min_size={min_size}",
                )
            )
            return
        p = max_part if max_part <= remain else remain
        while p >= min_size:
            buf.append(p)
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": remain - p,
                        "max_part": p,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    f"take part {p}",
                )
            )
            dfs(remain - p, p)
            buf.pop()
            p -= 1

    dfs(n, n)
    return out, events


def trace_compositions(n: int) -> tuple[int, list[TraceEvent]]:
    """Step ordered composition DFS; oracle is composition count (int)."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "remain": n, "buf": [], "count": 0}, "init")
    )
    if n < 0:
        return 0, events
    if n == 0:
        step += 1
        events.append(
            TraceEvent(step, {"n": 0, "count": 1}, "n==0 → 1 empty composition")
        )
        return 1, events

    count = 0
    buf: list = []

    def dfs(remain: int) -> None:
        nonlocal step, count
        if remain == 0:
            count += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": 0,
                        "buf": buf.copy(),
                        "count": count,
                    },
                    "emit composition",
                )
            )
            return
        for p in range(1, remain + 1):
            buf.append(p)
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": remain - p,
                        "buf": buf.copy(),
                        "count": count,
                    },
                    f"take part {p}",
                )
            )
            dfs(remain - p)
            buf.pop()

    dfs(n)
    # Sanity: count == 2^{n-1}
    assert count == (1 << (n - 1))
    return count, events


def trace_partition_count(n: int) -> tuple[int, list[TraceEvent]]:
    """Step recursive p(n) count-only (no list emit, no DP table)."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "remain": n, "max_part": n}, "init")
    )
    if n < 0:
        step += 1
        events.append(TraceEvent(step, {"n": n, "result": 0}, "n<0 → 0"))
        return 0, events
    if n == 0:
        step += 1
        events.append(TraceEvent(step, {"n": 0, "result": 1}, "n==0 → 1"))
        return 1, events

    def cnt(remain: int, max_part: int) -> int:
        nonlocal step
        if remain == 0:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"remain": 0, "max_part": max_part, "add": 1},
                    "base remain==0 → +1",
                )
            )
            return 1
        if remain < 0 or max_part == 0:
            return 0
        total = 0
        p = 1
        while p <= max_part and p <= remain:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "remain": remain,
                        "max_part": max_part,
                        "p": p,
                        "next_remain": remain - p,
                    },
                    f"branch p={p}",
                )
            )
            total += cnt(remain - p, p)
            p += 1
        return total

    result = cnt(n, n)
    step += 1
    events.append(
        TraceEvent(step, {"n": n, "result": result}, f"p({n}) = {result}")
    )
    return result, events


# ---------------------------------------------------------------------------
# Demos
# ---------------------------------------------------------------------------


def demo_integer_partitions() -> list[list]:
    result = integer_partitions(4)
    assert [4] in result and [3, 1] in result and [2, 2] in result
    assert [2, 1, 1] in result and [1, 1, 1, 1] in result
    assert len(result) == 5
    assert integer_partitions(1) == [[1]]
    assert integer_partitions(0) == [[]]
    assert [1, 3] not in result  # order fixed nonincreasing
    assert partition_count(4) == 5  # smoke: count-only agrees
    tr, events = trace_integer_partitions(4)
    assert tr == result and events
    return result


def demo_set_partitions() -> int:
    """Demo checks full Bell enumeration; returns Bell count for assertability."""
    sp = set_partitions([1, 2, 3])
    assert len(sp) == 5
    assert set_partitions([]) == [[]]
    assert set_partitions([1]) == [[[1]]]
    assert len(set_partitions([1, 2])) == 2  # {{1,2}} and {{1},{2}}
    result = set_partition_count([1, 2, 3])
    assert result == 5
    tr, events = trace_set_partitions([1, 2, 3])
    assert tr == 5 and events
    return result


def demo_partitions_min_part() -> list[list]:
    result = partitions_min_part(6, 2)
    assert [6] in result and [4, 2] in result and [3, 3] in result
    assert [2, 2, 2] in result
    assert [3, 2, 1] not in result
    assert [1, 1, 1, 1, 1, 1] not in result
    r5 = partitions_min_part(5, 3)
    assert r5 == [[5]]  # 3+2 invalid: part 2 < min_size 3
    assert [3, 3] in partitions_min_part(6, 3)
    assert [4, 2] not in partitions_min_part(6, 3)
    assert partitions_min_part(3, 4) == []
    tr, events = trace_partitions_min_part(6, 2)
    assert tr == result and events
    return result


def demo_compositions() -> int:
    """Contrast compositions vs partitions; return composition count (int)."""
    c = compositions(3)
    p = integer_partitions(3)
    assert len(c) == 4  # 3; 1+2; 2+1; 1+1+1
    assert [1, 2] in c and [2, 1] in c
    assert len(p) == 3  # 3; 2+1; 1+1+1
    assert [2, 1] in p and [1, 2] not in p
    assert len(compositions(4)) == 8
    assert len(integer_partitions(4)) == 5
    result = composition_count(3)
    assert result == 4
    tr, events = trace_compositions(3)
    assert tr == 4 and events
    return result


def demo_partition_count() -> int:
    result = partition_count(4)
    assert partition_count(0) == 1
    assert partition_count(1) == 1
    assert result == 5
    assert partition_count(5) == 7
    assert partition_count(6) == 11
    assert partition_count(3) == 3
    # agrees with list enumerator
    for k in range(0, 8):
        assert partition_count(k) == len(integer_partitions(k))
    tr, events = trace_partition_count(4)
    assert tr == 5 and events
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RC = ["note-madp-meta-recursive-combinatorics"]
_META_RC_PM = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-integer-partition-desc-parts",
        band="B3",
        kind="pattern",
        category_id="combinatorics-partitions",
        meta_ids=list(_META_RC_PM),
        title="Integer partition desc parts",
        problem=(
            "Generate integer partitions of n as nonincreasing positive parts "
            "via backtracking: next part p with 1 ≤ p ≤ min(remain, max_part)."
        ),
        steps=[
            "dfs(remain, max_part)",
            "If remain==0 emit path",
            "p from min(max_part,remain) down to 1",
            "Append p; dfs(remain-p, p); pop",
            "p(4)=5; never emit ascending twins like [1,3]",
        ],
        input_kind="scalar_n",
        demo=demo_integer_partitions,
        trace_fn=trace_integer_partitions,
    ),
    Case(
        id="cat-madp-b3-set-partition-bell-assign-bin",
        band="B3",
        kind="pattern",
        category_id="combinatorics-partitions",
        meta_ids=list(_META_RC_PM),
        title="Set partition bell assign bin",
        problem=(
            "Set partitions (Bell): assign each element to an existing block "
            "or open a new block. Oracle result is Bell count (int); demo "
            "checks full nested block lists."
        ),
        steps=[
            "blocks = list of lists",
            "dfs(i): if i==n emit snapshot of blocks",
            "For each block: put a[i]; recurse; undo",
            "Also open a new block with a[i]",
            "Bell(3)=5; Bell(0)=1; Bell(2)=2",
        ],
        input_kind="array_only",
        demo=demo_set_partitions,
        trace_fn=trace_set_partitions,
    ),
    Case(
        id="cat-madp-b3-min-part-size-bound-prune",
        band="B3",
        kind="pattern",
        category_id="combinatorics-partitions",
        meta_ids=list(_META_RC_PM),
        title="Min part size bound prune",
        problem=(
            "Integer partitions of n with every part ≥ min_size (k). Prune "
            "when remain < min_size and remain > 0."
        ),
        steps=[
            "dfs(remain, max_part)",
            "If remain==0 emit; if remain<min_size return",
            "Parts from max_part down to min_size",
            "Append; dfs(remain-p, p); pop",
            "parts_min_part(5,3) → [[5]] only",
        ],
        input_kind="scalar_nk",
        demo=demo_partitions_min_part,
        trace_fn=trace_partitions_min_part,
    ),
    Case(
        id="cat-madp-b3-composition-vs-partition-order",
        band="B3",
        kind="pattern",
        category_id="combinatorics-partitions",
        meta_ids=list(_META_RC_PM),
        title="Composition vs partition order",
        problem=(
            "Compositions: ordered positive parts summing to n (2^{n-1}). "
            "Partitions: unordered, canonical nonincreasing (p(n)). Oracle "
            "returns composition count; demo contrasts both families."
        ),
        steps=[
            "Composition dfs: for p=1..remain unrestricted order",
            "Partition: enforce next part ≤ previous",
            "n=3: compositions 4 vs partitions 3",
            "n=4: compositions 8 vs partitions 5",
            "Return composition count (int)",
        ],
        input_kind="scalar_n",
        demo=demo_compositions,
        trace_fn=trace_compositions,
    ),
    Case(
        id="cat-madp-b3-partition-count-only-no-list",
        band="B3",
        kind="pattern",
        category_id="combinatorics-partitions",
        meta_ids=list(_META_RC),
        title="Partition count only no list",
        problem=(
            "Count p(n) via recursion only — no path-list allocation, no DP "
            "table. Agrees with len(integer_partitions(n))."
        ),
        steps=[
            "cnt(remain, max_part)",
            "Base remain==0 → 1; remain<0 → 0",
            "Sum over p=1..min(max_part,remain) of cnt(remain-p, p)",
            "p(0..6) = 1,1,2,3,5,7,11",
            "No list emit",
        ],
        input_kind="scalar_n",
        demo=demo_partition_count,
        trace_fn=trace_partition_count,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-combinatorics-partitions",
    band="B3",
    category_id="combinatorics-partitions",
    title="Combinatorics · Partitions",
    case_ids=[c.id for c in CASES],
    summary=(
        "Integer partitions (desc parts), Bell set partitions, min-part prune, "
        "composition vs partition counts, count-only p(n). Pure-Python process "
        "demos only."
    ),
)
