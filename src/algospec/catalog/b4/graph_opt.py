"""Graph-opt B4: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b4/graph-opt/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Heaps: ``algospec.util.heap.MinHeap`` only (Dijkstra / Prim).
CLI edge inputs use ``lists`` kind; each stream is one weighted edge [u,v,w].
n inferred from max endpoint (dense 0..max). Source pinned to 0 where applicable.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.heap import MinHeap

# Sentinel for unreachable; CLI maps large/INF → -1
_INF = 10**18

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _weighted_edges(streams: list[list[int]]) -> list[tuple[int, int, int]]:
    """Normalize lists input to (u, v, w); each stream is one weighted edge."""
    out: list[tuple[int, int, int]] = []
    for s in streams:
        if len(s) < 3:
            continue
        out.append((s[0], s[1], s[2]))
    return out


def _n_from_wedges(edges: list[tuple[int, int, int]]) -> int:
    """Dense universe 0..max inclusive; empty → 0."""
    if not edges:
        return 0
    m = 0
    for u, v, _w in edges:
        if u > m:
            m = u
        if v > m:
            m = v
    return m + 1


def _dist_cli(dist: list[int]) -> list[int]:
    """Map INF / large sentinels to -1 for assert-friendly CLI oracles."""
    return [-1 if d >= _INF // 2 else d for d in dist]


def _matrix_cli(d: list[list[int]]) -> list[list[int]]:
    return [[-1 if x >= _INF // 2 else x for x in row] for row in d]


class _DSU:
    """Hand-roll DSU: path compression + union-by-size."""

    def __init__(self, n: int) -> None:
        self.p = list(range(n))
        self.sz = [1] * n

    def find(self, x: int) -> int:
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.sz[ra] < self.sz[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        self.sz[ra] += self.sz[rb]
        return True


# ---------------------------------------------------------------------------
# Core solvers (n, edges)
# ---------------------------------------------------------------------------


def dijkstra_core(n: int, edges: list[tuple[int, int, int]], src: int = 0) -> list[int]:
    """Non-neg digraph SSSP via lazy Dijkstra + MinHeap.

    Pre:  nodes 0..n-1; edges (u,v,w) with w >= 0; 0 <= src < n.
    Post: dist[v] shortest from src, or _INF if unreachable.
    """
    if n <= 0:
        return []
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u, v, w in edges:
        if w < 0:
            raise ValueError("negative weight — use Bellman-Ford")
        adj[u].append((v, w))

    dist = [_INF] * n
    dist[src] = 0
    h = MinHeap()
    h.push((0, src))

    while h:
        d, u = h.pop()
        if d != dist[u]:
            continue  # stale lazy key
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                h.push((nd, v))
    return dist


def bellman_ford_core(
    n: int, edges: list[tuple[int, int, int]], src: int = 0
) -> tuple[list[int], bool]:
    """Bellman–Ford: |V|−1 relax passes + V-th neg-cycle probe.

    Pre:  nodes 0..n-1; edges may have negative weights.
    Post: (dist, has_neg_cycle). dist uses _INF for unreachable.
    """
    if n <= 0:
        return [], False
    dist = [_INF] * n
    dist[src] = 0

    for _ in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] >= _INF:
                continue
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                updated = True
        if not updated:
            break

    has_neg = False
    for u, v, w in edges:
        if dist[u] < _INF and dist[u] + w < dist[v]:
            has_neg = True
            break
    return dist, has_neg


def floyd_warshall_core(
    n: int, edges: list[tuple[int, int, int]]
) -> list[list[int]]:
    """All-pairs SP; triple loop k outer, then i, j.

    Pre:  nodes 0..n-1; parallel edges keep min.
    Post: d[i][j] shortest i→j or _INF; diagonal 0 if no neg self-cycle.
    """
    if n <= 0:
        return []
    d = [[_INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v] = w

    for k in range(n):
        for i in range(n):
            if d[i][k] >= _INF:
                continue
            for j in range(n):
                if d[k][j] >= _INF:
                    continue
                nd = d[i][k] + d[k][j]
                if nd < d[i][j]:
                    d[i][j] = nd
    return d


def kruskal_core(
    n: int, edges: list[tuple[int, int, int]]
) -> tuple[int, list[tuple[int, int, int]]]:
    """Kruskal MST (forest if disconnected); union-by-size DSU.

    Pre:  undirected edges (u,v,w).
    Post: (total_weight, mst_edges).
    """
    if n <= 0:
        return 0, []
    es = sorted(edges, key=lambda t: t[2])
    dsu = _DSU(n)
    mst: list[tuple[int, int, int]] = []
    total = 0
    for u, v, w in es:
        if dsu.union(u, v):
            mst.append((u, v, w))
            total += w
            if len(mst) == n - 1:
                break
    return total, mst


def prim_core(
    n: int, edges: list[tuple[int, int, int]], seed: int = 0
) -> tuple[int, list[tuple[int, int, int]]]:
    """Prim MST from seed; MinHeap of cut edges (w, u_in, v_out).

    Pre:  undirected edges; connected for full tree.
    Post: (total_weight, mst_edges). Partial if disconnected.
    """
    if n <= 0:
        return 0, []
    if n == 1:
        return 0, []
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))

    in_s = [False] * n
    in_s[seed] = True
    h = MinHeap()
    for v, w in adj[seed]:
        h.push((w, seed, v))

    mst: list[tuple[int, int, int]] = []
    total = 0
    taken = 1
    while h and taken < n:
        w, u, v = h.pop()
        if in_s[v]:
            continue
        in_s[v] = True
        mst.append((u, v, w))
        total += w
        taken += 1
        for x, wx in adj[v]:
            if not in_s[x]:
                h.push((wx, v, x))
    return total, mst


# ---------------------------------------------------------------------------
# CLI solvers (lists streams of [u,v,w]; src/seed = 0)
# ---------------------------------------------------------------------------


def dijkstra(streams: list[list[int]]) -> list[int]:
    """Dijkstra from 0; dist list with -1 for unreachable."""
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    if n == 0:
        return []
    return _dist_cli(dijkstra_core(n, edges, 0))


def bellman_ford(streams: list[list[int]]) -> list[int]:
    """BF from 0; dist list with -1 for unreachable. Neg cycle → []."""
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    if n == 0:
        return []
    dist, has_neg = bellman_ford_core(n, edges, 0)
    if has_neg:
        return []
    return _dist_cli(dist)


def floyd_warshall(streams: list[list[int]]) -> list[list[int]]:
    """All-pairs matrix; -1 for unreachable. Full nested list oracle."""
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    if n == 0:
        return []
    return _matrix_cli(floyd_warshall_core(n, edges))


def kruskal_mst(streams: list[list[int]]) -> int:
    """Kruskal total MST (forest) weight."""
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    if n == 0:
        return 0
    total, _mst = kruskal_core(n, edges)
    return total


def prim_mst(streams: list[list[int]]) -> int:
    """Prim total MST weight from seed 0."""
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    if n == 0:
        return 0
    total, _mst = prim_core(n, edges, 0)
    return total


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_dijkstra(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "dist": []}, "empty"))
        return [], events

    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    dist = [_INF] * n
    dist[0] = 0
    h = MinHeap()
    h.push((0, 0))
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "dist": _dist_cli(dist)},
            "seed dist[0]=0",
        )
    )

    while h:
        d, u = h.pop()
        if d != dist[u]:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "stale", "u": u, "d": d, "dist_u": dist[u]},
                    "skip stale key",
                )
            )
            continue
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "settle", "u": u, "d": d},
                "extract-min settle",
            )
        )
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                h.push((nd, v))
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "phase": "relax",
                            "u": u,
                            "v": v,
                            "w": w,
                            "nd": nd,
                            "dist": _dist_cli(dist),
                        },
                        "relax improve + push",
                    )
                )

    result = _dist_cli(dist)
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "dist": result}, "SSSP done"))
    return result, events


def trace_bellman_ford(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "dist": []}, "empty"))
        return [], events

    dist = [_INF] * n
    dist[0] = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "passes": n - 1},
            "BF init dist[0]=0",
        )
    )

    for p in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] >= _INF:
                continue
            nd = dist[u] + w
            if nd < dist[v]:
                dist[v] = nd
                updated = True
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {
                            "phase": "relax",
                            "pass": p + 1,
                            "u": u,
                            "v": v,
                            "w": w,
                            "nd": nd,
                        },
                        f"pass {p + 1} relax",
                    )
                )
        if not updated:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "early_fix", "pass": p + 1},
                    "no improve → early stop",
                )
            )
            break

    has_neg = False
    for u, v, w in edges:
        if dist[u] < _INF and dist[u] + w < dist[v]:
            has_neg = True
            break
    step += 1
    if has_neg:
        events.append(
            TraceEvent(
                step,
                {"phase": "emit", "dist": [], "has_neg": True},
                "V-th pass: neg cycle → []",
            )
        )
        return [], events

    result = _dist_cli(dist)
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "dist": result, "has_neg": False},
            "|V|-1 done; no neg cycle",
        )
    )
    return result, events


def trace_floyd_warshall(
    streams: list[list[int]],
) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "d": []}, "empty"))
        return [], events

    d = [[_INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        if w < d[u][v]:
            d[u][v] = w
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "d": _matrix_cli(d)},
            "seed matrix + diagonal 0",
        )
    )

    for k in range(n):
        improved = 0
        for i in range(n):
            if d[i][k] >= _INF:
                continue
            for j in range(n):
                if d[k][j] >= _INF:
                    continue
                nd = d[i][k] + d[k][j]
                if nd < d[i][j]:
                    d[i][j] = nd
                    improved += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "via_k",
                    "k": k,
                    "improved": improved,
                    "d": _matrix_cli(d),
                },
                f"intermediate set includes {k}",
            )
        )

    result = _matrix_cli(d)
    step += 1
    d02 = result[0][2] if n > 2 else (result[0][0] if n else -1)
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "d": result, "d_0_2": d02},
            "all-pairs done",
        )
    )
    return result, events


def trace_kruskal(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "total": 0}, "empty"))
        return 0, events

    es = sorted(edges, key=lambda t: t[2])
    dsu = _DSU(n)
    mst: list[tuple[int, int, int]] = []
    total = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "sorted": list(es)},
            "sort edges by weight",
        )
    )
    for u, v, w in es:
        same = dsu.find(u) == dsu.find(v)
        if same:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "skip", "u": u, "v": v, "w": w},
                    "same component → cycle skip",
                )
            )
            continue
        dsu.union(u, v)
        mst.append((u, v, w))
        total += w
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "take",
                    "u": u,
                    "v": v,
                    "w": w,
                    "total": total,
                    "edges": len(mst),
                },
                "union + accept edge",
            )
        )
        if len(mst) == n - 1:
            break

    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "total": total, "mst": list(mst)},
            "MST weight",
        )
    )
    return total, events


def trace_prim(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _weighted_edges(streams)
    n = _n_from_wedges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "total": 0}, "empty"))
        return 0, events
    if n == 1:
        events.append(TraceEvent(step, {"phase": "emit", "total": 0}, "single node"))
        return 0, events

    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))

    in_s = [False] * n
    in_s[0] = True
    h = MinHeap()
    for v, w in adj[0]:
        h.push((w, 0, v))
    mst: list[tuple[int, int, int]] = []
    total = 0
    taken = 1
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "seed": 0, "n": n},
            "Prim cut: S={0}",
        )
    )

    while h and taken < n:
        w, u, v = h.pop()
        if in_s[v]:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"phase": "stale", "u": u, "v": v, "w": w},
                    "v already in S",
                )
            )
            continue
        in_s[v] = True
        mst.append((u, v, w))
        total += w
        taken += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "grow",
                    "u": u,
                    "v": v,
                    "w": w,
                    "total": total,
                    "taken": taken,
                },
                "accept light cut edge",
            )
        )
        for x, wx in adj[v]:
            if not in_s[x]:
                h.push((wx, v, x))

    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "total": total, "mst": list(mst)},
            "Prim MST weight",
        )
    )
    return total, events


# ---------------------------------------------------------------------------
# Demos
# ---------------------------------------------------------------------------


def demo_dijkstra() -> list[int]:
    # classic: 0→1:1, 0→2:4, 1→2:2, 1→3:6, 2→3:3 → [0,1,3,6]
    e = [[0, 1, 1], [0, 2, 4], [1, 2, 2], [1, 3, 6], [2, 3, 3]]
    result = dijkstra(e)
    assert result == [0, 1, 3, 6]
    core = dijkstra_core(4, [(0, 1, 1), (0, 2, 4), (1, 2, 2), (1, 3, 6), (2, 3, 3)], 0)
    assert core == [0, 1, 3, 6]
    # n from max endpoint: edges only touch 0,1 → n=2
    assert dijkstra([[0, 1, 5]]) == [0, 5]
    # explicit n=3 leaves node 2 unreachable (_INF / -1)
    assert dijkstra_core(3, [(0, 1, 5)], 0)[2] == _INF
    assert _dist_cli(dijkstra_core(3, [(0, 1, 5)], 0)) == [0, 5, -1]
    assert dijkstra_core(1, [], 0) == [0]
    # hub tiny: {0:0,1:1,2:2}
    assert dijkstra([[0, 1, 1], [1, 2, 1]]) == [0, 1, 2]
    tr, ev = trace_dijkstra(e)
    assert tr == result
    assert any(x.note for x in ev)
    return result


def demo_bellman_ford() -> list[int]:
    # path 0→1→2 with helpful negative edge
    e = [[0, 1, 5], [1, 2, -2], [0, 2, 6]]
    result = bellman_ford(e)
    assert result == [0, 5, 3]
    d, neg = bellman_ford_core(3, [(0, 1, 5), (1, 2, -2), (0, 2, 6)], 0)
    assert d == [0, 5, 3] and neg is False
    # unreachable stays INF internally
    d2, _ = bellman_ford_core(3, [(0, 1, 1)], 0)
    assert d2[2] == _INF
    assert bellman_ford([[0, 1, 1]]) == [0, 1]
    # neg cycle reachable from 0 → []
    assert bellman_ford([[0, 1, 1], [1, 0, -2]]) == []
    _, neg2 = bellman_ford_core(2, [(0, 1, 1), (1, 0, -2)], 0)
    assert neg2 is True
    tr, ev = trace_bellman_ford(e)
    assert tr == result
    assert any("relax" in (x.state.get("phase") or "") or x.note for x in ev)
    return result


def demo_floyd_warshall() -> list[list[int]]:
    # 0—1—2 triangle
    e = [[0, 1, 3], [1, 2, 1], [0, 2, 10], [2, 0, 2]]
    result = floyd_warshall(e)
    assert result[0][1] == 3
    assert result[0][2] == 4  # 0→1→2 better than direct 10
    assert result[1][0] == 3  # 1→2→0
    assert result[2][1] == 5  # 2→0→1
    assert result[0][0] == 0
    d = floyd_warshall_core(3, [(0, 1, 3), (1, 2, 1), (0, 2, 10), (2, 0, 2)])
    assert d[0][2] == 4
    assert floyd_warshall_core(1, []) == [[0]]
    tr, ev = trace_floyd_warshall(e)
    assert tr == result
    assert tr[0][2] == 4
    assert any(x.state.get("phase") == "via_k" for x in ev)
    return result


def demo_kruskal() -> int:
    e = [[0, 1, 1], [1, 2, 2], [0, 2, 3], [0, 3, 4], [2, 3, 5]]
    result = kruskal_mst(e)
    assert result == 7
    tot, mst = kruskal_core(
        4, [(0, 1, 1), (1, 2, 2), (0, 2, 3), (0, 3, 4), (2, 3, 5)]
    )
    assert tot == 7
    assert len(mst) == 3
    assert set(w for _, _, w in mst) == {1, 2, 4}
    # disconnected forest
    tot2, mst2 = kruskal_core(4, [(0, 1, 1), (2, 3, 2)])
    assert tot2 == 3 and len(mst2) == 2
    assert kruskal_mst([[0, 1, 1], [2, 3, 2]]) == 3
    assert kruskal_core(1, []) == (0, [])
    # hub pin weight 3
    assert kruskal_mst([[0, 1, 1], [1, 2, 2], [0, 2, 5]]) == 3
    tr, ev = trace_kruskal(e)
    assert tr == result
    assert any(x.state.get("phase") == "take" for x in ev)
    return result


def demo_prim() -> int:
    e = [[0, 1, 1], [1, 2, 2], [0, 2, 3], [0, 3, 4], [2, 3, 5]]
    result = prim_mst(e)
    assert result == 7
    tot, mst = prim_core(
        4, [(0, 1, 1), (1, 2, 2), (0, 2, 3), (0, 3, 4), (2, 3, 5)], 0
    )
    assert tot == 7
    assert len(mst) == 3
    assert prim_core(1, [], 0) == (0, [])
    # same weight as Kruskal on connected graphs
    assert prim_mst(e) == kruskal_mst(e)
    assert prim_mst([[0, 1, 1], [1, 2, 2], [0, 2, 5]]) == 3
    tr, ev = trace_prim(e)
    assert tr == result
    assert any(x.state.get("phase") == "grow" for x in ev)
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_OPT_ADT = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-adt-structure",
]
_META_OPT_INV = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-invariant-progress",
]
_META_OPT_ITER = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-iterative-motion",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b4-relax-edge-until-fix-handroll-pq",
        band="B4",
        kind="pattern",
        category_id="graph-opt",
        meta_ids=list(_META_OPT_ADT),
        title="Relax edge until fix handroll pq",
        problem=(
            "Non-negative digraph SSSP: Dijkstra with hand-rolled MinHeap of "
            "(dist, node). Lazy decrease-key; skip stale pops. Emit dist from 0 "
            "(-1 if unreachable)."
        ),
        steps=[
            "dist[0]=0; others INF; push (0,0) into MinHeap",
            "While heap: pop (d,u); if d!=dist[u] skip stale",
            "For each edge u→v,w: if d+w < dist[v]: update + push",
            "Heap empty ⇒ no improving relax remains",
            "Emit dist list with -1 for INF",
        ],
        input_kind="lists",
        demo=demo_dijkstra,
        trace_fn=trace_dijkstra,
    ),
    Case(
        id="cat-madp-b4-bellman-ford-v-minus-1-relax-pass",
        band="B4",
        kind="pattern",
        category_id="graph-opt",
        meta_ids=list(_META_OPT_INV),
        title="Bellman Ford v minus 1 relax pass",
        problem=(
            "Edge list may have negative weights. Run |V|−1 full relax-all-edges "
            "passes; V-th pass detects neg cycle. Emit dist from 0 (-1 unreached) "
            "or [] if src-reachable neg cycle."
        ),
        steps=[
            "dist[0]=0; others INF",
            "For pass in 1..n-1: for each (u,v,w) try improve dist[v]",
            "Early stop if a pass makes no change",
            "V-th probe: any improve ⇒ neg cycle → []",
            "Emit dist list with -1 for INF",
        ],
        input_kind="lists",
        demo=demo_bellman_ford,
        trace_fn=trace_bellman_ford,
    ),
    Case(
        id="cat-madp-b4-floyd-warshall-triple-k-i-j",
        band="B4",
        kind="pattern",
        category_id="graph-opt",
        meta_ids=list(_META_OPT_ITER),
        title="Floyd Warshall triple k i j",
        problem=(
            "Dense all-pairs SP via DP on intermediate vertex set. Triple loop "
            "k→i→j: d[i][j]=min(d[i][j], d[i][k]+d[k][j]). Emit full matrix "
            "(-1 unreachable); pin d[0][2] in demos."
        ),
        steps=[
            "d = n×n; INF off-edge; 0 on diagonal; seed direct edges",
            "for k in 0..n-1: for i: for j: relax via k",
            "After k, paths may use intermediates ⊆ {0..k}",
            "Optional: d[i][i]<0 ⇒ neg cycle at i",
            "Emit nested matrix with -1 for INF",
        ],
        input_kind="lists",
        demo=demo_floyd_warshall,
        trace_fn=trace_floyd_warshall,
    ),
    Case(
        id="cat-madp-b4-mst-kruskal-sort-union-by-size",
        band="B4",
        kind="pattern",
        category_id="graph-opt",
        meta_ids=list(_META_OPT_ADT),
        title="Mst Kruskal sort union by size",
        problem=(
            "Undirected weighted graph → MST weight via Kruskal: sort edges "
            "ascending; accept if endpoints in different DSU components; "
            "union-by-size hand-roll. Emit total weight int."
        ),
        steps=[
            "DSU make-set for each vertex",
            "Sort edges by weight ascending",
            "For e=(u,v,w): if find(u)≠find(v): take e; union-by-size",
            "Stop at n-1 edges or edges exhausted",
            "Emit total weight (forest sum if disconnected)",
        ],
        input_kind="lists",
        demo=demo_kruskal,
        trace_fn=trace_kruskal,
    ),
    Case(
        id="cat-madp-b4-prim-cut-grow-handroll-pq",
        band="B4",
        kind="pattern",
        category_id="graph-opt",
        meta_ids=list(_META_OPT_ADT),
        title="Prim cut grow handroll pq",
        problem=(
            "Connected undirected weighted graph; Prim grows S from seed 0: "
            "always add lightest edge crossing the cut via MinHeap of candidates. "
            "Emit total weight int."
        ),
        steps=[
            "S={0}; push all edges from seed into MinHeap",
            "Pop min (w,u,v); if v already in S skip",
            "Add v to S; take edge; push edges from v outward",
            "Until |S|=n or heap empty",
            "Emit total weight",
        ],
        input_kind="lists",
        demo=demo_prim,
        trace_fn=trace_prim,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b4-graph-opt",
    band="B4",
    category_id="graph-opt",
    title="Graph-opt",
    case_ids=[c.id for c in CASES],
    summary=(
        "Graph optimization: Dijkstra MinHeap relax, Bellman–Ford |V|−1, "
        "Floyd–Warshall k-i-j, Kruskal UF-by-size, Prim cut-grow MinHeap."
    ),
)
