"""Union-find-struct B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/union-find-struct/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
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
    """Dense 0..max; also equals |unique verts| when labels are 0..n-1 dense."""
    if not edges:
        return 0
    verts: set[int] = set()
    m = 0
    for u, v in edges:
        verts.add(u)
        verts.add(v)
        if u > m:
            m = u
        if v > m:
            m = v
    # prefer max+1 for dense 0-based universe (isolates not in edges absent)
    return m + 1


def chain_depth(parent: list[int], x: int) -> int:
    """Edges from x to root under current parent[] (no compression)."""
    d = 0
    while parent[x] != x:
        x = parent[x]
        d += 1
    return d


# ---------------------------------------------------------------------------
# DSU variants
# ---------------------------------------------------------------------------


class NaiveDSU:
    """make-set for 0..n-1; find walks without compression."""

    def __init__(self, n: int) -> None:
        self.parent = [i for i in range(n)]

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            x = self.parent[x]
        return x

    def same(self, a: int, b: int) -> bool:
        return self.find(a) == self.find(b)


class DSUBySize:
    """Union-by-size; find walks without compression (isolate the link)."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        return True


class DSUCompress:
    """Parent forest with path-compressing find; no rank/size."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]


class DSU:
    """Full small DSU: size link + compress + components + same-set no-op."""

    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x: int) -> int:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True


# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def make_set_find_root(n: int) -> int:
    """Init n singletons; return find(n-1) which equals n-1.

    Pre:  n >= 1 (scalar_n). Empty universe rejected as 0 → treat as no root.
    Post: result == n-1 for n >= 1; 0 when n <= 0.
    """
    if n <= 0:
        return 0
    dsu = NaiveDSU(n)
    return dsu.find(n - 1)


def union_by_size_root0(streams: list[list[int]]) -> int:
    """Union edges by size; return size of the component containing 0."""
    edges = _edge_pairs(streams)
    n = max(_n_from_edges(edges), 1)
    dsu = DSUBySize(n)
    for u, v in edges:
        dsu.union(u, v)
    r = dsu.find(0)
    return dsu.size[r]


def path_compression_depth_after(n: int) -> int:
    """Force chain 0→1→…→n-1; find(0) compresses; return depth of 0 after.

    Post: 0 if n <= 1; else 1 (direct link to root after compression).
    """
    if n <= 0:
        return 0
    dsu = DSUCompress(n)
    for i in range(n - 1):
        dsu.parent[i] = i + 1
    if n == 1:
        return 0
    dsu.find(0)
    return chain_depth(dsu.parent, 0)


def same_set_union_noop(streams: list[list[int]]) -> bool:
    """Process edge unions; return result of a same-set union (False).

    After merging all edges, re-union first edge (or self-union) → False.
    """
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        dsu = DSU(1)
        return dsu.union(0, 0)
    dsu = DSU(n)
    for u, v in edges:
        dsu.union(u, v)
    if edges:
        u, v = edges[0]
        return dsu.union(u, v)
    return dsu.union(0, 0)


def component_count_after_merge(streams: list[list[int]]) -> int:
    """CC count after treating edges as undirected unions.

    n = max(vertex)+1 (= unique count when dense 0..n-1). Empty → 0.
    """
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n == 0:
        return 0
    dsu = DSU(n)
    for u, v in edges:
        dsu.union(u, v)
    return dsu.components


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_make_set_find_root(n: int) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    if n <= 0:
        events.append(TraceEvent(step, {"phase": "emit", "root": 0}, "n<=0 → 0"))
        return 0, events
    parent = [i for i in range(n)]
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "parent": list(parent)},
            "make-set: parent[i]=i",
        )
    )
    x = n - 1
    while parent[x] != x:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "progress", "x": x, "parent_x": parent[x]},
                "naïve climb",
            )
        )
        x = parent[x]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "find": x, "target": n - 1},
            "find(n-1) == n-1",
        )
    )
    return x, events


def trace_union_by_size_root0(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = max(_n_from_edges(edges), 1)
    dsu = DSUBySize(n)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "size": list(dsu.size)},
            "singletons size=1",
        )
    )
    for u, v in edges:
        ra, rb = dsu.find(u), dsu.find(v)
        merged = dsu.union(u, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "edge": [u, v],
                    "ra": ra,
                    "rb": rb,
                    "merged": merged,
                    "size": list(dsu.size),
                    "parent": list(dsu.parent),
                },
                "union-by-size" if merged else "same-set skip",
            )
        )
    r = dsu.find(0)
    sz = dsu.size[r]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "root0": r, "size": sz},
            "emit size of component 0",
        )
    )
    return sz, events


def trace_path_compression_depth_after(
    n: int,
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    if n <= 0:
        events.append(TraceEvent(step, {"phase": "emit", "depth": 0}, "n<=0"))
        return 0, events
    dsu = DSUCompress(n)
    for i in range(n - 1):
        dsu.parent[i] = i + 1
    before = chain_depth(list(dsu.parent), 0) if n > 1 else 0
    events.append(
        TraceEvent(
            step,
            {
                "phase": "state",
                "parent": list(dsu.parent),
                "depth_before": before,
            },
            "force spine 0→1→…→n-1",
        )
    )
    if n == 1:
        step += 1
        events.append(TraceEvent(step, {"phase": "emit", "depth": 0}, "single node"))
        return 0, events
    root = dsu.find(0)
    after = chain_depth(dsu.parent, 0)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "emit",
                "root": root,
                "parent": list(dsu.parent),
                "depth_after": after,
            },
            "compress find(0) → depth 1",
        )
    )
    return after, events


def trace_same_set_union_noop(
    streams: list[list[int]],
) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        dsu = DSU(1)
        result = dsu.union(0, 0)
        events.append(
            TraceEvent(step, {"phase": "emit", "merged": result}, "self-union no-op")
        )
        return result, events
    dsu = DSU(n)
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "components": dsu.components},
            "init components=n",
        )
    )
    for u, v in edges:
        merged = dsu.union(u, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "edge": [u, v],
                    "merged": merged,
                    "components": dsu.components,
                },
                "merge" if merged else "redundant",
            )
        )
    if edges:
        u, v = edges[0]
    else:
        u, v = 0, 0
    parent_snap = list(dsu.parent)
    size_snap = list(dsu.size)
    comp_snap = dsu.components
    result = dsu.union(u, v)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "emit",
                "retry": [u, v],
                "merged": result,
                "parent_unchanged": dsu.parent == parent_snap,
                "size_unchanged": dsu.size == size_snap,
                "components": dsu.components,
                "components_unchanged": dsu.components == comp_snap,
            },
            "same-set union → False",
        )
    )
    return result, events


def trace_component_count_after_merge(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    step = 0
    if n == 0:
        events.append(TraceEvent(step, {"phase": "emit", "components": 0}, "empty"))
        return 0, events
    dsu = DSU(n)
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "n": n, "components": dsu.components},
            "components = n",
        )
    )
    for u, v in edges:
        before = dsu.components
        merged = dsu.union(u, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "edge": [u, v],
                    "merged": merged,
                    "components_before": before,
                    "components": dsu.components,
                },
                "count-1 on merge" if merged else "count stable",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "components": dsu.components},
            "emit CC count",
        )
    )
    return dsu.components, events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_make_set_find_root() -> int:
    result = make_set_find_root(5)
    assert result == 4
    dsu = NaiveDSU(5)
    for i in range(5):
        assert dsu.find(i) == i and dsu.parent[i] == i
    dsu.parent[0] = 1
    assert dsu.find(0) == 1 and dsu.parent[0] == 1  # no compression
    assert make_set_find_root(1) == 0
    return result


def demo_union_by_size_root0() -> int:
    # edges 0-1, 2-3, 0-2 → component of 0 has size 4
    result = union_by_size_root0([[0, 1], [2, 3], [0, 2]])
    assert result == 4
    dsu = DSUBySize(6)
    assert dsu.union(0, 1)
    assert dsu.union(2, 3)
    assert dsu.union(0, 2)
    root = dsu.find(0)
    assert dsu.size[root] == 4
    assert dsu.union(4, 0)
    assert dsu.size[dsu.find(0)] == 5
    assert union_by_size_root0([]) == 1  # singleton 0
    return result


def demo_path_compression_depth_after() -> int:
    result = path_compression_depth_after(5)
    assert result == 1
    dsu = DSUCompress(5)
    for i in range(4):
        dsu.parent[i] = i + 1
    assert chain_depth(list(dsu.parent), 0) == 4
    assert dsu.find(0) == 4
    assert dsu.parent[0] == 4
    assert dsu.parent[1] == 4
    assert dsu.parent[2] == 4
    assert dsu.parent[3] == 4
    assert chain_depth(list(dsu.parent), 0) == 1
    assert path_compression_depth_after(1) == 0
    return result


def demo_same_set_union_noop() -> bool:
    # path 0-1-2 then re-union 0-1 → False
    result = same_set_union_noop([[0, 1], [1, 2]])
    assert result is False
    dsu = DSU(4)
    assert dsu.union(0, 1) is True
    assert dsu.union(1, 2) is True
    assert dsu.components == 2
    parent_snap = list(dsu.parent)
    size_snap = list(dsu.size)
    assert dsu.union(0, 2) is False
    assert dsu.parent == parent_snap and dsu.size == size_snap
    assert dsu.union(3, 3) is False
    return result


def demo_component_count_after_merge() -> int:
    # 5 nodes; {0,1,2} and {3,4} → 2
    result = component_count_after_merge([[0, 1], [1, 2], [2, 0], [3, 4]])
    assert result == 2
    assert component_count_after_merge([]) == 0
    assert component_count_after_merge([[0, 1], [1, 2], [2, 3]]) == 1
    dsu = DSU(3)
    assert dsu.components == 3
    assert dsu.union(0, 1) and dsu.components == 2
    assert dsu.union(1, 0) is False and dsu.components == 2
    assert dsu.union(1, 2) and dsu.components == 1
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
_META_COMPRESS = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-resource-model",
    "note-madp-meta-problem-contract",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-make-set-find-naive",
        band="B1",
        kind="pattern",
        category_id="union-find-struct",
        meta_ids=list(_META_ADT_INV),
        title="Make-set find naïve",
        problem=(
            "Universe 0..n-1 starts as n singletons. Naïve find walks parent "
            "without compression. Emit find(n-1) which equals n-1."
        ),
        steps=[
            "parent[i]=i for all i (make-set)",
            "find(x): while parent[x]≠x climb",
            "Assert every id is its own root after init",
            "Emit find(n-1)",
        ],
        input_kind="scalar_n",
        demo=demo_make_set_find_root,
        trace_fn=trace_make_set_find_root,
    ),
    Case(
        id="cat-madp-b1-union-by-size-link",
        band="B1",
        kind="pattern",
        category_id="union-find-struct",
        meta_ids=list(_META_ADT_INV),
        title="Union-by-size link",
        problem=(
            "Union finds roots; attach smaller tree under larger and add sizes. "
            "Emit size of the component containing 0 after edge unions."
        ),
        steps=[
            "size[i]=1 for singletons",
            "ra, rb = find(a), find(b); same → no-op",
            "If size[ra] < size[rb]: swap so ra is heavier",
            "parent[rb]=ra; size[ra]+=size[rb]; emit size[find(0)]",
        ],
        input_kind="lists",
        demo=demo_union_by_size_root0,
        trace_fn=trace_union_by_size_root0,
    ),
    Case(
        id="cat-madp-b1-path-compression-find",
        band="B1",
        kind="pattern",
        category_id="union-find-struct",
        meta_ids=list(_META_COMPRESS),
        title="Path-compression find",
        problem=(
            "Force a parent spine 0→1→…→n-1; find(0) rewrites parents to the "
            "root. Emit chain depth of 0 after compression (1 when n>1)."
        ),
        steps=[
            "Build deliberate chain parent[i]=i+1",
            "find(leaf) with path compression",
            "Assert intermediate parents point at root",
            "Emit depth after find",
        ],
        input_kind="scalar_n",
        demo=demo_path_compression_depth_after,
        trace_fn=trace_path_compression_depth_after,
    ),
    Case(
        id="cat-madp-b1-same-set-union-noop",
        band="B1",
        kind="pattern",
        category_id="union-find-struct",
        meta_ids=list(_META_ADT),
        title="Same-set union no-op",
        problem=(
            "If find(a)==find(b), union returns False and leaves parent/size/"
            "components unchanged. Emit that False after processing edges."
        ),
        steps=[
            "Merge all edge pairs",
            "Snapshot parent, size, components",
            "Re-union first edge (already connected)",
            "Emit False; snapshots equal",
        ],
        input_kind="lists",
        demo=demo_same_set_union_noop,
        trace_fn=trace_same_set_union_noop,
    ),
    Case(
        id="cat-madp-b1-component-count-after-merge",
        band="B1",
        kind="pattern",
        category_id="union-find-struct",
        meta_ids=list(_META_ADT_INV),
        title="Component count after merge",
        problem=(
            "components starts at n; each true union decrements by 1. "
            "Treat edge streams as undirected unions; emit final CC count."
        ),
        steps=[
            "components = n after make-set",
            "For each edge: union (decrement only on real merge)",
            "Redundant edges leave count unchanged",
            "Emit components",
        ],
        input_kind="lists",
        demo=demo_component_count_after_merge,
        trace_fn=trace_component_count_after_merge,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-union-find-struct",
    band="B1",
    category_id="union-find-struct",
    title="Union-find structure",
    case_ids=[c.id for c in CASES],
    summary=(
        "DSU partition ADT: naïve make-set/find, union-by-size, path "
        "compression, same-set no-op, component count after merges."
    ),
)
