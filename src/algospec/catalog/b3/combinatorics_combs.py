"""Combinatorics · Combinations B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/combinatorics-combs/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
CLI primary prefers count (int) for large enumerations; demos keep full KB asserts.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers (hand-rolled combination process)
# ---------------------------------------------------------------------------


def combinations_start_all(a: list, k: int) -> list[list]:
    """C(n,k) via start-index BT. Manual only. Full enumerate."""
    n = len(a)
    if k < 0 or k > n:
        return []
    out: list[list] = []
    buf: list = []

    def dfs(start: int, need: int) -> None:
        if need == 0:
            out.append(buf.copy())
            return
        for i in range(start, n):
            if n - i < need:
                break
            buf.append(a[i])
            dfs(i + 1, need - 1)
            buf.pop()

    dfs(0, k)
    return out


def combinations_start(a: list, k: int) -> int:
    """CLI primary: C(n,k) count via start-index BT."""
    n = len(a)
    if k < 0 or k > n:
        return 0
    count = [0]
    # need remaining slots; start index only (no buffer storage)

    def dfs(start: int, need: int) -> None:
        if need == 0:
            count[0] += 1
            return
        for i in range(start, n):
            if n - i < need:
                break
            dfs(i + 1, need - 1)

    dfs(0, k)
    return count[0]


def combinations_binary_all(a: list, k: int) -> list[list]:
    """C(n,k) via include/skip binary tree. Full enumerate."""
    n = len(a)
    if k < 0 or k > n:
        return []
    out: list[list] = []
    buf: list = []

    def dfs(i: int) -> None:
        if len(buf) == k:
            out.append(buf.copy())
            return
        if i == n:
            return
        if len(buf) + (n - i) < k:
            return
        buf.append(a[i])
        dfs(i + 1)
        buf.pop()
        dfs(i + 1)

    dfs(0)
    return out


def combinations_binary(a: list, k: int) -> int:
    """CLI primary: C(n,k) count via include/skip tree."""
    n = len(a)
    if k < 0 or k > n:
        return 0
    count = [0]

    def dfs(i: int, chosen: int) -> None:
        if chosen == k:
            count[0] += 1
            return
        if i == n:
            return
        if chosen + (n - i) < k:
            return
        # include
        dfs(i + 1, chosen + 1)
        # skip
        dfs(i + 1, chosen)

    dfs(0, 0)
    return count[0]


def combinations_k_zero(a: list, k: int) -> list[list]:
    """C(n,k) with explicit k==0 → [[]] base. Nested lists (CLI + demo)."""
    n = len(a)
    if k < 0 or k > n:
        return []
    if k == 0:
        return [[]]
    out: list[list] = []
    buf: list = []

    def dfs(start: int, need: int) -> None:
        if need == 0:
            out.append(buf.copy())
            return
        for i in range(start, n):
            buf.append(a[i])
            dfs(i + 1, need - 1)
            buf.pop()

    dfs(0, k)
    return out


def combinations_with_rep_all(a: list, k: int) -> list[list]:
    """Combinations with repetition: length-k nondecreasing from a (sorted)."""
    n = len(a)
    if k < 0:
        return []
    if k == 0:
        return [[]]
    if n == 0:
        return []
    out: list[list] = []
    buf: list = []

    def dfs(start: int, need: int) -> None:
        if need == 0:
            out.append(buf.copy())
            return
        for i in range(start, n):
            buf.append(a[i])
            dfs(i, need - 1)  # reuse index i
            buf.pop()

    dfs(0, k)
    return out


def combinations_with_rep(a: list, k: int) -> int:
    """CLI primary: with-rep multiset count C(n+k-1, k) shapes."""
    n = len(a)
    if k < 0:
        return 0
    if k == 0:
        return 1
    if n == 0:
        return 0
    count = [0]

    def dfs(start: int, need: int) -> None:
        if need == 0:
            count[0] += 1
            return
        for i in range(start, n):
            dfs(i, need - 1)

    dfs(0, k)
    return count[0]


def combinations_lex(a: list, k: int) -> list[list]:
    """Emit C(n,k) in lexicographic order (a must be nondecreasing). Nested."""
    n = len(a)
    if k < 0 or k > n:
        return []
    out: list[list] = []
    buf: list = []

    def dfs(start: int) -> None:
        if len(buf) == k:
            out.append(buf.copy())
            return
        for i in range(start, n):
            if len(buf) + (n - i) < k:
                break
            buf.append(a[i])
            dfs(i + 1)
            buf.pop()

    dfs(0)
    return out


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_combinations_start(
    a: list, k: int
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    if k < 0 or k > n:
        events.append(
            TraceEvent(step, {"n": n, "k": k, "count": 0}, "k out of range → 0")
        )
        return 0, events
    count = [0]
    buf: list = []
    events.append(
        TraceEvent(step, {"n": n, "k": k, "buf": [], "count": 0}, "init")
    )

    def dfs(start: int, need: int) -> None:
        nonlocal step
        if need == 0:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "emit +1",
                )
            )
            return
        for i in range(start, n):
            if n - i < need:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"i": i, "need": need, "count": count[0]},
                        "bound break",
                    )
                )
                break
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "need": need - 1},
                    f"take a[{i}]={a[i]}",
                )
            )
            dfs(i + 1, need - 1)
            buf.pop()
            step += 1
            events.append(
                TraceEvent(step, {"buf": list(buf), "count": count[0]}, "pop")
            )

    dfs(0, k)
    return count[0], events


def trace_combinations_binary(
    a: list, k: int
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    if k < 0 or k > n:
        events.append(
            TraceEvent(step, {"n": n, "k": k, "count": 0}, "k out of range → 0")
        )
        return 0, events
    count = [0]
    buf: list = []
    events.append(
        TraceEvent(step, {"n": n, "k": k, "buf": [], "count": 0}, "init")
    )

    def dfs(i: int) -> None:
        nonlocal step
        if len(buf) == k:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "chosen==k +1",
                )
            )
            return
        if i == n:
            step += 1
            events.append(
                TraceEvent(step, {"i": i, "buf": list(buf)}, "end index prune")
            )
            return
        if len(buf) + (n - i) < k:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "k": k},
                    "remaining cannot fill",
                )
            )
            return
        buf.append(a[i])
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "buf": list(buf), "branch": "include"},
                f"include a[{i}]",
            )
        )
        dfs(i + 1)
        buf.pop()
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "buf": list(buf), "branch": "skip"},
                f"skip a[{i}]",
            )
        )
        dfs(i + 1)

    dfs(0)
    return count[0], events


def trace_combinations_k_zero(
    a: list, k: int
) -> tuple[list[list], list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    if k < 0 or k > n:
        events.append(
            TraceEvent(step, {"n": n, "k": k, "out": []}, "k out of range → []")
        )
        return [], events
    if k == 0:
        events.append(
            TraceEvent(step, {"n": n, "k": 0, "out": [[]]}, "k==0 base → [[]]")
        )
        return [[]], events
    out: list[list] = []
    buf: list = []
    events.append(
        TraceEvent(step, {"n": n, "k": k, "buf": [], "out": []}, "init k>0")
    )

    def dfs(start: int, need: int) -> None:
        nonlocal step
        if need == 0:
            out.append(buf.copy())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "out_len": len(out)},
                    "emit copy",
                )
            )
            return
        for i in range(start, n):
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "need": need - 1},
                    f"take a[{i}]",
                )
            )
            dfs(i + 1, need - 1)
            buf.pop()
            step += 1
            events.append(
                TraceEvent(step, {"buf": list(buf)}, "pop")
            )

    dfs(0, k)
    return out, events


def trace_combinations_with_rep(
    a: list, k: int
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    if k < 0:
        events.append(TraceEvent(step, {"k": k, "count": 0}, "k<0 → 0"))
        return 0, events
    if k == 0:
        events.append(TraceEvent(step, {"k": 0, "count": 1}, "k==0 → 1"))
        return 1, events
    if n == 0:
        events.append(TraceEvent(step, {"n": 0, "count": 0}, "empty types → 0"))
        return 0, events
    count = [0]
    buf: list = []
    events.append(
        TraceEvent(step, {"n": n, "k": k, "buf": [], "count": 0}, "init")
    )

    def dfs(start: int, need: int) -> None:
        nonlocal step
        if need == 0:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "with-rep leaf +1",
                )
            )
            return
        for i in range(start, n):
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "reuse": True},
                    f"take a[{i}] (reuse i)",
                )
            )
            dfs(i, need - 1)
            buf.pop()
            step += 1
            events.append(
                TraceEvent(step, {"buf": list(buf), "count": count[0]}, "pop")
            )

    dfs(0, k)
    return count[0], events


def trace_combinations_lex(
    a: list, k: int
) -> tuple[list[list], list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    if k < 0 or k > n:
        events.append(
            TraceEvent(step, {"n": n, "k": k, "out": []}, "k out of range → []")
        )
        return [], events
    out: list[list] = []
    buf: list = []
    events.append(
        TraceEvent(step, {"a": list(a), "k": k, "buf": [], "out": []}, "init")
    )

    def dfs(start: int) -> None:
        nonlocal step
        if len(buf) == k:
            out.append(buf.copy())
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "out": [list(x) for x in out]},
                    "lex emit",
                )
            )
            return
        for i in range(start, n):
            if len(buf) + (n - i) < k:
                step += 1
                events.append(
                    TraceEvent(step, {"i": i, "buf": list(buf)}, "prune break")
                )
                break
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf)},
                    f"monotonic take a[{i}]",
                )
            )
            dfs(i + 1)
            buf.pop()
            step += 1
            events.append(
                TraceEvent(step, {"buf": list(buf)}, "pop")
            )

    dfs(0)
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos — full KB asserts
# ---------------------------------------------------------------------------


def demo_combinations_start() -> int:
    c = combinations_start_all([1, 2, 3, 4], 2)
    assert len(c) == 6
    assert [1, 2] in c and [3, 4] in c and [2, 1] not in c
    assert combinations_start_all([1, 2, 3], 3) == [[1, 2, 3]]
    assert combinations_start_all([1, 2], 0) == [[]]
    assert combinations_start_all([1], 2) == []
    result = combinations_start([1, 2, 3, 4], 2)
    assert result == 6
    assert combinations_start([1, 2], 0) == 1
    assert combinations_start([1], 2) == 0
    return result


def demo_combinations_binary() -> int:
    c = combinations_binary_all([1, 2, 3], 2)
    assert len(c) == 3
    assert [1, 2] in c and [1, 3] in c and [2, 3] in c
    assert combinations_binary_all([1, 2, 3], 0) == [[]]
    assert combinations_binary_all([], 0) == [[]]
    result = combinations_binary([1, 2, 3], 2)
    assert result == 3
    assert combinations_binary([1, 2, 3], 0) == 1
    assert combinations_binary([], 0) == 1
    return result


def demo_combinations_k_zero() -> list[list]:
    result = combinations_k_zero([1, 2, 3], 0)
    assert result == [[]]
    assert combinations_k_zero([], 0) == [[]]
    assert combinations_k_zero([1, 2, 3], 1) == [[1], [2], [3]]
    assert len(combinations_k_zero([1, 2, 3, 4], 2)) == 6
    return result


def demo_combinations_with_rep() -> int:
    r = combinations_with_rep_all([1, 2, 3], 2)
    assert len(r) == 6  # 11,12,13,22,23,33
    assert [1, 1] in r and [2, 2] in r and [1, 2] in r
    assert [2, 1] not in r
    assert combinations_with_rep_all([1, 2], 0) == [[]]
    assert combinations_with_rep_all([5], 3) == [[5, 5, 5]]
    result = combinations_with_rep([1, 2, 3], 2)
    assert result == 6
    assert combinations_with_rep([1, 2], 0) == 1
    assert combinations_with_rep([5], 3) == 1
    return result


def demo_combinations_lex() -> list[list]:
    result = combinations_lex([1, 2, 3, 4], 2)
    assert result == [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]
    assert combinations_lex([1, 2, 3], 1) == [[1], [2], [3]]
    assert combinations_lex([1, 2, 3], 3) == [[1, 2, 3]]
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
        id="cat-madp-b3-start-index-choose-k-recurse",
        band="B3",
        kind="pattern",
        category_id="combinatorics-combs",
        meta_ids=list(_META_RC_PM),
        title="Start index choose k recurse",
        problem=(
            "C(n,k) via start index: for i in start..n, push a[i], recurse i+1, "
            "pop. CLI primary returns count C(n,k)."
        ),
        steps=[
            "dfs(start, need)",
            "if need==0 count++",
            "for i in start..n-1: append; dfs(i+1, need-1); pop",
            "bound: n-i < need → break",
        ],
        input_kind="array_k",
        demo=demo_combinations_start,
        trace_fn=trace_combinations_start,
    ),
    Case(
        id="cat-madp-b3-include-skip-binary-comb-tree",
        band="B3",
        kind="pattern",
        category_id="combinatorics-combs",
        meta_ids=list(_META_RC_PM),
        title="Include skip binary comb tree",
        problem=(
            "Binary tree include/skip each index; emit only when chosen count "
            "== k. CLI primary returns count."
        ),
        steps=[
            "dfs(i): if chosen==k count++",
            "if i==n or remaining cannot fill: return",
            "include a[i] then skip a[i]",
            "No power-set emit at wrong leaves",
        ],
        input_kind="array_k",
        demo=demo_combinations_binary,
        trace_fn=trace_combinations_binary,
    ),
    Case(
        id="cat-madp-b3-k-zero-base-emit-one-empty",
        band="B3",
        kind="pattern",
        category_id="combinatorics-combs",
        meta_ids=list(_META_RC),
        title="K zero base emit one empty",
        problem=(
            "Base: k==0 emits one empty combination; C(n,0)=1 for all n. "
            "CLI returns nested lists ([[]] for k=0)."
        ),
        steps=[
            "if k==0: out=[[]]; return",
            "if k>n: []",
            "else standard start-index",
            "C(n,0)=1 pin for empty and nonempty a",
        ],
        input_kind="array_k",
        demo=demo_combinations_k_zero,
        trace_fn=trace_combinations_k_zero,
    ),
    Case(
        id="cat-madp-b3-combinations-with-rep-reuse-i",
        band="B3",
        kind="pattern",
        category_id="combinatorics-combs",
        meta_ids=list(_META_RC_PM),
        title="Combinations with rep reuse i",
        problem=(
            "Combinations with repetition: recurse with same i allowed "
            "(nondecreasing path). CLI primary returns count."
        ),
        steps=[
            "dfs(start, need)",
            "for i in start..n-1: append a[i]; dfs(i, need-1); pop",
            "start stays ≤ i (reuse)",
            "k==0 → count 1",
        ],
        input_kind="array_k",
        demo=demo_combinations_with_rep,
        trace_fn=trace_combinations_with_rep,
    ),
    Case(
        id="cat-madp-b3-lex-order-emit-monotonic-path",
        band="B3",
        kind="pattern",
        category_id="combinatorics-combs",
        meta_ids=list(_META_RC_PM),
        title="Lex order emit monotonic path",
        problem=(
            "Start-index BT emits combinations in lex order when a is sorted "
            "ascending. CLI returns nested lists in lex order."
        ),
        steps=[
            "a nondecreasing",
            "always take i >= start",
            "path indices increase → lex emit order",
            "return full nested list for small inputs",
        ],
        input_kind="array_k",
        demo=demo_combinations_lex,
        trace_fn=trace_combinations_lex,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-combinatorics-combs",
    band="B3",
    category_id="combinatorics-combs",
    title="Combinatorics · Combinations",
    case_ids=[c.id for c in CASES],
    summary=(
        "Unordered k-subsets: start-index C(n,k), include/skip tree, k=0 base, "
        "with-repetition, lex monotonic emit. Count-first CLI; full demos."
    ),
)
