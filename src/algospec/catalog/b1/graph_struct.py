"""Graph-struct B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/graph-struct/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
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


def empty_graph(n: int) -> list[list[int]]:
    """Dense vertex ids 0..n-1; adj list per vertex."""
    return [[] for _ in range(n)]


def add_edge_undirected(adj: list[list[int]], u: int, v: int) -> None:
    """Undirected dual-append; self-loop once."""
    n = len(adj)
    if not (0 <= u < n and 0 <= v < n):
        raise ValueError("vertex out of range")
    adj[u].append(v)
    if u != v:
        adj[v].append(u)


def build_undirected(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    adj = empty_graph(n)
    for u, v in edges:
        add_edge_undirected(adj, u, v)
    return adj


def build_directed(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    adj = empty_graph(n)
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("vertex out of range")
        adj[u].append(v)
    return adj


def empty_matrix(n: int) -> list[list[int]]:
    return [[0] * n for _ in range(n)]


def add_edge_matrix_undirected(mat: list[list[int]], u: int, v: int) -> None:
    mat[u][v] = 1
    mat[v][u] = 1


def matrix_neighbors(mat: list[list[int]], u: int) -> list[int]:
    return [v for v, bit in enumerate(mat[u]) if bit]


def is_symmetric(adj: list[list[int]]) -> bool:
    """True iff every arc has reverse (undirected integrity)."""
    n = len(adj)
    for u in range(n):
        for v in adj[u]:
            if u not in adj[v]:
                return False
    return True


def neighbors4(r: int, c: int, m: int, n: int) -> list[tuple[int, int]]:
    """Implicit grid: unit orthogonal steps, in-bounds only."""
    out: list[tuple[int, int]] = []
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < m and 0 <= nc < n:
            out.append((nr, nc))
    return out


# ---------------------------------------------------------------------------
# Pure-Python solvers (CLI input_kind signatures)
# ---------------------------------------------------------------------------


def degree_of_one(streams: list[list[int]]) -> int:
    """Undirected adj-list from edge streams; return degree of vertex 1.

    Pre:  streams is list of [u, v] edge pairs (lists kind).
    Post: result == len(adj[1]) after dual-write build (0 if n <= 1).
    """
    edges = _edge_pairs(streams)
    n = max(_n_from_edges(edges), 2)  # ensure vertex 1 exists for degree query
    adj = build_undirected(n, edges)
    return len(adj[1])


def matrix_neighbors_of_one(streams: list[list[int]]) -> list[int]:
    """Build undirected adj matrix from edges; return sorted neighbors of 1.

    has_edge is Θ(1) index; neighbors scans the row Θ(V).
    """
    edges = _edge_pairs(streams)
    n = max(_n_from_edges(edges), 2)
    mat = empty_matrix(n)
    for u, v in edges:
        add_edge_matrix_undirected(mat, u, v)
    return sorted(matrix_neighbors(mat, 1))


def edge_list_to_adj_flat(streams: list[list[int]]) -> list[int]:
    """Build undirected adj lists; flatten each row with neighbors sorted.

    Post: concat of sorted(adj[u]) for u in 0..n-1.
    """
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return []
    adj = build_undirected(n, edges)
    flat: list[int] = []
    for u in range(n):
        row = sorted(adj[u])
        for v in row:
            flat.append(v)
    return flat


def undirected_is_symmetric(streams: list[list[int]]) -> bool:
    """Build undirected adj from edges; pin is_symmetric → True."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return True
    adj = build_undirected(n, edges)
    return is_symmetric(adj)


def neighbors4_degree(a: list[int]) -> int:
    """array_only [r, c, m, n] → degree under 4-neighbor rule.

    Pre:  a has at least 4 ints: row, col, rows, cols.
    Post: number of in-bounds orthogonal neighbors.
    """
    if len(a) < 4:
        raise ValueError("need [r, c, m, n]")
    r, c, m, n = a[0], a[1], a[2], a[3]
    return len(neighbors4(r, c, m, n))


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_degree_of_one(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = max(_n_from_edges(edges), 2)
    adj = empty_graph(n)
    step = 0
    events.append(
        TraceEvent(step, {"phase": "state", "n": n, "adj": [list(r) for r in adj]}, "seed empty adj")
    )
    for u, v in edges:
        add_edge_undirected(adj, u, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "edge": [u, v],
                    "adj": [list(r) for r in adj],
                },
                f"add_edge undirected ({u},{v})",
            )
        )
    deg = len(adj[1])
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "vertex": 1, "degree": deg, "neighbors": list(adj[1])},
            "emit degree of 1",
        )
    )
    return deg, events


def trace_matrix_neighbors_of_one(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = max(_n_from_edges(edges), 2)
    mat = empty_matrix(n)
    step = 0
    events.append(
        TraceEvent(step, {"phase": "state", "n": n}, "allocate n×n zeros")
    )
    for u, v in edges:
        add_edge_matrix_undirected(mat, u, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "edge": [u, v],
                    "has_uv": mat[u][v] != 0,
                    "has_vu": mat[v][u] != 0,
                },
                f"matrix dual-set ({u},{v})",
            )
        )
    neigh = sorted(matrix_neighbors(mat, 1))
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "emit",
                "vertex": 1,
                "neighbors": list(neigh),
                "has_edge_01": mat[0][1] != 0 if n > 1 else False,
            },
            "row-scan neighbors of 1 (sorted)",
        )
    )
    return neigh, events


def trace_edge_list_to_adj_flat(
    streams: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "flat": []}, "empty E → []"))
        return [], events
    adj = empty_graph(n)
    events.append(
        TraceEvent(step, {"phase": "state", "n": n, "adj": [list(r) for r in adj]}, "init adj")
    )
    for u, v in edges:
        add_edge_undirected(adj, u, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "progress", "edge": [u, v], "adj": [list(r) for r in adj]},
                f"materialize ({u},{v})",
            )
        )
    flat: list[int] = []
    for u in range(n):
        row = sorted(adj[u])
        for v in row:
            flat.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "flatten", "u": u, "row": list(row), "flat": list(flat)},
                f"sort+append adj[{u}]",
            )
        )
    step += 1
    events.append(TraceEvent(step, {"phase": "emit", "flat": list(flat)}, "emit flat"))
    return flat, events


def trace_undirected_is_symmetric(
    streams: list[list[int]],
) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "symmetric": True}, "empty → True"))
        return True, events
    adj = build_undirected(n, edges)
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "adj": [list(r) for r in adj], "mode": "undirected"},
            "build undirected (dual write)",
        )
    )
    ok = True
    for u in range(n):
        for v in adj[u]:
            step += 1
            rev = u in adj[v]
            events.append(
                TraceEvent(
                    step,
                    {"phase": "progress", "u": u, "v": v, "reverse": rev},
                    "check reverse arc" if rev else "missing reverse",
                )
            )
            if not rev:
                ok = False
                step += 1
                events.append(
                    TraceEvent(step, {"phase": "emit", "symmetric": False}, "not symmetric")
                )
                return False, events
    step += 1
    events.append(
        TraceEvent(step, {"phase": "emit", "symmetric": ok}, "undirected pin → True")
    )
    return ok, events


def trace_neighbors4_degree(a: list[int]) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if len(a) < 4:
        raise ValueError("need [r, c, m, n]")
    r, c, m, n = a[0], a[1], a[2], a[3]
    step = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "r": r, "c": c, "m": m, "n": n},
            "implicit cell + dims",
        )
    )
    out: list[list[int]] = []
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        inbound = 0 <= nr < m and 0 <= nc < n
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "dr": dr,
                    "dc": dc,
                    "nr": nr,
                    "nc": nc,
                    "in_bounds": inbound,
                },
                "accept neighbor" if inbound else "filter OOB",
            )
        )
        if inbound:
            out.append([nr, nc])
    deg = len(out)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "neighbors": out, "degree": deg},
            "emit degree",
        )
    )
    return deg, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_degree_of_one() -> int:
    # edges 0-1, 1-2 → adj[1] = [0, 2], degree 2
    result = degree_of_one([[0, 1], [1, 2]])
    assert result == 2
    assert degree_of_one([[0, 1]]) == 1
    assert degree_of_one([[0, 2], [2, 3]]) == 0  # 1 isolated in universe
    # isolate 1 still present when n forced
    edges = [(0, 2)]
    n = max(_n_from_edges(edges), 2)
    adj = build_undirected(n, edges)
    assert adj[1] == []
    return result


def demo_matrix_neighbors_of_one() -> list[int]:
    result = matrix_neighbors_of_one([[0, 1], [1, 2]])
    assert result == [0, 2]
    # has_edge Θ(1) pin
    edges = _edge_pairs([[0, 1], [1, 2]])
    n = max(_n_from_edges(edges), 2)
    mat = empty_matrix(n)
    for u, v in edges:
        add_edge_matrix_undirected(mat, u, v)
    assert mat[0][1] != 0 and mat[1][0] != 0
    assert mat[0][2] == 0
    assert matrix_neighbors_of_one([[0, 1]]) == [0]
    return result


def demo_edge_list_to_adj_flat() -> list[int]:
    # 0-1, 1-2 → adj [[1],[0,2],[1]] → flat sorted rows [1, 0, 2, 1]
    result = edge_list_to_adj_flat([[0, 1], [1, 2]])
    assert result == [1, 0, 2, 1]
    assert edge_list_to_adj_flat([]) == []
    assert edge_list_to_adj_flat([[0, 1], [0, 2]]) == [1, 2, 0, 0]
    return result


def demo_undirected_is_symmetric() -> bool:
    result = undirected_is_symmetric([[0, 1], [1, 2]])
    assert result is True
    # directed pin: one-way is not symmetric
    d = build_directed(3, [(0, 1), (1, 2)])
    assert not is_symmetric(d)
    assert 1 in d[0] and 0 not in d[1]
    u = build_undirected(3, [(0, 1), (1, 2)])
    assert is_symmetric(u)
    return result


def demo_neighbors4_degree() -> int:
    # corner (0,0) in 2×2 → degree 2
    result = neighbors4_degree([0, 0, 2, 2])
    assert result == 2
    assert neighbors4_degree([1, 1, 3, 3]) == 4  # interior
    assert neighbors4_degree([0, 1, 3, 4]) == 3  # edge
    assert set(neighbors4(1, 1, 3, 3)) == {(0, 1), (2, 1), (1, 0), (1, 2)}
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_ADT = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
]
_META_ADT_INV = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-adj-list-undirected-add-edge",
        band="B1",
        kind="pattern",
        category_id="graph-struct",
        meta_ids=list(_META_ADT_INV),
        title="Adj-list undirected add-edge",
        problem=(
            "Undirected add_edge dual-appends both endpoints; vertices 0..n-1 "
            "are pre-seeded so isolates appear. Return degree of vertex 1."
        ),
        steps=[
            "Seed adj[i]=[] for i in 0..n-1",
            "On edge (u,v): append both ways (self-loop once)",
            "Assert symmetry: v in adj[u] iff u in adj[v]",
            "Degree(u) = len(adj[u]); emit degree of 1",
        ],
        input_kind="lists",
        demo=demo_degree_of_one,
        trace_fn=trace_degree_of_one,
    ),
    Case(
        id="cat-madp-b1-adj-matrix-has-edge-o1",
        band="B1",
        kind="pattern",
        category_id="graph-struct",
        meta_ids=list(_META_ADT),
        title="Adj-matrix has-edge O(1)",
        problem=(
            "V×V 0/1 matrix: undirected add sets both cells; has_edge is Θ(1) "
            "index. Emit sorted neighbors of vertex 1 (row scan Θ(V))."
        ),
        steps=[
            "Allocate n×n zeros",
            "Undirected add sets mat[u][v] and mat[v][u]",
            "has_edge = mat[u][v] != 0 (Θ(1))",
            "neighbors(u) = scan row; emit sorted neighbors of 1",
        ],
        input_kind="lists",
        demo=demo_matrix_neighbors_of_one,
        trace_fn=trace_matrix_neighbors_of_one,
    ),
    Case(
        id="cat-madp-b1-edge-list-to-adj-build",
        band="B1",
        kind="pattern",
        category_id="graph-struct",
        meta_ids=list(_META_ADT),
        title="Edge-list to adj build",
        problem=(
            "Materialize undirected adj lists from an edge list so neighbors "
            "are Θ(deg) not O(E). Flatten sorted rows as the representation."
        ),
        steps=[
            "Infer dense universe 0..max from endpoints",
            "Init empty list per vertex",
            "For each edge, dual-append endpoints",
            "Sort each row; flatten concat → emit",
        ],
        input_kind="lists",
        demo=demo_edge_list_to_adj_flat,
        trace_fn=trace_edge_list_to_adj_flat,
    ),
    Case(
        id="cat-madp-b1-directed-symmetry-pin",
        band="B1",
        kind="pattern",
        category_id="graph-struct",
        meta_ids=list(_META_ADT),
        title="Directed symmetry pin",
        problem=(
            "Directed add is one-way; undirected dual-writes. is_symmetric "
            "checks every arc has reverse. Undirected build must yield True."
        ),
        steps=[
            "Separate builders: directed (single append) vs undirected",
            "Build undirected from edge streams",
            "Scan arcs for reverse membership",
            "Emit is_symmetric (True under undirected dual-write)",
        ],
        input_kind="lists",
        demo=demo_undirected_is_symmetric,
        trace_fn=trace_undirected_is_symmetric,
    ),
    Case(
        id="cat-madp-b1-implicit-neighbor-rule-api",
        band="B1",
        kind="pattern",
        category_id="graph-struct",
        meta_ids=list(_META_ADT),
        title="Implicit neighbor rule API",
        problem=(
            "Grid neighbors via rule (4-orthogonal) without storing edges. "
            "Input [r,c,m,n]; emit in-bounds degree."
        ),
        steps=[
            "Vertex = (r, c) in m×n",
            "Candidate steps: unit orthogonal",
            "Filter in-bounds",
            "Emit degree = |neighbors| (corner 2, edge 3, interior 4)",
        ],
        input_kind="array_only",
        demo=demo_neighbors4_degree,
        trace_fn=trace_neighbors4_degree,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-graph-struct",
    band="B1",
    category_id="graph-struct",
    title="Graph structure",
    case_ids=[c.id for c in CASES],
    summary=(
        "Graph as data: undirected adj-list dual-write, matrix has_edge Θ(1), "
        "edge-list materialize, directed symmetry pin, implicit 4-neighbor rule."
    ),
)
