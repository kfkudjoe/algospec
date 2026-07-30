"""Graph DFS/BFS B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/graph-dfs-bfs/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Queue: list + head index only (no collections.deque).
CLI edge inputs use ``lists`` kind; start pinned to 0 where applicable.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _edge_pairs(streams: list[list[int]]) -> list[tuple[int, int]]:
    """Normalize lists input to (u, v) pairs; each stream is one edge."""
    out: list[tuple[int, int]] = []
    for s in streams:
        if len(s) < 2:
            continue
        out.append((s[0], s[1]))
    return out


def _n_from_edges(edges: list[tuple[int, int]]) -> int:
    """Dense universe 0..max inclusive; empty → 0."""
    if not edges:
        return 0
    m = 0
    for u, v in edges:
        if u > m:
            m = u
        if v > m:
            m = v
    return m + 1


def build_adj(
    n: int, edges: list[tuple[int, int]], *, directed: bool
) -> list[list[int]]:
    """Build adj lists; undirected dual-writes both ends."""
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("vertex out of range")
        adj[u].append(v)
        if not directed and u != v:
            adj[v].append(u)
        elif not directed and u == v:
            pass  # self-loop already written once
    return adj


def _undirected_adj_from_streams(streams: list[list[int]]) -> list[list[int]]:
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return []
    return build_adj(n, edges, directed=False)


# ---------------------------------------------------------------------------
# Pure-Python solvers (CLI input_kind signatures)
# ---------------------------------------------------------------------------


def dfs_order(streams: list[list[int]]) -> list[int]:
    """DFS preorder from start=0; mark visited on enter.

    Pre:  undirected edge streams [[u,v], ...]; verts 0..max.
    Post: visit order from 0; each reachable node once.
    """
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    if n == 0:
        return []
    visited = [False] * n
    out: list[int] = []

    def walk(u: int) -> None:
        visited[u] = True
        out.append(u)
        for v in adj[u]:
            if not visited[v]:
                walk(v)

    walk(0)
    return out


def bfs_dist(streams: list[list[int]]) -> list[int]:
    """Unweighted shortest-path distances from 0; -1 if unreachable.

    Queue: list + head only (no deque).
    """
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    if n == 0:
        return []
    dist = [-1] * n
    q = [0]
    head = 0
    dist[0] = 0
    while head < len(q):
        u = q[head]
        head += 1
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def components(streams: list[list[int]]) -> list[list[int]]:
    """Undirected connected components via DFS restart scan.

    Post: list of components; each component sorted for stable asserts.
    """
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    visited = [False] * n
    comps: list[list[int]] = []

    def walk(u: int, bucket: list[int]) -> None:
        visited[u] = True
        bucket.append(u)
        for v in adj[u]:
            if not visited[v]:
                walk(v, bucket)

    for u in range(n):
        if not visited[u]:
            bucket: list[int] = []
            walk(u, bucket)
            # hand-rolled selection sort for stable order (no sorted() ban, but pure)
            i = 0
            while i < len(bucket):
                j = i + 1
                while j < len(bucket):
                    if bucket[j] < bucket[i]:
                        bucket[i], bucket[j] = bucket[j], bucket[i]
                    j += 1
                i += 1
            comps.append(bucket)
    return comps


def undirected_reachable_flags(streams: list[list[int]]) -> list[bool]:
    """Reachability flags from 0 on undirected dual-write build.

    Pin: undirected from 0 reaches along both directions; directed would not.
    """
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    if n == 0:
        return []
    seen = [False] * n
    stack = [0]
    seen[0] = True
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    return seen


def path_exists(streams: list[list[int]]) -> bool:
    """True iff last vertex (n-1) is reachable from 0. Early exit on hit.

    Empty edge set / empty graph → False (no vertices to reach).
    Single-vertex graphs are not expressible via empty edges alone; n>=2 when
    any edge exists. Path 0→0 when n==1 is handled if streams encode isolate
    via a self-loop or caller uses adj core — CLI uses 0→n-1.
    """
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    if n == 0:
        return False
    src, dst = 0, n - 1
    if src == dst:
        return True
    seen = [False] * n
    q = [src]
    head = 0
    seen[src] = True
    while head < len(q):
        u = q[head]
        head += 1
        for v in adj[u]:
            if v == dst:
                return True
            if not seen[v]:
                seen[v] = True
                q.append(v)
    return False


# Core adj APIs (for demos / internal pins; not CLI-wired)
def dfs_order_adj(adj: list[list[int]], start: int) -> list[int]:
    n = len(adj)
    visited = [False] * n
    out: list[int] = []

    def walk(u: int) -> None:
        visited[u] = True
        out.append(u)
        for v in adj[u]:
            if not visited[v]:
                walk(v)

    if 0 <= start < n:
        walk(start)
    return out


def bfs_dist_adj(adj: list[list[int]], start: int) -> list[int]:
    n = len(adj)
    dist = [-1] * n
    if not (0 <= start < n):
        return dist
    q = [start]
    head = 0
    dist[start] = 0
    while head < len(q):
        u = q[head]
        head += 1
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def path_exists_adj(adj: list[list[int]], src: int, dst: int) -> bool:
    n = len(adj)
    if not (0 <= src < n and 0 <= dst < n):
        return False
    if src == dst:
        return True
    seen = [False] * n
    q = [src]
    head = 0
    seen[src] = True
    while head < len(q):
        u = q[head]
        head += 1
        for v in adj[u]:
            if v == dst:
                return True
            if not seen[v]:
                seen[v] = True
                q.append(v)
    return False


def reachable_adj(adj: list[list[int]], start: int) -> list[bool]:
    n = len(adj)
    seen = [False] * n
    if not (0 <= start < n):
        return seen
    stack = [start]
    seen[start] = True
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    return seen


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_dfs_order(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "order": []}, "empty"))
        return [], events
    visited = [False] * n
    out: list[int] = []

    def walk(u: int) -> None:
        nonlocal step
        visited[u] = True
        out.append(u)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "enter", "u": u, "order": list(out), "visited": list(visited)},
                "mark on enter",
            )
        )
        for v in adj[u]:
            if not visited[v]:
                walk(v)

    events.append(
        TraceEvent(step, {"phase": "state", "n": n, "start": 0}, "init undirected adj")
    )
    walk(0)
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "order": list(out)}, "emit dfs order"))
    return out, events


def trace_bfs_dist(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "dist": []}, "empty"))
        return [], events
    dist = [-1] * n
    q = [0]
    head = 0
    dist[0] = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "start": 0, "dist": list(dist), "q": list(q), "head": head},
            "seed start dist=0",
        )
    )
    while head < len(q):
        u = q[head]
        head += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "dequeue", "u": u, "dist_u": dist[u], "head": head},
                "dequeue",
            )
        )
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "phase": "discover",
                            "v": v,
                            "dist_v": dist[v],
                            "q": list(q),
                        },
                        "first touch = min layer",
                    )
                )
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "dist": list(dist)}, "emit dist"))
    return dist, events


def trace_components(
    streams: list[list[int]],
) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    step = 0
    visited = [False] * n
    comps: list[list[int]] = []

    def walk(u: int, bucket: list[int]) -> None:
        nonlocal step
        visited[u] = True
        bucket.append(u)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "visit", "u": u, "bucket": list(bucket)},
                "grow component",
            )
        )
        for v in adj[u]:
            if not visited[v]:
                walk(v, bucket)

    events.append(TraceEvent(step, {"phase": "state", "n": n}, "restart scan init"))
    for u in range(n):
        if not visited[u]:
            step += 1
            events.append(
                TraceEvent(step, {"phase": "seed", "u": u}, "new component seed")
            )
            bucket: list[int] = []
            walk(u, bucket)
            i = 0
            while i < len(bucket):
                j = i + 1
                while j < len(bucket):
                    if bucket[j] < bucket[i]:
                        bucket[i], bucket[j] = bucket[j], bucket[i]
                    j += 1
                i += 1
            comps.append(bucket)
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "component", "comp": list(bucket), "comps": [list(c) for c in comps]},
                    "close component (sorted)",
                )
            )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "comps": [list(c) for c in comps]},
            "emit components",
        )
    )
    return comps, events


def trace_undirected_reachable_flags(
    streams: list[list[int]],
) -> tuple[list[bool], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "flags": []}, "empty"))
        return [], events
    und = build_adj(n, edges, directed=False)
    dire = build_adj(n, edges, directed=True)
    events.append(
        TraceEvent(
            step,
            {
                "phase": "state",
                "n": n,
                "und": [list(r) for r in und],
                "dire": [list(r) for r in dire],
            },
            "build undirected + directed",
        )
    )
    seen = [False] * n
    stack = [0]
    seen[0] = True
    while stack:
        u = stack.pop()
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "walk", "u": u, "seen": list(seen), "mode": "undirected"},
                "undirected expand",
            )
        )
        for v in und[u]:
            if not seen[v]:
                seen[v] = True
                stack.append(v)
    step += 1
    events.append(
        TraceEvent(step, {"phase": "emit", "flags": list(seen)}, "emit undirected flags")
    )
    return seen, events


def trace_path_exists(
    streams: list[list[int]],
) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    adj = _undirected_adj_from_streams(streams)
    n = len(adj)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "exists": False}, "empty → False"))
        return False, events
    src, dst = 0, n - 1
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "src": src, "dst": dst, "n": n},
            "path search 0→n-1",
        )
    )
    if src == dst:
        step += 1
        events.append(TraceEvent(step, {"phase": "emit", "exists": True}, "src==dst"))
        return True, events
    seen = [False] * n
    q = [src]
    head = 0
    seen[src] = True
    while head < len(q):
        u = q[head]
        head += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "dequeue", "u": u, "q": list(q[head:]), "seen": list(seen)},
                "expand",
            )
        )
        for v in adj[u]:
            if v == dst:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"phase": "emit", "exists": True, "hit": v},
                        "early exit on dst",
                    )
                )
                return True, events
            if not seen[v]:
                seen[v] = True
                q.append(v)
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "exists": False}, "exhaust → False"))
    return False, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_dfs_order() -> list[int]:
    # undirected square 0-1-2-3-0: streams edges
    result = dfs_order([[0, 1], [1, 2], [2, 3], [3, 0]])
    assert result == [0, 1, 2, 3]
    # adj pin from KB
    adj = [[1, 3], [0, 2], [1, 3], [0, 2]]
    assert dfs_order_adj(adj, 0) == [0, 1, 2, 3]
    assert dfs_order_adj([[]], 0) == [0]
    assert dfs_order_adj([[1], [0]], 1) == [1, 0]
    assert dfs_order([[0, 1]]) == [0, 1]
    return result


def demo_bfs_dist() -> list[int]:
    # path 0-1-2-3
    result = bfs_dist([[0, 1], [1, 2], [2, 3]])
    assert result == [0, 1, 2, 3]
    adj = [[1], [0, 2], [1, 3], [2]]
    assert bfs_dist_adj(adj, 0) == [0, 1, 2, 3]
    assert bfs_dist_adj(adj, 3) == [3, 2, 1, 0]
    # disconnected
    adj2 = [[1], [0], [3], [2]]
    assert bfs_dist_adj(adj2, 0) == [0, 1, -1, -1]
    assert bfs_dist_adj([[]], 0) == [0]
    assert bfs_dist([[0, 1], [2, 3]]) == [0, 1, -1, -1]
    return result


def demo_components() -> list[list[int]]:
    result = components([[0, 1], [2, 3]])
    assert result == [[0, 1], [2, 3]]
    # with isolate: need vertex 4 present — edge streams max=3 only has 0..3
    # pin via adj API
    adj = [[1], [0], [3], [2], []]
    n = len(adj)
    visited = [False] * n
    comps: list[list[int]] = []

    def walk(u: int, bucket: list[int]) -> None:
        visited[u] = True
        bucket.append(u)
        for v in adj[u]:
            if not visited[v]:
                walk(v, bucket)

    for u in range(n):
        if not visited[u]:
            bucket: list[int] = []
            walk(u, bucket)
            bucket.sort()
            comps.append(bucket)
    assert comps == [[0, 1], [2, 3], [4]]
    assert components([[0, 1], [1, 2], [0, 2]]) == [[0, 1, 2]]
    assert components([]) == []
    return result


def demo_undirected_reachable_flags() -> list[bool]:
    # edges 0→1→2 as undirected: all reachable from 0
    result = undirected_reachable_flags([[0, 1], [1, 2]])
    assert result == [True, True, True]
    und = build_adj(3, [(0, 1), (1, 2)], directed=False)
    dire = build_adj(3, [(0, 1), (1, 2)], directed=True)
    assert reachable_adj(und, 2) == [True, True, True]
    assert reachable_adj(dire, 2) == [False, False, True]
    assert reachable_adj(dire, 0) == [True, True, True]
    assert reachable_adj(build_adj(2, [(0, 1)], directed=True), 1) == [False, True]
    return result


def demo_path_exists() -> bool:
    # path 0-1-2-3: 0 reaches last=3
    result = path_exists([[0, 1], [1, 2], [2, 3]])
    assert result is True
    adj = [[1, 2], [0, 3], [0], [1]]
    assert path_exists_adj(adj, 0, 3) is True
    assert path_exists_adj(adj, 2, 3) is True
    assert path_exists_adj([[1], [0], []], 0, 2) is False
    assert path_exists_adj([[]], 0, 0) is True
    assert path_exists_adj([[1], [0]], 0, 5) is False
    # disconnected last vertex
    assert path_exists([[0, 1], [2, 3]]) is False  # 0 ↛ 3 undirected? wait 0-1 and 2-3, n=4, 0↛3
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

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
        id="cat-madp-b3-adj-dfs-visited-mark-enter",
        band="B3",
        kind="pattern",
        category_id="graph-dfs-bfs",
        meta_ids=list(_META_REC_ADT),
        title="Adj DFS visited mark enter",
        problem=(
            "Graph DFS on undirected adj lists; mark visited on enter before "
            "neighbor walk. Edge streams; start pinned to 0. Emit preorder."
        ),
        steps=[
            "Build undirected adj from edge streams (dense 0..max)",
            "visited all False; walk(0)",
            "On enter: mark True, append to order",
            "For each unvisited neighbor: recurse",
            "Emit visit order (each reachable once)",
        ],
        input_kind="lists",
        demo=demo_dfs_order,
        trace_fn=trace_dfs_order,
    ),
    Case(
        id="cat-madp-b3-adj-bfs-queue-dist-layer",
        band="B3",
        kind="pattern",
        category_id="graph-dfs-bfs",
        meta_ids=list(_META_REC_ADT),
        title="Adj BFS queue dist layer",
        problem=(
            "Unweighted BFS distances from 0; first touch is min layer. "
            "Queue = list + head (no deque). Unreached stay -1."
        ),
        steps=[
            "dist all -1; dist[0]=0; queue [0]; head=0",
            "Dequeue u; for each unseen neighbor v",
            "dist[v]=dist[u]+1; enqueue v",
            "Unreached stay -1",
            "Emit dist list",
        ],
        input_kind="lists",
        demo=demo_bfs_dist,
        trace_fn=trace_bfs_dist,
    ),
    Case(
        id="cat-madp-b3-connected-components-restart-scan",
        band="B3",
        kind="pattern",
        category_id="graph-dfs-bfs",
        meta_ids=list(_META_REC_ADT),
        title="Connected components restart scan",
        problem=(
            "Scan all vertices; restart DFS from each unvisited seed → one "
            "component. Emit nested lists with each component sorted."
        ),
        steps=[
            "visited all False",
            "For u in 0..n-1 if not visited: new bucket",
            "DFS grow bucket, mark all reached",
            "Sort bucket; append to components",
            "Isolates are singleton comps",
        ],
        input_kind="lists",
        demo=demo_components,
        trace_fn=trace_components,
    ),
    Case(
        id="cat-madp-b3-directed-vs-undir-edge-walk",
        band="B3",
        kind="pattern",
        category_id="graph-dfs-bfs",
        meta_ids=list(_META_REC_ADT),
        title="Directed vs undir edge walk",
        problem=(
            "Same edges, different reachability: undirected dual-writes both "
            "ends. Emit undirected reachable flags from 0; demo pins directed gap."
        ),
        steps=[
            "Build undirected adj (dual append)",
            "Walk from 0 with stack mark-enter",
            "Flags[v] True iff reached",
            "Demo: directed one-way fails reverse reach",
            "Emit flag list",
        ],
        input_kind="lists",
        demo=demo_undirected_reachable_flags,
        trace_fn=trace_undirected_reachable_flags,
    ),
    Case(
        id="cat-madp-b3-path-exists-early-exit-search",
        band="B3",
        kind="pattern",
        category_id="graph-dfs-bfs",
        meta_ids=list(_META_REC_PROC),
        title="Path exists early exit search",
        problem=(
            "BFS from 0 to last vertex (n-1) with early exit on first discovery "
            "of dst. Cycles marked; no full traversal required on hit."
        ),
        steps=[
            "n from edges; src=0 dst=n-1; src==dst → True",
            "BFS list+head from src with seen",
            "On neighbor == dst → return True immediately",
            "Exhaust queue → False",
            "Emit bool",
        ],
        input_kind="lists",
        demo=demo_path_exists,
        trace_fn=trace_path_exists,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-graph-dfs-bfs",
    band="B3",
    category_id="graph-dfs-bfs",
    title="Graph DFS/BFS",
    case_ids=[c.id for c in CASES],
    summary=(
        "Adj-list walk: DFS mark-on-enter, BFS dist layers (list+head), "
        "component restart scan, directed vs undirected reachability, path early-exit."
    ),
)
