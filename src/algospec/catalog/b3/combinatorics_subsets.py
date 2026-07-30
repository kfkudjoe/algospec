"""Combinatorics · Subsets B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/combinatorics-subsets/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers (include/exclude DFS, masks, prune, multiset)
# ---------------------------------------------------------------------------


def power_set_dfs(a: list) -> list[list]:
    """All subsets via include/exclude DFS; emit at leaves i==n."""
    n = len(a)
    out: list[list] = []
    buf: list = []

    def dfs(i: int) -> None:
        if i == n:
            out.append(buf.copy())
            return
        # include
        buf.append(a[i])
        dfs(i + 1)
        buf.pop()
        # exclude
        dfs(i + 1)

    dfs(0)
    return out


def power_set_masks(a: list) -> list[list]:
    """All subsets via manual mask loop 0..2^n-1; bit i selects a[i]."""
    n = len(a)
    out: list[list] = []
    total = 1 << n
    for mask in range(total):
        cur: list = []
        for i in range(n):
            if mask & (1 << i):
                cur.append(a[i])
        out.append(cur)
    return out


def subset_sum(a: list, target: int) -> list[list]:
    """Subsets summing to target. Expects nondecreasing nonnegative a.

    Manual BT + prune on a[i] > remain; skip multiset twins at same depth.
    """
    n = len(a)
    out: list[list] = []
    buf: list = []

    def dfs(start: int, remain: int) -> None:
        if remain == 0:
            out.append(buf.copy())
            return
        for i in range(start, n):
            if a[i] > remain:
                break
            if i > start and a[i] == a[i - 1]:
                continue
            buf.append(a[i])
            dfs(i + 1, remain - a[i])
            buf.pop()

    dfs(0, target)
    return out


def power_set_emit_first(a: list) -> list[list]:
    """Power set cascade: emit path at every node; empty emitted at root first."""
    n = len(a)
    out: list[list] = []
    buf: list = []

    def dfs(start: int) -> None:
        out.append(buf.copy())
        for i in range(start, n):
            buf.append(a[i])
            dfs(i + 1)
            buf.pop()

    dfs(0)
    return out


def subsets_dedupe(a: list) -> list[list]:
    """Unique subsets of multiset. Caller passes nondecreasing a."""
    n = len(a)
    out: list[list] = []
    buf: list = []

    def dfs(start: int) -> None:
        out.append(buf.copy())
        for i in range(start, n):
            if i > start and a[i] == a[i - 1]:
                continue
            buf.append(a[i])
            dfs(i + 1)
            buf.pop()

    dfs(0)
    return out


# ---------------------------------------------------------------------------
# Trace steppers (result must match solver on same inputs)
# ---------------------------------------------------------------------------


def trace_power_set_dfs(a: list) -> tuple[list[list], list[TraceEvent]]:
    """Step include/exclude DFS; result is full power set (leaf emit)."""
    events: list[TraceEvent] = []
    n = len(a)
    out: list[list] = []
    buf: list = []
    step = 0
    events.append(
        TraceEvent(step, {"i": None, "n": n, "buf": [], "out_len": 0}, "init")
    )

    def dfs(i: int) -> None:
        nonlocal step
        if i == n:
            out.append(buf.copy())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "n": n, "buf": buf.copy(), "out_len": len(out)},
                    "emit leaf",
                )
            )
            return
        buf.append(a[i])
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "n": n, "buf": buf.copy(), "out_len": len(out)},
                f"include a[{i}]={a[i]}",
            )
        )
        dfs(i + 1)
        buf.pop()
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "n": n, "buf": buf.copy(), "out_len": len(out)},
                f"exclude a[{i}]={a[i]}",
            )
        )
        dfs(i + 1)

    dfs(0)
    return out, events


def trace_power_set_masks(a: list) -> tuple[list[list], list[TraceEvent]]:
    """Step mask enum 0..2^n-1; result matches power_set_masks."""
    events: list[TraceEvent] = []
    n = len(a)
    total = 1 << n
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "total": total, "mask": None, "subset": None},
            "init",
        )
    )
    out: list[list] = []
    for mask in range(total):
        cur: list = []
        for i in range(n):
            if mask & (1 << i):
                cur.append(a[i])
        out.append(list(cur))
        step += 1
        events.append(
            TraceEvent(
                step,
                {"n": n, "total": total, "mask": mask, "subset": list(cur)},
                f"mask={mask} → {cur}",
            )
        )
    return out, events


def trace_subset_sum(a: list, target: int) -> tuple[list[list], list[TraceEvent]]:
    """Step subset-sum prune DFS; result is nested paths with sum==target."""
    events: list[TraceEvent] = []
    n = len(a)
    out: list[list] = []
    buf: list = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "start": None,
                "remain": target,
                "buf": [],
                "out_len": 0,
            },
            "init",
        )
    )

    def dfs(start: int, remain: int) -> None:
        nonlocal step
        if remain == 0:
            out.append(buf.copy())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "start": start,
                        "remain": 0,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    "emit path",
                )
            )
            return
        for i in range(start, n):
            if a[i] > remain:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "start": start,
                            "i": i,
                            "remain": remain,
                            "buf": buf.copy(),
                            "out_len": len(out),
                        },
                        f"prune a[{i}]={a[i]} > remain={remain}",
                    )
                )
                break
            if i > start and a[i] == a[i - 1]:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "start": start,
                            "i": i,
                            "remain": remain,
                            "buf": buf.copy(),
                            "out_len": len(out),
                        },
                        f"skip twin a[{i}]={a[i]}",
                    )
                )
                continue
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "start": start,
                        "i": i,
                        "remain": remain - a[i],
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    f"take a[{i}]={a[i]}",
                )
            )
            dfs(i + 1, remain - a[i])
            buf.pop()

    dfs(0, target)
    return out, events


def trace_power_set_emit_first(a: list) -> tuple[list[list], list[TraceEvent]]:
    """Step cascade emit-first power set; empty is first emit."""
    events: list[TraceEvent] = []
    n = len(a)
    out: list[list] = []
    buf: list = []
    step = 0
    events.append(
        TraceEvent(step, {"start": None, "buf": [], "out_len": 0}, "init")
    )

    def dfs(start: int) -> None:
        nonlocal step
        out.append(buf.copy())
        step += 1
        events.append(
            TraceEvent(
                step,
                {"start": start, "buf": buf.copy(), "out_len": len(out)},
                "emit (cascade)",
            )
        )
        for i in range(start, n):
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "start": start,
                        "i": i,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    f"push a[{i}]={a[i]}",
                )
            )
            dfs(i + 1)
            buf.pop()

    dfs(0)
    return out, events


def trace_subsets_dedupe(a: list) -> tuple[list[list], list[TraceEvent]]:
    """Step multiset-unique cascade subsets; skip equal twins at same depth."""
    events: list[TraceEvent] = []
    n = len(a)
    out: list[list] = []
    buf: list = []
    step = 0
    events.append(
        TraceEvent(step, {"start": None, "buf": [], "out_len": 0}, "init")
    )

    def dfs(start: int) -> None:
        nonlocal step
        out.append(buf.copy())
        step += 1
        events.append(
            TraceEvent(
                step,
                {"start": start, "buf": buf.copy(), "out_len": len(out)},
                "emit",
            )
        )
        for i in range(start, n):
            if i > start and a[i] == a[i - 1]:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "start": start,
                            "i": i,
                            "buf": buf.copy(),
                            "out_len": len(out),
                        },
                        f"skip twin a[{i}]={a[i]}",
                    )
                )
                continue
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "start": start,
                        "i": i,
                        "buf": buf.copy(),
                        "out_len": len(out),
                    },
                    f"push a[{i}]={a[i]}",
                )
            )
            dfs(i + 1)
            buf.pop()

    dfs(0)
    return out, events


# ---------------------------------------------------------------------------
# Demos (self-check; return primary oracle-friendly result)
# ---------------------------------------------------------------------------


def demo_power_set_dfs() -> list[list]:
    result = power_set_dfs([1, 2])
    assert len(result) == 4
    assert [] in result and [1, 2] in result and [1] in result and [2] in result
    assert power_set_dfs([]) == [[]]
    assert len(power_set_dfs([1, 2, 3])) == 8
    tr, events = trace_power_set_dfs([1, 2])
    assert tr == result and events
    return result


def demo_power_set_masks() -> list[list]:
    result = power_set_masks([1, 2])
    assert result == [[], [1], [2], [1, 2]]
    assert len(power_set_masks([1, 2, 3])) == 8
    assert power_set_masks([]) == [[]]
    tr, events = trace_power_set_masks([1, 2])
    assert tr == result and events
    return result


def demo_subset_sum() -> list[list]:
    result = subset_sum([1, 2, 3, 6, 7], 6)
    assert [1, 2, 3] in result and [6] in result
    assert [7] not in result
    assert subset_sum([2, 3, 5], 1) == []
    assert subset_sum([1, 1, 1], 2) == [[1, 1]]
    assert subset_sum([], 0) == [[]]
    tr, events = trace_subset_sum([1, 2, 3, 6, 7], 6)
    assert tr == result and events
    return result


def demo_power_set_emit_first() -> list[list]:
    result = power_set_emit_first([1, 2, 3])
    assert result[0] == []
    assert len(result) == 8
    assert [1, 2, 3] in result
    assert power_set_emit_first([]) == [[]]
    assert power_set_emit_first([9]) == [[], [9]]
    tr, events = trace_power_set_emit_first([1, 2, 3])
    assert tr == result and events
    return result


def demo_subsets_dedupe() -> list[list]:
    result = subsets_dedupe([1, 2, 2])
    # unique: [], [1], [1,2], [1,2,2], [2], [2,2]
    assert len(result) == 6
    assert [] in result and [2, 2] in result and [1, 2, 2] in result
    assert subsets_dedupe([1, 1, 1]) == [[], [1], [1, 1], [1, 1, 1]]
    assert len(subsets_dedupe([1, 2, 3])) == 8
    tr, events = trace_subsets_dedupe([1, 2, 2])
    assert tr == result and events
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
        id="cat-madp-b3-include-exclude-power-set-dfs",
        band="B3",
        kind="pattern",
        category_id="combinatorics-subsets",
        meta_ids=list(_META_RC_PM),
        title="Include exclude power set dfs",
        problem=(
            "Enumerate the power set of a via include/exclude DFS at each "
            "index; emit path copies only at leaves i==n. Empty path is a "
            "valid subset. No itertools."
        ),
        steps=[
            "dfs(i): if i==n emit buf.copy()",
            "include a[i]; dfs(i+1); pop",
            "exclude: dfs(i+1)",
            "len == 2^n for distinct-element a",
            "Empty input → [[]]",
        ],
        input_kind="array_only",
        demo=demo_power_set_dfs,
        trace_fn=trace_power_set_dfs,
    ),
    Case(
        id="cat-madp-b3-bitmask-manual-enumerate-loop",
        band="B3",
        kind="pattern",
        category_id="combinatorics-subsets",
        meta_ids=list(_META_RC),
        title="Bitmask manual enumerate loop",
        problem=(
            "Enumerate all 2^n subsets by hand-rolled mask loop 0..2^n-1; "
            "bit i includes a[i]. Manual loops only — no itertools."
        ),
        steps=[
            "n = len(a); total = 1 << n",
            "For mask in 0..total-1",
            "Collect a[i] where mask & (1<<i)",
            "Append subset (empty elems → [[]])",
            "Return list of lists in mask order",
        ],
        input_kind="array_only",
        demo=demo_power_set_masks,
        trace_fn=trace_power_set_masks,
    ),
    Case(
        id="cat-madp-b3-subset-sum-target-prune-path",
        band="B3",
        kind="pattern",
        category_id="combinatorics-subsets",
        meta_ids=list(_META_RC_PM),
        title="Subset sum target prune path",
        problem=(
            "Find all subsets with sum==target via DFS; prune when a[i] > "
            "remain (nonneg sorted); skip multiset twins at the same depth. "
            "No DP table."
        ),
        steps=[
            "dfs(start, remain)",
            "If remain==0 emit path",
            "For i>=start: if a[i]>remain break (sorted)",
            "Skip twin when i>start and a[i]==a[i-1]",
            "Append; dfs(i+1, remain-a[i]); pop",
        ],
        input_kind="pair_sum",
        demo=demo_subset_sum,
        trace_fn=trace_subset_sum,
    ),
    Case(
        id="cat-madp-b3-empty-set-root-emit-first",
        band="B3",
        kind="pattern",
        category_id="combinatorics-subsets",
        meta_ids=list(_META_RC),
        title="Empty set root emit first",
        problem=(
            "Cascade/start-index power set: always emit current path at every "
            "node so empty set is emitted first at the root."
        ),
        steps=[
            "dfs(start): always emit buf first",
            "For i in start..n-1: append; dfs(i+1); pop",
            "ps[0] == []",
            "len == 2^n",
            "Empty input → [[]]",
        ],
        input_kind="array_only",
        demo=demo_power_set_emit_first,
        trace_fn=trace_power_set_emit_first,
    ),
    Case(
        id="cat-madp-b3-dedupe-multiset-subset-skip",
        band="B3",
        kind="pattern",
        category_id="combinatorics-subsets",
        meta_ids=list(_META_RC_PM),
        title="Dedupe multiset subset skip",
        problem=(
            "Unique subsets of a multiset: nondecreasing input; cascade emit; "
            "skip a[i]==a[i-1] when i>start (same-depth twin)."
        ),
        steps=[
            "Assume sorted nondecreasing a",
            "dfs(start): emit buf first",
            "If i>start and a[i]==a[i-1]: continue",
            "Append; dfs(i+1); pop",
            "len([1,1,1]) unique == 4",
        ],
        input_kind="array_only",
        demo=demo_subsets_dedupe,
        trace_fn=trace_subsets_dedupe,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-combinatorics-subsets",
    band="B3",
    category_id="combinatorics-subsets",
    title="Combinatorics · Subsets",
    case_ids=[c.id for c in CASES],
    summary=(
        "Power set: include/exclude DFS, manual bitmask enum, empty-root "
        "emit-first cascade, multiset-unique skip, subset-sum prune paths. "
        "Pure-Python process demos only."
    ),
)
