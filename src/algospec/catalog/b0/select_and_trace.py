"""Select & trace B0: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b0/select-and-trace/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from typing import Callable

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (maps-first routing + hand-trace process)
# ---------------------------------------------------------------------------

# cue → preferred family token (B0 process map; not B2 bodies)
CUE_FAMILY: dict[str, str] = {
    "sorted_array": "binary-search",
    "contiguous_subarray": "sliding-window",
    "two_ends": "two-pointers",
    "parent_child_edges": "tree-dfs",
    "adjacency": "graph-search",
    "need_order_stats": "heap-select",
    "empty_domain_possible": "contract-guard",
}


def route_families(cues: list[str]) -> list[str]:
    """Map structure cues to unique family tokens (stable order of first hit)."""
    seen: set[str] = set()
    out: list[str] = []
    for c in cues:
        if c not in CUE_FAMILY:
            continue
        fam = CUE_FAMILY[c]
        if fam not in seen:
            seen.add(fam)
            out.append(fam)
    return out


Handler2 = Callable[[int, int], int]
Handler1 = Callable[[int], int]


def make_op_table() -> dict[str, Handler2]:
    """Maps-first: cases as data (binary ops)."""
    return {
        "add": lambda x, y: x + y,
        "sub": lambda x, y: x - y,
        "mul": lambda x, y: x * y,
        "max": lambda x, y: x if x >= y else y,
    }


def apply_op(table: dict[str, Handler2], op: str, a: int, b: int) -> int:
    """Dispatch by map; unknown key is explicit failure."""
    if op not in table:
        raise KeyError(f"unknown op: {op}")
    return table[op](a, b)


def apply_ops(steps: list[tuple[str, int, int]]) -> list[int]:
    """Apply independent (op, a, b) steps via case dictionary."""
    table = make_op_table()
    out: list[int] = []
    for op, a, b in steps:
        out.append(apply_op(table, op, a, b))
    return out


# Fixed op cycle for CLI array_only: consecutive (a, b) pairs → results.
_OP_CYCLE: tuple[str, ...] = ("add", "mul", "max")


def apply_ops_values(values: list[int]) -> list[int]:
    """CLI array_only primary: even-length flat pairs with fixed op cycle.

    ``[2, 3, 4, 5, 9, 1]`` under add/mul/max → ``[5, 20, 9]`` (KB demo).
    """
    if len(values) % 2 != 0:
        raise ValueError("values length must be even (a,b pairs)")
    table = make_op_table()
    out: list[int] = []
    for i in range(0, len(values), 2):
        op = _OP_CYCLE[(i // 2) % len(_OP_CYCLE)]
        out.append(apply_op(table, op, values[i], values[i + 1]))
    return out


def running_max_trace(a: list[int]) -> tuple[int | None, list[dict]]:
    """Return (final_best, step_rows). Each row: i, value, best, note."""
    if not a:
        return None, []
    rows: list[dict] = []
    best = a[0]
    rows.append({"i": 0, "value": a[0], "best": best, "note": "seed"})
    for i in range(1, len(a)):
        note = "hold"
        if a[i] > best:
            best = a[i]
            note = "raise"
        rows.append({"i": i, "value": a[i], "best": best, "note": note})
    assert len(rows) == len(a)
    return best, rows


def running_max(a: list[int]) -> int | None:
    """CLI array_only primary: final best of a running-max scan (or None if empty)."""
    best, _ = running_max_trace(a)
    return best


def is_nondecreasing(xs: list[int]) -> tuple[bool, int | None]:
    """Return (ok, first_violation_index or None). Compares adjacent pairs."""
    for i in range(1, len(xs)):
        if xs[i] < xs[i - 1]:
            return False, i
    return True, None


def select_search_family(xs: list[int]) -> str:
    """Route: sorted → binary-search family token; else linear-scan."""
    ok, viol = is_nondecreasing(xs)
    if not ok:
        assert viol is not None
        return "linear-scan"
    return "binary-search"


def stage_enumerate() -> list[str]:
    """Stage 1: name the cases."""
    return ["double", "negate", "abs"]


def stage_bind(keys: list[str]) -> dict[str, Handler1]:
    """Stage 2: bind each key to a pure handler."""
    base: dict[str, Handler1] = {
        "double": lambda x: x * 2,
        "negate": lambda x: -x,
        "abs": lambda x: x if x >= 0 else -x,
    }
    table: dict[str, Handler1] = {}
    for k in keys:
        if k not in base:
            raise KeyError(f"no handler for {k}")
        table[k] = base[k]
    return table


def stage_dispatch(table: dict[str, Handler1], key: str, x: int) -> int:
    """Stage 3: lookup dispatch."""
    if key not in table:
        raise KeyError(f"unknown: {key}")
    return table[key](x)


def stage_grow(table: dict[str, Handler1], key: str, fn: Handler1) -> None:
    """Stage 4: extend map in place; call site unchanged."""
    table[key] = fn


def stage_double(n: int) -> int:
    """CLI scalar_n primary: enumerate → bind → dispatch \"double\" on n."""
    keys = stage_enumerate()
    table = stage_bind(keys)
    return stage_dispatch(table, "double", n)


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers on same inputs)
# ---------------------------------------------------------------------------


def trace_route_families(cues: list[str]) -> tuple[list[str], list[TraceEvent]]:
    """Step through cue → family map; emit one event per cue."""
    events: list[TraceEvent] = []
    seen: set[str] = set()
    out: list[str] = []
    step = 0
    events.append(
        TraceEvent(step, {"cue": None, "fam": None, "out": list(out)}, "init")
    )
    for c in cues:
        if c not in CUE_FAMILY:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"cue": c, "fam": None, "out": list(out)},
                    "unknown cue → skip",
                )
            )
            continue
        fam = CUE_FAMILY[c]
        if fam not in seen:
            seen.add(fam)
            out.append(fam)
            note = f"add {fam}"
        else:
            note = f"dup {fam}"
        step += 1
        events.append(
            TraceEvent(step, {"cue": c, "fam": fam, "out": list(out)}, note)
        )
    return out, events


def trace_apply_ops_values(values: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through fixed-cycle pair dispatch."""
    events: list[TraceEvent] = []
    if len(values) % 2 != 0:
        raise ValueError("values length must be even (a,b pairs)")
    table = make_op_table()
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "op": None, "a": None, "b": None, "out": list(out)},
            "init",
        )
    )
    for i in range(0, len(values), 2):
        op = _OP_CYCLE[(i // 2) % len(_OP_CYCLE)]
        a, b = values[i], values[i + 1]
        r = apply_op(table, op, a, b)
        out.append(r)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i // 2, "op": op, "a": a, "b": b, "out": list(out)},
                f"{op}({a},{b}) → {r}",
            )
        )
    return out, events


def trace_running_max(a: list[int]) -> tuple[int | None, list[TraceEvent]]:
    """Step through running-max scan; result is final best."""
    best, rows = running_max_trace(a)
    events: list[TraceEvent] = []
    if not rows:
        events.append(
            TraceEvent(0, {"i": None, "value": None, "best": None}, "empty → None")
        )
        return None, events
    for row in rows:
        events.append(
            TraceEvent(
                row["i"],
                {"i": row["i"], "value": row["value"], "best": row["best"]},
                row["note"],
            )
        )
    return best, events


def trace_select_search_family(xs: list[int]) -> tuple[str, list[TraceEvent]]:
    """Step through nondecreasing check then family emit."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "prev": None, "cur": None, "family": None},
            "init",
        )
    )
    for i in range(1, len(xs)):
        prev, cur = xs[i - 1], xs[i]
        if cur < prev:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "prev": prev,
                        "cur": cur,
                        "family": "linear-scan",
                    },
                    f"violation at {i} → linear-scan",
                )
            )
            return "linear-scan", events
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "prev": prev, "cur": cur, "family": None},
                "ok",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": None, "prev": None, "cur": None, "family": "binary-search"},
            "sorted → binary-search",
        )
    )
    return "binary-search", events


def trace_stage_double(n: int) -> tuple[int, list[TraceEvent]]:
    """Step through enumerate → bind → dispatch double on n."""
    events: list[TraceEvent] = []
    step = 0
    keys = stage_enumerate()
    events.append(
        TraceEvent(step, {"stage": "enumerate", "keys": list(keys), "n": n}, "stage 1")
    )
    table = stage_bind(keys)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"stage": "bind", "keys": list(table.keys()), "n": n},
            "stage 2",
        )
    )
    result = stage_dispatch(table, "double", n)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"stage": "dispatch", "key": "double", "n": n, "result": result},
            f"double({n}) → {result}",
        )
    )
    return result, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_route_families() -> list[str]:
    result = route_families(["sorted_array", "need_order_stats"])
    assert result == ["binary-search", "heap-select"]
    assert route_families(["contiguous_subarray"]) == ["sliding-window"]
    assert route_families(["unknown_cue"]) == []
    assert route_families(["empty_domain_possible", "sorted_array"]) == [
        "contract-guard",
        "binary-search",
    ]
    return result


def demo_apply_ops() -> list[int]:
    result = apply_ops([("add", 2, 3), ("mul", 4, 5), ("max", 9, 1)])
    assert result == [5, 20, 9]
    assert apply_ops_values([2, 3, 4, 5, 9, 1]) == [5, 20, 9]
    try:
        apply_op(make_op_table(), "div", 1, 2)
        assert False, "expected KeyError"
    except KeyError:
        pass
    return result


def demo_running_max() -> int:
    best, rows = running_max_trace([2, 5, 1, 8, 4])
    assert best == 8
    assert rows[0] == {"i": 0, "value": 2, "best": 2, "note": "seed"}
    assert rows[1]["note"] == "raise" and rows[1]["best"] == 5
    assert rows[2]["note"] == "hold" and rows[2]["best"] == 5
    assert rows[3]["best"] == 8
    best2, rows2 = running_max_trace([])
    assert best2 is None and rows2 == []
    assert running_max([2, 5, 1, 8, 4]) == 8
    return best  # type: ignore[return-value]


def demo_select_search_family() -> str:
    result = select_search_family([1, 2, 2, 5])
    assert result == "binary-search"
    assert select_search_family([1, 3, 2]) == "linear-scan"
    assert select_search_family([]) == "binary-search"
    ok, v = is_nondecreasing([1, 3, 2, 4])
    assert ok is False and v == 2
    return result


def demo_stage_double() -> int:
    keys = stage_enumerate()
    table = stage_bind(keys)
    assert stage_dispatch(table, "double", 4) == 8
    assert stage_dispatch(table, "negate", 4) == -4
    assert stage_dispatch(table, "abs", -3) == 3
    stage_grow(table, "square", lambda x: x * x)
    assert stage_dispatch(table, "square", 5) == 25
    assert set(table) >= set(keys) | {"square"}
    result = stage_double(4)
    assert result == 8
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_ST = [
    "note-madp-meta-select-and-trace",
]
_META_ST_PC = [
    "note-madp-meta-select-and-trace",
    "note-madp-meta-problem-contract",
]
_META_ST_PM = [
    "note-madp-meta-select-and-trace",
    "note-madp-meta-process-machine",
]
_META_ST_RM = [
    "note-madp-meta-select-and-trace",
    "note-madp-meta-resource-model",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b0-structure-to-family-route",
        band="B0",
        kind="pattern",
        category_id="select-and-trace",
        meta_ids=list(_META_ST_PC),
        title="Structure-to-family route",
        problem=(
            "From a problem structure card (cues), route to family tokens via a "
            "table. Multi-cue collects unique families in first-cue order; "
            "unknown cues are skipped."
        ),
        steps=[
            "List structural cues as keys",
            "Map each known cue → family token via CUE_FAMILY",
            "Collect unique families in first-hit order",
            "Refuse empty/unknown-only cue sets (empty list)",
            "Route before design",
        ],
        input_kind="string_list",
        demo=demo_route_families,
        trace_fn=trace_route_families,
    ),
    Case(
        id="cat-madp-b0-case-dictionary-dispatch",
        band="B0",
        kind="pattern",
        category_id="select-and-trace",
        meta_ids=list(_META_ST),
        title="Case dictionary dispatch",
        problem=(
            "Build case → handler dict first; dispatch by lookup; extend by "
            "entry, not branch. CLI: flat [a,b,...] pairs under fixed op cycle "
            "add/mul/max."
        ),
        steps=[
            "Enumerate case keys (stable tokens)",
            "Bind each key to a small pure handler",
            "Dispatch with dict + explicit unknown path",
            "Grow the map; leave call site alone",
            "CLI pairs: apply_ops_values under op cycle",
        ],
        input_kind="array_only",
        demo=demo_apply_ops,
        trace_fn=trace_apply_ops_values,
    ),
    Case(
        id="cat-madp-b0-hand-trace-step-table",
        band="B0",
        kind="pattern",
        category_id="select-and-trace",
        meta_ids=list(_META_ST_PM),
        title="Hand-trace step table",
        problem=(
            "Produce a step table (rows = iterations) for a running-max scan: "
            "columns i, value, best, note. Primary result is final best int."
        ),
        steps=[
            "Fix columns before coding the loop",
            "Seed row for i=0",
            "Each iteration appends one row; state matches code",
            "Assert final best and row count",
            "Empty input → best None, empty rows",
        ],
        input_kind="array_only",
        demo=demo_running_max,
        trace_fn=trace_running_max,
    ),
    Case(
        id="cat-madp-b0-wrong-family-detect",
        band="B0",
        kind="pattern",
        category_id="select-and-trace",
        meta_ids=list(_META_ST_RM),
        title="Wrong-family detect",
        problem=(
            "Given input, detect whether sorted precondition holds for "
            "binary-search family; else fall back to linear-scan. "
            "First adjacent violation is the counterexample index."
        ),
        steps=[
            "State family precondition (nondecreasing)",
            "Scan for violation; first violation index is counterexample",
            "If violated → linear-scan; else binary-search",
            "Empty is vacuously sorted → binary-search",
            "Pay Θ(n) check rather than lie about log n",
        ],
        input_kind="array_only",
        demo=demo_select_search_family,
        trace_fn=trace_select_search_family,
    ),
    Case(
        id="cat-madp-b0-maps-first-four-stage",
        band="B0",
        kind="pattern",
        category_id="select-and-trace",
        meta_ids=list(_META_ST_PC),
        title="Maps-first four-stage",
        problem=(
            "Four stages as named process: enumerate → bind → dispatch → grow. "
            "Primary CLI solver: stage_double(n) via dispatch of \"double\"."
        ),
        steps=[
            "Enumerate case tokens (list)",
            "Bind tokens to handlers (dict)",
            "Dispatch one request (double on n)",
            "Grow: add token+handler; old dispatch still works",
            "Handlers return int; keys are stable",
        ],
        input_kind="scalar_n",
        demo=demo_stage_double,
        trace_fn=trace_stage_double,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b0-select-and-trace",
    band="B0",
    category_id="select-and-trace",
    title="Select & trace",
    case_ids=[c.id for c in CASES],
    summary=(
        "Maps-first routing + hand-trace: structure→family, case dictionary, "
        "running-max step table, wrong-family detect, four-stage map process. "
        "Pure-Python process demos only."
    ),
)
