"""Recursion-fundamentals B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/recursion-fundamentals/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled recursive process)
# ---------------------------------------------------------------------------


def factorial(n: int) -> int:
    """n! for n >= 0. Base-case guard before any recursive call."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)


def fib(n: int) -> int:
    """Naive branching fib; n >= 0. Primary for stack-frame depth case."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n
    return fib(n - 1) + fib(n - 2)


def fib_trace(
    n: int, depth: int = 0, log: list[tuple[int, int]] | None = None
) -> int:
    """Naive fib; append (n, depth) enter frames to log."""
    if log is None:
        log = []
    log.append((n, depth))
    if n <= 1:
        return n
    return fib_trace(n - 1, depth + 1, log) + fib_trace(n - 2, depth + 1, log)


def max_depth(log: list[tuple[int, int]]) -> int:
    m = 0
    for _, d in log:
        if d > m:
            m = d
    return m


def sum_tail(n: int, acc: int = 0) -> int:
    """Tail-shaped: last action is recurse; acc holds combine. Sum 0..n."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return acc
    return sum_tail(n - 1, acc + n)


def sum_branch(n: int) -> int:
    """Branch-shaped: combine after subcall returns. Sum 0..n."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0
    return n + sum_branch(n - 1)


def merge_sorted(a: list[int], b: list[int]) -> list[int]:
    """Combine two sorted lists; inputs not mutated."""
    i, j = 0, 0
    out: list[int] = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    while i < len(a):
        out.append(a[i])
        i += 1
    while j < len(b):
        out.append(b[j])
        j += 1
    return out


def mergesort(a: list[int]) -> list[int]:
    """Divide both halves, combine by merge after both return."""
    n = len(a)
    if n <= 1:
        return list(a)
    mid = n // 2
    left = mergesort(a[:mid])
    right = mergesort(a[mid:])
    return merge_sorted(left, right)


def is_odd(n: int) -> bool:
    """True iff n odd. Peer of is_even. Pre: n >= 0."""
    if n == 0:
        return False
    return is_even(n - 1)


def is_even(n: int) -> bool:
    """True iff n even. Mutually recurses with is_odd. Pre: n >= 0."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return True
    return is_odd(n - 1)


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_factorial(n: int) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0

    def walk(k: int, depth: int) -> int:
        nonlocal step
        if k == 0 or k == 1:
            events.append(
                TraceEvent(
                    step,
                    {"n": k, "depth": depth, "base": True, "result": 1},
                    "base → 1",
                )
            )
            step += 1
            return 1
        events.append(
            TraceEvent(
                step,
                {"n": k, "depth": depth, "base": False, "result": None},
                "enter · recurse n-1",
            )
        )
        step += 1
        sub = walk(k - 1, depth + 1)
        res = k * sub
        events.append(
            TraceEvent(
                step,
                {"n": k, "depth": depth, "sub": sub, "result": res},
                "combine n * fact(n-1)",
            )
        )
        step += 1
        return res

    if n < 0:
        events.append(TraceEvent(0, {"n": n}, "reject negative"))
        raise ValueError("n must be non-negative")
    result = walk(n, 0)
    return result, events


def trace_fib(n: int) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    log: list[tuple[int, int]] = []

    def walk(k: int, depth: int) -> int:
        nonlocal step
        log.append((k, depth))
        events.append(
            TraceEvent(
                step,
                {
                    "n": k,
                    "depth": depth,
                    "peak": max_depth(log),
                    "frames": len(log),
                },
                "enter" if k > 1 else "base",
            )
        )
        step += 1
        if k <= 1:
            return k
        return walk(k - 1, depth + 1) + walk(k - 2, depth + 1)

    if n < 0:
        raise ValueError("n must be non-negative")
    result = walk(n, 0)
    events.append(
        TraceEvent(
            step,
            {"n": n, "result": result, "peak_depth": max_depth(log)},
            "done",
        )
    )
    return result, events


def trace_sum_tail(n: int) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    k = n
    acc = 0
    events.append(
        TraceEvent(step, {"n": k, "acc": acc}, "init tail")
    )
    step += 1
    while k > 0:
        acc = acc + k
        k = k - 1
        events.append(
            TraceEvent(
                step,
                {"n": k, "acc": acc},
                "tail step · acc += n; n -= 1",
            )
        )
        step += 1
    result = sum_tail(n)
    assert result == acc
    events.append(
        TraceEvent(step, {"n": 0, "acc": acc, "result": result}, "base acc")
    )
    return result, events


def trace_mergesort(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0

    def walk(buf: list[int], depth: int) -> list[int]:
        nonlocal step
        n = len(buf)
        if n <= 1:
            out = list(buf)
            events.append(
                TraceEvent(
                    step,
                    {"a": list(buf), "depth": depth, "result": out},
                    "base size<=1",
                )
            )
            step += 1
            return out
        mid = n // 2
        events.append(
            TraceEvent(
                step,
                {"a": list(buf), "mid": mid, "depth": depth},
                "split",
            )
        )
        step += 1
        left = walk(buf[:mid], depth + 1)
        right = walk(buf[mid:], depth + 1)
        merged = merge_sorted(left, right)
        events.append(
            TraceEvent(
                step,
                {
                    "left": list(left),
                    "right": list(right),
                    "merged": list(merged),
                    "depth": depth,
                },
                "combine merge",
            )
        )
        step += 1
        return merged

    result = walk(list(a), 0)
    return result, events


def trace_is_even(n: int) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    k = n
    which = "even"
    while True:
        events.append(
            TraceEvent(
                step,
                {"n": k, "fn": which},
                f"is_{which}({k})",
            )
        )
        step += 1
        if k == 0:
            result = which == "even"
            events.append(
                TraceEvent(
                    step,
                    {"n": 0, "fn": which, "result": result},
                    "base",
                )
            )
            return result, events
        k = k - 1
        which = "odd" if which == "even" else "even"


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_factorial() -> int:
    result = factorial(5)
    assert result == 120
    assert factorial(0) == 1
    assert factorial(1) == 1
    assert factorial(3) == 6
    return result


def demo_fib() -> int:
    log: list[tuple[int, int]] = []
    result = fib_trace(5, log=log)
    assert result == 5
    assert fib(5) == 5
    assert fib(0) == 0
    assert fib(1) == 1
    assert fib(6) == 8
    assert max_depth(log) == 4
    assert (5, 0) in log
    return result


def demo_sum_tail() -> int:
    result = sum_tail(5)
    assert result == 15
    assert sum_tail(0) == 0
    assert sum_tail(4) == 10
    assert sum_branch(5) == 15
    assert sum_branch(0) == 0
    return result


def demo_mergesort() -> list[int]:
    result = mergesort([3, 1, 4, 1, 5])
    assert result == [1, 1, 3, 4, 5]
    assert mergesort([]) == []
    assert mergesort([2]) == [2]
    assert mergesort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]
    src = [9, 1, 8]
    assert mergesort(src) == [1, 8, 9]
    assert src == [9, 1, 8]
    return result


def demo_is_even() -> bool:
    result = is_even(4)
    assert result is True
    assert is_even(0) is True
    assert is_even(1) is False
    assert is_even(7) is False
    assert is_odd(0) is False
    assert is_odd(3) is True
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RC = ["note-madp-meta-recursive-combinatorics"]
_META_RC_RES = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-resource-model",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-base-case-before-recurse-guard",
        band="B3",
        kind="pattern",
        category_id="recursion-fundamentals",
        meta_ids=list(_META_RC),
        title="Base case before recurse guard",
        problem=(
            "Every recursive definition evaluates a base-case guard before any "
            "self-call. Demo: factorial — if n in {0,1} return 1 else n*fact(n-1)."
        ),
        steps=[
            "State domain + base values explicitly",
            "Write if base: return before any recursive call",
            "Ensure recursive args make progress (μ decreases)",
            "Combine only on the non-base branch",
            "Assert empty / unit / small n",
        ],
        input_kind="scalar_n",
        demo=demo_factorial,
        trace_fn=trace_factorial,
    ),
    Case(
        id="cat-madp-b3-stack-frame-trace-depth-table",
        band="B3",
        kind="pattern",
        category_id="recursion-fundamentals",
        meta_ids=list(_META_RC_RES),
        title="Stack frame trace depth table",
        problem=(
            "Build a depth table of stack frames (arg, depth) for a recursive walk. "
            "Peak depth is aux space under the resource model. Demo: naive fib."
        ),
        steps=[
            "Pass depth+1 into each recursive call",
            "Log enter events (n, depth) before branching",
            "Base returns without further frames",
            "max(depth) over log = peak stack height",
            "Pair with time count if needed; keep space honest",
        ],
        input_kind="scalar_n",
        demo=demo_fib,
        trace_fn=trace_fib,
    ),
    Case(
        id="cat-madp-b3-tail-vs-branch-recurse-shape",
        band="B3",
        kind="pattern",
        category_id="recursion-fundamentals",
        meta_ids=list(_META_RC_RES),
        title="Tail vs branch recurse shape",
        problem=(
            "Distinguish tail (self-call is last action; accumulator) vs branch "
            "(combine after subcall). Primary: sum_tail(n) → sum 0..n."
        ),
        steps=[
            "Tail: last action = single recurse; acc holds combine",
            "Branch: frame stays live for post-return work",
            "Binary branch (fib) explodes call tree",
            "Assert sum_tail == sum_branch on same n",
        ],
        input_kind="scalar_n",
        demo=demo_sum_tail,
        trace_fn=trace_sum_tail,
    ),
    Case(
        id="cat-madp-b3-return-combine-after-subcalls",
        band="B3",
        kind="pattern",
        category_id="recursion-fundamentals",
        meta_ids=list(_META_RC),
        title="Return combine after subcalls",
        problem=(
            "Subproblems return values; parent combines them after all needed "
            "subcalls finish. Demo: mergesort — recurse halves, then merge."
        ),
        steps=[
            "Base: size ≤ 1 returns a copy",
            "Issue both half-subcalls; bind results",
            "Pure merge on those results",
            "Return combined list only",
            "Assert empty / unit / multi-element",
        ],
        input_kind="array_only",
        demo=demo_mergesort,
        trace_fn=trace_mergesort,
    ),
    Case(
        id="cat-madp-b3-mutual-recurse-two-fun-contract",
        band="B3",
        kind="pattern",
        category_id="recursion-fundamentals",
        meta_ids=list(_META_RC),
        title="Mutual recurse two-fun contract",
        problem=(
            "Two functions call each other with a joint base/progress contract. "
            "Demo: is_even ↔ is_odd; bases at 0; μ = n decreases by 1 each hop."
        ),
        steps=[
            "Write joint pre/post for the pair",
            "Each function has base that stops the chain",
            "Non-base: call the peer with smaller measure",
            "No hidden shared mutator in the demo",
            "Assert both entry points",
        ],
        input_kind="scalar_n",
        demo=demo_is_even,
        trace_fn=trace_is_even,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-recursion-fundamentals",
    band="B3",
    category_id="recursion-fundamentals",
    title="Recursion fundamentals",
    case_ids=[c.id for c in CASES],
    summary=(
        "Recursion process machine: base-before-call, stack-frame depth table, "
        "tail vs branch shape, return-combine after subcalls, mutual two-fun contract."
    ),
)
