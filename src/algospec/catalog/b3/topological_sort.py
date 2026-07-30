"""Topological sort B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/topological-sort/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Queue: list + head index only (no collections.deque).
CLI edge inputs use ``lists`` kind; n inferred from max endpoint.
Cycle → empty list (assert-friendly); unique flag as 0/1 int.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _edge_pairs(streams: list[list[int]]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for s in streams:
        if len(s) < 2:
            continue
        out.append((s[0], s[1]))
    return out


def _n_from_edges(edges: list[tuple[int, int]]) -> int:
    if not edges:
        return 0
    m = 0
    for u, v in edges:
        if u > m:
            m = u
        if v > m:
            m = v
    return m + 1


def _build_directed(
    n: int, edges: list[tuple[int, int]]
) -> tuple[list[list[int]], list[int]]:
    adj: list[list[int]] = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("vertex out of range")
        adj[u].append(v)
        indeg[v] += 1
    return adj, indeg


# ---------------------------------------------------------------------------
# Core solvers (n, edges) — demos and internal pins
# ---------------------------------------------------------------------------


def kahn_order_core(n: int, edges: list[tuple[int, int]]) -> list[int] | None:
    """Kahn topological order; None if cycle. Queue = list + head."""
    adj, indeg = _build_directed(n, edges)
    q: list[int] = []
    for u in range(n):
        if indeg[u] == 0:
            q.append(u)
    head = 0
    order: list[int] = []
    while head < len(q):
        u = q[head]
        head += 1
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if len(order) != n:
        return None
    return order


def dfs_topo_core(n: int, edges: list[tuple[int, int]]) -> list[int] | None:
    """Topo via DFS finish times (reverse postorder). None on cycle."""
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    # 0 white, 1 gray, 2 black
    color = [0] * n
    finish: list[int] = []
    cycle = [False]

    def dfs(u: int) -> None:
        if cycle[0]:
            return
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1:
                cycle[0] = True
                return
            if color[v] == 0:
                dfs(v)
                if cycle[0]:
                    return
        color[u] = 2
        finish.append(u)

    for u in range(n):
        if color[u] == 0:
            dfs(u)
            if cycle[0]:
                return None
    return finish[::-1]


def leftover_count_core(n: int, edges: list[tuple[int, int]]) -> int:
    """After Kahn, count nodes never dequeued (on cycle). 0 if DAG."""
    adj, indeg = _build_directed(n, edges)
    q: list[int] = [u for u in range(n) if indeg[u] == 0]
    head = 0
    seen = [False] * n
    while head < len(q):
        u = q[head]
        head += 1
        seen[u] = True
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    count = 0
    for u in range(n):
        if not seen[u]:
            count += 1
    return count


def kahn_trace_core(
    n: int, edges: list[tuple[int, int]]
) -> list[tuple[int, list[int]]]:
    """Run Kahn; record (emitted_node, indeg_snapshot_after) each step."""
    adj, indeg = _build_directed(n, edges)
    q = [u for u in range(n) if indeg[u] == 0]
    head = 0
    trace: list[tuple[int, list[int]]] = []
    while head < len(q):
        u = q[head]
        head += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
        trace.append((u, list(indeg)))
    return trace


def topo_unique_core(
    n: int, edges: list[tuple[int, int]]
) -> tuple[list[int] | None, bool]:
    """One Kahn order + whether the topo order is unique."""
    adj, indeg = _build_directed(n, edges)
    ready = [u for u in range(n) if indeg[u] == 0]
    order: list[int] = []
    unique = True
    while ready:
        if len(ready) > 1:
            unique = False
        pick_i = 0
        for i in range(1, len(ready)):
            if ready[i] < ready[pick_i]:
                pick_i = i
        u = ready[pick_i]
        ready[pick_i] = ready[-1]
        ready.pop()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
    if len(order) != n:
        return None, False
    return order, unique


# ---------------------------------------------------------------------------
# CLI solvers (lists streams)
# ---------------------------------------------------------------------------


def kahn_order(streams: list[list[int]]) -> list[int]:
    """Kahn order from edge streams; [] if cycle or empty graph."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return []
    order = kahn_order_core(n, edges)
    return list(order) if order is not None else []


def dfs_topo(streams: list[list[int]]) -> list[int]:
    """DFS reverse-post topo; [] if cycle or empty graph."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return []
    order = dfs_topo_core(n, edges)
    return list(order) if order is not None else []


def leftover_count(streams: list[list[int]]) -> int:
    """Count leftover nodes after Kahn (cycle residual); 0 on DAG/empty."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return 0
    return leftover_count_core(n, edges)


def kahn_trace(streams: list[list[int]]) -> list[int]:
    """Kahn edge-reduce process; return final emit order (CLI oracle)."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return []
    tr = kahn_trace_core(n, edges)
    return [u for u, _ in tr]


def topo_unique(streams: list[list[int]]) -> int:
    """1 if unique topo order, else 0 (cycle or multiple sources → 0)."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return 1  # empty order is unique
    _order, unique = topo_unique_core(n, edges)
    return 1 if unique else 0


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_kahn_order(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "order": []}, "empty"))
        return [], events
    adj, indeg = _build_directed(n, edges)
    q: list[int] = []
    for u in range(n):
        if indeg[u] == 0:
            q.append(u)
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "indeg": list(indeg), "q": list(q)},
            "seed indegree-0 sources",
        )
    )
    head = 0
    order: list[int] = []
    while head < len(q):
        u = q[head]
        head += 1
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "emit_node",
                    "u": u,
                    "indeg": list(indeg),
                    "order": list(order),
                    "q_tail": list(q[head:]),
                },
                "dequeue + edge-reduce",
            )
        )
    if len(order) != n:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "emit", "order": [], "partial": list(order)},
                "cycle → []",
            )
        )
        return [], events
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "order": list(order)}, "DAG order"))
    return order, events


def trace_dfs_topo(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "order": []}, "empty"))
        return [], events
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    color = [0] * n
    finish: list[int] = []
    cycle = [False]

    def dfs(u: int) -> None:
        nonlocal step
        if cycle[0]:
            return
        color[u] = 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "gray", "u": u, "color": list(color)},
                "enter gray",
            )
        )
        for v in adj[u]:
            if color[v] == 1:
                cycle[0] = True
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"phase": "back_edge", "u": u, "v": v},
                        "gray neighbor → cycle",
                    )
                )
                return
            if color[v] == 0:
                dfs(v)
                if cycle[0]:
                    return
        color[u] = 2
        finish.append(u)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "finish", "u": u, "finish": list(finish)},
                "black + postorder",
            )
        )

    events.append(TraceEvent(step, {"phase": "state", "n": n}, "DFS topo init"))
    for u in range(n):
        if color[u] == 0:
            dfs(u)
            if cycle[0]:
                step += 1
                events.append(
                    TraceEvent(step, {"phase": "emit", "order": []}, "cycle → []")
                )
                return [], events
    order = finish[::-1]
    step += 1
    events.append(
        TraceEvent(step, {"phase": "emit", "order": list(order)}, "reverse postorder")
    )
    return order, events


def trace_leftover_count(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "leftovers": 0}, "empty"))
        return 0, events
    adj, indeg = _build_directed(n, edges)
    q = [u for u in range(n) if indeg[u] == 0]
    head = 0
    seen = [False] * n
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "indeg": list(indeg), "q": list(q)},
            "Kahn for leftovers",
        )
    )
    while head < len(q):
        u = q[head]
        head += 1
        seen[u] = True
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "progress", "u": u, "seen": list(seen), "indeg": list(indeg)},
                "emit source",
            )
        )
    leftovers = [u for u in range(n) if not seen[u]]
    count = len(leftovers)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "leftovers": leftovers, "count": count},
            "leftover count",
        )
    )
    return count, events


def trace_kahn_trace(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "order": []}, "empty"))
        return [], events
    adj, indeg = _build_directed(n, edges)
    q = [u for u in range(n) if indeg[u] == 0]
    head = 0
    order: list[int] = []
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "indeg": list(indeg), "q": list(q)},
            "init edge-reduce",
        )
    )
    while head < len(q):
        u = q[head]
        head += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
        order.append(u)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "reduce",
                    "u": u,
                    "indeg": list(indeg),
                    "order": list(order),
                },
                "edge-reduce neighbors",
            )
        )
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "order": list(order)}, "final order"))
    return order, events


def trace_topo_unique(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "unique": 1}, "empty unique"))
        return 1, events
    adj, indeg = _build_directed(n, edges)
    ready = [u for u in range(n) if indeg[u] == 0]
    order: list[int] = []
    unique = True
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "ready": list(ready), "indeg": list(indeg)},
            "seed ready",
        )
    )
    while ready:
        if len(ready) > 1:
            unique = False
        pick_i = 0
        for i in range(1, len(ready)):
            if ready[i] < ready[pick_i]:
                pick_i = i
        u = ready[pick_i]
        ready[pick_i] = ready[-1]
        ready.pop()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "pick",
                    "u": u,
                    "ready": list(ready),
                    "unique_so_far": unique,
                    "order": list(order),
                },
                "pick min ready",
            )
        )
    if len(order) != n:
        step += 1
        events.append(
            TraceEvent(step, {"phase": "emit", "unique": 0}, "cycle → not unique")
        )
        return 0, events
    flag = 1 if unique else 0
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "unique": flag, "order": list(order)},
            "unique flag",
        )
    )
    return flag, events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_kahn_order() -> list[int]:
    result = kahn_order([[0, 1], [1, 2]])
    assert result == [0, 1, 2]
    assert kahn_order_core(2, [(0, 1)]) == [0, 1]
    assert kahn_order_core(2, [(0, 1), (1, 0)]) is None
    assert kahn_order([[0, 1], [1, 0]]) == []
    assert kahn_order_core(1, []) == [0]
    assert kahn_order_core(3, []) == [0, 1, 2]
    return result


def demo_dfs_topo() -> list[int]:
    result = dfs_topo([[0, 1], [1, 2]])
    assert result == [0, 1, 2]
    assert dfs_topo_core(2, [(0, 1), (1, 0)]) is None
    assert dfs_topo([[0, 1], [1, 0]]) == []
    got = dfs_topo_core(3, [(0, 2), (1, 2)])
    assert got in ([0, 1, 2], [1, 0, 2])

    def valid_topo(n: int, edges: list[tuple[int, int]], order: list[int] | None) -> bool:
        if order is None:
            return False
        pos = [0] * n
        for i, u in enumerate(order):
            pos[u] = i
        return all(pos[u] < pos[v] for u, v in edges)

    edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
    assert valid_topo(4, edges, dfs_topo_core(4, edges))
    assert dfs_topo_core(0, []) == []
    return result


def demo_leftover_count() -> int:
    result = leftover_count([[0, 1], [1, 2], [2, 0]])
    assert result == 3
    assert leftover_count_core(3, [(0, 1)]) == 0
    # node 2 free; 0↔1 cycle
    assert leftover_count_core(3, [(0, 1), (1, 0)]) == 2
    assert leftover_count([[0, 1], [1, 0]]) == 2
    assert leftover_count_core(0, []) == 0
    assert leftover_count([]) == 0
    return result


def demo_kahn_trace() -> list[int]:
    # 0→1→2, also 0→2 — CLI returns final order
    result = kahn_trace([[0, 1], [1, 2], [0, 2]])
    assert result == [0, 1, 2]
    tr = kahn_trace_core(3, [(0, 1), (1, 2), (0, 2)])
    assert tr[0][0] == 0
    assert tr[0][1] == [0, 0, 1]
    assert tr[1][0] == 1
    assert tr[1][1] == [0, 0, 0]
    assert tr[2][0] == 2
    tr2 = kahn_trace_core(2, [(0, 1), (0, 1)])
    assert tr2[0][1] == [0, 0]
    assert kahn_trace_core(1, []) == [(0, [0])]
    return result


def demo_topo_unique() -> int:
    result = topo_unique([[0, 1], [1, 2]])
    assert result == 1
    assert topo_unique([[0, 2], [1, 2]]) == 0  # two sources
    o, u = topo_unique_core(3, [(0, 2), (1, 2)])
    assert o in ([0, 1, 2], [1, 0, 2]) and u is False
    assert topo_unique_core(2, [(0, 1), (1, 0)]) == (None, False)
    assert topo_unique([[0, 1], [1, 0]]) == 0
    assert topo_unique_core(1, []) == ([0], True)
    assert topo_unique_core(3, [(0, 1), (1, 2)]) == ([0, 1, 2], True)
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_REC = ["note-madp-meta-recursive-combinatorics"]
_META_REC_ADT = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-adt-structure",
]
_META_REC_PROC = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-kahn-indegree-zero-queue",
        band="B3",
        kind="pattern",
        category_id="topological-sort",
        meta_ids=list(_META_REC_ADT),
        title="Kahn indegree zero queue",
        problem=(
            "Kahn: indegrees, FIFO of indegree-0 via list+head, emit while "
            "reducing neighbors. Cycle → empty list (assert-friendly)."
        ),
        steps=[
            "Build directed adj + indeg from edge streams",
            "q = sources with indeg 0; head=0",
            "While head < len(q): dequeue u, append order",
            "For v in adj[u]: indeg[v]-=1; if 0 enqueue",
            "len(order)<n → []; else emit order",
        ],
        input_kind="lists",
        demo=demo_kahn_order,
        trace_fn=trace_kahn_order,
    ),
    Case(
        id="cat-madp-b3-dfs-finish-time-reverse-post",
        band="B3",
        kind="pattern",
        category_id="topological-sort",
        meta_ids=list(_META_REC_PROC),
        title="DFS finish time reverse post",
        problem=(
            "DFS records nodes at finish time; reverse postorder is topo on a "
            "DAG. Gray back-edge → cycle → empty list."
        ),
        steps=[
            "color white/gray/black (0/1/2)",
            "dfs(u): gray; neighbors: white→dfs; gray→cycle",
            "black; append u to finish",
            "reverse finish → order",
            "cycle → []",
        ],
        input_kind="lists",
        demo=demo_dfs_topo,
        trace_fn=trace_dfs_topo,
    ),
    Case(
        id="cat-madp-b3-cycle-detect-leftover-nodes",
        band="B3",
        kind="pattern",
        category_id="topological-sort",
        meta_ids=list(_META_REC),
        title="Cycle detect leftover nodes",
        problem=(
            "After Kahn drains the queue, leftover nodes (never dequeued) prove "
            "a cycle. Emit leftover count (int)."
        ),
        steps=[
            "Run Kahn list+head",
            "Mark dequeued nodes seen",
            "leftovers = nodes never seen",
            "leftovers non-empty ⇔ cycle",
            "Emit count",
        ],
        input_kind="lists",
        demo=demo_leftover_count,
        trace_fn=trace_leftover_count,
    ),
    Case(
        id="cat-madp-b3-edge-reduce-neighbor-indeg",
        band="B3",
        kind="pattern",
        category_id="topological-sort",
        meta_ids=list(_META_REC_ADT),
        title="Edge reduce neighbor indeg",
        problem=(
            "Only indegree mutation during Kahn is for each out-neighbor v of u: "
            "indeg[v] -= 1. CLI emits final order; demo pins indeg snapshots."
        ),
        steps=[
            "Build directed adj; indeg[v] = #edges →v",
            "On emit u: for v in adj[u]: indeg[v]-=1",
            "When hits 0: enqueue v",
            "Trace indeg after each reduce (demo)",
            "Emit final order list",
        ],
        input_kind="lists",
        demo=demo_kahn_trace,
        trace_fn=trace_kahn_trace,
    ),
    Case(
        id="cat-madp-b3-unique-vs-any-valid-order",
        band="B3",
        kind="pattern",
        category_id="topological-sort",
        meta_ids=list(_META_REC),
        title="Unique vs any valid order",
        problem=(
            "DAG has unique topo iff every Kahn step has exactly one ready "
            "source. Emit 1 if unique else 0."
        ),
        steps=[
            "Kahn with ready multiset; pick min index",
            "If ever |ready|>1 before pick: unique=False",
            "Still emit one order (deterministic)",
            "Cycle → unique 0",
            "Emit 1 or 0",
        ],
        input_kind="lists",
        demo=demo_topo_unique,
        trace_fn=trace_topo_unique,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-topological-sort",
    band="B3",
    category_id="topological-sort",
    title="Topological sort",
    case_ids=[c.id for c in CASES],
    summary=(
        "DAG order: Kahn list+head, DFS reverse-post, leftover cycle count, "
        "edge-reduce indeg, unique-vs-any flag."
    ),
)
