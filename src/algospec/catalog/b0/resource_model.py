"""Resource-model B0: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b0/resource-model/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from typing import Any

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers (CLI primary surfaces return ints)
# ---------------------------------------------------------------------------


def linear_search_ops(xs: list[int], target: int) -> int:
    """Comparison count for linear search. Unit: xs[i] == target.

    Hit → ops == index+1; miss → ops == n. CLI primary result is ops only.
    """
    ops = 0
    n = len(xs)
    for i in range(n):
        ops += 1
        if xs[i] == target:
            return ops
    return ops


def linear_search_index_ops(xs: list[int], target: int) -> tuple[int | None, int]:
    """KB-shaped: (index or None, comparison_count)."""
    ops = 0
    n = len(xs)
    for i in range(n):
        ops += 1
        if xs[i] == target:
            return i, ops
    return None, ops


def reverse_copy(a: list[int]) -> tuple[list[int], int]:
    """New list reversed. Return (result, aux_cells) where aux_cells = n."""
    n = len(a)
    out = [0] * n
    for i in range(n):
        out[i] = a[n - 1 - i]
    return out, n


def reverse_inplace_aux(a: list[int]) -> int:
    """Reverse on a working copy; return O(1) aux (lo/hi index state = 2).

    Does not mutate the caller's list. Prefer int aux for the in-place path
    (vs O(n) copy buffer).
    """
    buf = list(a)
    lo, hi = 0, len(buf) - 1
    aux_cells = 2  # lo, hi as O(1) index state
    while lo < hi:
        buf[lo], buf[hi] = buf[hi], buf[lo]
        lo += 1
        hi -= 1
    return aux_cells


def reverse_inplace_mutating(a: list[int]) -> int:
    """In-place reverse of ``a``; return aux_cells = 2 (lo/hi). Mutates ``a``."""
    lo, hi = 0, len(a) - 1
    aux_cells = 2
    while lo < hi:
        a[lo], a[hi] = a[hi], a[lo]
        lo += 1
        hi -= 1
    return aux_cells


def prep_then_pair_scan(n: int) -> int:
    """Closed-form total ops for Θ(n) prep + Θ(n²) nested body: n + n*n.

    CLI surface is scalar_n → int total.
    """
    return n + n * n


def prep_then_pair_scan_detail(xs: list[int]) -> dict[str, int]:
    """Instrument linear prep then nested pair visits (KB count model)."""
    n = len(xs)
    linear_ops = 0
    total = 0
    s = 0
    for x in xs:
        s += x
        linear_ops += 1
        total += 1
    quad_ops = 0
    for i in range(n):
        for j in range(n):
            _ = s + xs[i] + xs[j]
            quad_ops += 1
            total += 1
    return {"n": n, "linear": linear_ops, "quad": quad_ops, "total": total}


def search_ops(xs: list[int], target: int) -> int:
    """Comparisons until hit or exhaust (same unit as linear_search_ops)."""
    ops = 0
    for x in xs:
        ops += 1
        if x == target:
            return ops
    return ops


def worst_case_ops(n: int) -> int:
    """Adversary: target absent from 0..n-1 range list → ops == n."""
    xs = list(range(n))
    return search_ops(xs, -1)


def best_case_ops(n: int) -> int:
    """Lucky path: target at index 0 → ops == 1 (or 0 if n == 0)."""
    xs = list(range(n))
    return search_ops(xs, 0) if n else 0


def recursive_sum_depth(xs: list[int]) -> int:
    """Max stack depth for linear-chain recursive sum (root depth = 1).

    CLI primary: depth int. For length-n list, depth == n + 1 (root + n
    recursive steps to empty base).
    """
    max_depth = 0

    def go(i: int, depth: int) -> int:
        nonlocal max_depth
        if depth > max_depth:
            max_depth = depth
        if i >= len(xs):
            return 0
        return xs[i] + go(i + 1, depth + 1)

    go(0, 1)
    return max_depth


def recursive_sum_depth_pair(xs: list[int]) -> tuple[int, int]:
    """KB-shaped: (sum, max_depth)."""
    max_depth = 0

    def go(i: int, depth: int) -> int:
        nonlocal max_depth
        if depth > max_depth:
            max_depth = depth
        if i >= len(xs):
            return 0
        return xs[i] + go(i + 1, depth + 1)

    total = go(0, 1)
    return total, max_depth


def iterative_sum(xs: list[int]) -> tuple[int, int]:
    """Return (sum, depth_model). depth_model = 1 for the single frame."""
    s = 0
    for x in xs:
        s += x
    return s, 1


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers on same inputs)
# ---------------------------------------------------------------------------


def trace_linear_search_ops(
    xs: list[int], target: int
) -> tuple[int, list[TraceEvent]]:
    """Step through linear search; result = comparison count."""
    events: list[TraceEvent] = []
    ops = 0
    n = len(xs)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "ops": ops, "x": None, "target": target, "n": n},
            "init",
        )
    )
    for i in range(n):
        ops += 1
        step += 1
        hit = xs[i] == target
        note = "hit" if hit else "miss-continue"
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "ops": ops,
                    "x": xs[i],
                    "target": target,
                    "n": n,
                },
                note,
            )
        )
        if hit:
            return ops, events
    return ops, events


def trace_reverse_inplace_aux(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through two-index reverse on a copy; result = aux_cells (2)."""
    events: list[TraceEvent] = []
    buf = list(a)
    lo, hi = 0, len(buf) - 1
    aux_cells = 2
    step = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "aux": aux_cells, "a": list(buf)},
            "init lo/hi",
        )
    )
    while lo < hi:
        buf[lo], buf[hi] = buf[hi], buf[lo]
        lo += 1
        hi -= 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "aux": aux_cells, "a": list(buf)},
                "swap+shrink",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "aux": aux_cells, "a": list(buf)},
            "done · aux=2 indices",
        )
    )
    return aux_cells, events


def trace_prep_then_pair_scan(n: int) -> tuple[int, list[TraceEvent]]:
    """Emit linear + quadratic phases; result = n + n*n closed form."""
    events: list[TraceEvent] = []
    total = n + n * n
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "linear": n, "quad": n * n, "total": total},
            "model: total = n + n*n",
        )
    )
    # Instrument small n fully; for large n keep closed form only
    if n <= 8:
        linear_ops = 0
        for i in range(n):
            linear_ops += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "phase": "linear",
                        "i": i,
                        "linear_ops": linear_ops,
                        "total_so_far": linear_ops,
                    },
                    "prep touch",
                )
            )
        quad_ops = 0
        for i in range(n):
            for j in range(n):
                quad_ops += 1
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "phase": "quad",
                            "i": i,
                            "j": j,
                            "quad_ops": quad_ops,
                            "total_so_far": n + quad_ops,
                        },
                        "pair visit",
                    )
                )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"n": n, "linear": n, "quad": n * n, "total": total},
            "closed form",
        )
    )
    return total, events


def trace_worst_case_ops(n: int) -> tuple[int, list[TraceEvent]]:
    """Build 0..n-1 and search for absent target; result = n."""
    events: list[TraceEvent] = []
    xs = list(range(n))
    target = -1
    ops = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "xs": list(xs), "target": target, "ops": ops},
            "adversary: target absent",
        )
    )
    for i, x in enumerate(xs):
        ops += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "ops": ops, "target": target},
                "compare · continue",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"n": n, "ops": ops},
            "exhaust · worst-case ops == n",
        )
    )
    return ops, events


def trace_recursive_sum_depth(xs: list[int]) -> tuple[int, list[TraceEvent]]:
    """Simulate linear-chain recursion; result = max_depth."""
    events: list[TraceEvent] = []
    max_depth = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": 0, "depth": 1, "max_depth": 0, "n": len(xs)},
            "enter root",
        )
    )

    def go(i: int, depth: int) -> int:
        nonlocal max_depth, step
        if depth > max_depth:
            max_depth = depth
        step += 1
        if i >= len(xs):
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "depth": depth,
                        "max_depth": max_depth,
                        "n": len(xs),
                    },
                    "base empty suffix",
                )
            )
            return 0
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "depth": depth,
                    "max_depth": max_depth,
                    "val": xs[i],
                    "n": len(xs),
                },
                "frame · recurse",
            )
        )
        return xs[i] + go(i + 1, depth + 1)

    go(0, 1)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"max_depth": max_depth, "n": len(xs)},
            "done · depth is space",
        )
    )
    return max_depth, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables; KB asserts)
# ---------------------------------------------------------------------------


def demo_count_model_comparisons() -> int:
    idx, ops = linear_search_index_ops([10, 20, 30, 40], 30)
    assert idx == 2 and ops == 3
    idx2, ops2 = linear_search_index_ops([10, 20, 30, 40], 99)
    assert idx2 is None and ops2 == 4
    idx3, ops3 = linear_search_index_ops([], 1)
    assert idx3 is None and ops3 == 0
    # CLI surface: ops only
    assert linear_search_ops([10, 20, 30, 40], 30) == 3
    assert linear_search_ops([10, 20, 30, 40], 99) == 4
    assert linear_search_ops([], 1) == 0
    result = linear_search_ops([10, 20, 30, 40], 30)
    # trace parity
    tr, events = trace_linear_search_ops([10, 20, 30, 40], 30)
    assert tr == result and events
    return result


def demo_aux_space_vs_indices() -> int:
    src = [1, 2, 3, 4]
    copied, aux_c = reverse_copy(src)
    assert copied == [4, 3, 2, 1] and aux_c == 4 and src == [1, 2, 3, 4]

    src2 = [1, 2, 3, 4]
    aux_i = reverse_inplace_mutating(src2)
    assert src2 == [4, 3, 2, 1] and aux_i == 2
    assert aux_i < aux_c  # index state wins on space

    # CLI surface: non-mutating, returns inplace aux int
    result = reverse_inplace_aux([1, 2, 3, 4])
    assert result == 2
    assert reverse_inplace_aux([]) == 2
    tr, events = trace_reverse_inplace_aux([1, 2, 3, 4])
    assert tr == result and events
    return result


def demo_dominant_term_sum() -> int:
    m = prep_then_pair_scan_detail([1, 2, 3, 4])
    assert m["linear"] == 4
    assert m["quad"] == 16
    assert m["total"] == 4 + 16
    assert m["quad"] / m["total"] == 16 / 20

    big = prep_then_pair_scan_detail(list(range(20)))
    assert big["quad"] / big["total"] > 0.9
    assert big["total"] == 20 + 20 * 20

    # CLI surface: scalar_n closed form
    result = prep_then_pair_scan(4)
    assert result == 4 + 16
    assert prep_then_pair_scan(20) == 20 + 400
    assert prep_then_pair_scan(0) == 0
    tr, events = trace_prep_then_pair_scan(4)
    assert tr == result and events
    return result


def demo_worst_case_honesty() -> int:
    n = 10
    best = best_case_ops(n)
    worst = worst_case_ops(n)
    assert best == 1
    assert worst == n
    assert worst > best
    assert worst == n
    assert worst_case_ops(0) == 0
    assert best_case_ops(0) == 0
    result = worst_case_ops(n)
    tr, events = trace_worst_case_ops(n)
    assert tr == result and events
    return result


def demo_depth_as_space() -> int:
    vals = [3, 1, 4, 1, 5]
    t_r, d_r = recursive_sum_depth_pair(vals)
    t_i, d_i = iterative_sum(vals)
    assert t_r == t_i == 14
    assert d_r == len(vals) + 1  # root + n recursive calls to base
    assert d_i == 1
    assert d_r > d_i  # recursion pays stack space

    # CLI surface: depth only
    result = recursive_sum_depth(vals)
    assert result == len(vals) + 1
    assert recursive_sum_depth([]) == 1  # root enters base immediately
    tr, events = trace_recursive_sum_depth(vals)
    assert tr == result and events
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RM = ["note-madp-meta-resource-model"]
_META_RM_PM = [
    "note-madp-meta-resource-model",
    "note-madp-meta-process-machine",
]
_META_RM_INV = [
    "note-madp-meta-resource-model",
    "note-madp-meta-invariant-progress",
]
_META_RM_SEL = [
    "note-madp-meta-resource-model",
    "note-madp-meta-select-and-trace",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b0-count-model-comparisons",
        band="B0",
        kind="pattern",
        category_id="resource-model",
        meta_ids=list(_META_RM_PM),
        title="Count-model comparisons",
        problem=(
            "Cost unit = one comparison of array elements (or element vs key). "
            "Instrument a linear search; assert ops == f(n) on known hits/misses. "
            "Full miss ⇒ ops == n; early hit ⇒ ops == index+1. "
            "CLI primary result is the comparison count (int)."
        ),
        steps=[
            "Name unit: element compare (xs[i] == target)",
            "Write scan that increments ops on each compare",
            "Full miss ⇒ ops == n; early hit ⇒ ops == index+1",
            "Model: worst-case Θ(n) comparisons",
            "Literacy: prove you can count before you optimize",
        ],
        input_kind="array_x",
        demo=demo_count_model_comparisons,
        trace_fn=trace_linear_search_ops,
    ),
    Case(
        id="cat-madp-b0-aux-space-vs-indices",
        band="B0",
        kind="pattern",
        category_id="resource-model",
        meta_ids=list(_META_RM_INV),
        title="Aux space vs indices",
        problem=(
            "Reverse via (A) full aux copy vs (B) two indices in place. "
            "Report extra cells beyond the input list. Copy path aux = n; "
            "index path aux = 2 (lo/hi). Prefer O(1) aux when contract allows "
            "in-place. CLI primary: inplace aux count (int)."
        ),
        steps=[
            "Define aux = structures allocated that are not the input",
            "Implement copy-reverse: aux = n",
            "Implement index-reverse: aux = O(1) scalars (lo/hi = 2)",
            "Assert both correct; prefer O(1) aux when in-place allowed",
            "Space literacy: indices are state, not a second array",
        ],
        input_kind="array_only",
        demo=demo_aux_space_vs_indices,
        trace_fn=trace_reverse_inplace_aux,
    ),
    Case(
        id="cat-madp-b0-dominant-term-sum",
        band="B0",
        kind="pattern",
        category_id="resource-model",
        meta_ids=list(_META_RM),
        title="Dominant-term sum",
        problem=(
            "Run a Θ(n) prep then a Θ(n²) nested body; total ops = n + n². "
            "Show for growing n the quadratic term dominates; report model "
            "ops ≈ c·n². CLI primary: closed-form total for size n (int)."
        ),
        steps=[
            "Count linear prep separately (n touches)",
            "Count nested double loop body (n*n visits)",
            "Assert total == n + n*n exact polynomial",
            "Ratio quadratic/total → 1 as n grows",
            "Pedagogy: Θ is about the dominant term, not sum of labels",
        ],
        input_kind="scalar_n",
        demo=demo_dominant_term_sum,
        trace_fn=trace_prep_then_pair_scan,
    ),
    Case(
        id="cat-madp-b0-worst-case-honesty",
        band="B0",
        kind="pattern",
        category_id="resource-model",
        meta_ids=list(_META_RM_SEL),
        title="Worst-case honesty",
        problem=(
            "Linear search on best vs worst inputs; claim must match worst-case "
            "ops, not the lucky run. Best: target at index 0 → ops = 1. "
            "Worst: target missing → ops = n. Honest claim: Θ(n) worst-case."
        ),
        steps=[
            "Instrument comparison count",
            "Best: target at index 0 → ops = 1",
            "Worst: target missing or at end → ops = n",
            "Honest claim: Θ(n) worst-case comparisons",
            "Refuse family sold only on lucky-path timing",
        ],
        input_kind="scalar_n",
        demo=demo_worst_case_honesty,
        trace_fn=trace_worst_case_ops,
    ),
    Case(
        id="cat-madp-b0-depth-as-space",
        band="B0",
        kind="pattern",
        category_id="resource-model",
        meta_ids=list(_META_RM),
        title="Depth as space",
        problem=(
            "Recursive sum of a list; track max call depth as space model. "
            "Iterative sum uses O(1) stack; naive recursion uses Θ(n) depth. "
            "CLI primary: max recursion depth (int)."
        ),
        steps=[
            "Define space unit: max simultaneous stack frames",
            "Recurse on tail; record depth (root frame depth 1)",
            "Assert max_depth == n+1 for linear chain recursion",
            "Contrast with iterative O(1) depth",
            "Literacy: depth is space even with no explicit aux list",
        ],
        input_kind="array_only",
        demo=demo_depth_as_space,
        trace_fn=trace_recursive_sum_depth,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b0-resource-model",
    band="B0",
    category_id="resource-model",
    title="Resource model",
    case_ids=[c.id for c in CASES],
    summary=(
        "Count model, time/space honesty: instrument comparisons, aux vs indices, "
        "dominant-term sum, worst-case honesty, recursion depth as space. "
        "Pure-Python process demos only."
    ),
)
