"""Matrix-as-grid B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/matrix-as-grid/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers / grid ADT
# ---------------------------------------------------------------------------

DIRS4 = ((-1, 0), (1, 0), (0, -1), (0, 1))  # U D L R
DIRS8 = (
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1),
    (-1, -1),
    (-1, 1),
    (1, -1),
    (1, 1),
)


def in_bounds(r: int, c: int, m: int, n: int) -> bool:
    """Pure bounds check; empty m=0 or n=0 → always False."""
    return 0 <= r < m and 0 <= c < n


class Grid:
    """Rectangular m×n grid with explicit in-bounds get/set."""

    def __init__(self, cells: list[list[int]]) -> None:
        if not cells:
            self.m, self.n = 0, 0
            self.cells: list[list[int]] = []
            return
        self.m = len(cells)
        self.n = len(cells[0])
        for row in cells:
            if len(row) != self.n:
                raise ValueError("precondition: rectangular rows")
        self.cells = [list(row) for row in cells]

    def in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.m and 0 <= c < self.n

    def get(self, r: int, c: int) -> int:
        if not self.in_bounds(r, c):
            raise IndexError("get out of bounds")
        return self.cells[r][c]

    def set(self, r: int, c: int, v: int) -> None:
        if not self.in_bounds(r, c):
            raise IndexError("set out of bounds")
        self.cells[r][c] = v

    def area(self) -> int:
        return self.m * self.n


def in_bounds_get_set(grid: list[list[int]]) -> int:
    """CLI surface (matrix): set (0,0) then return that cell; empty → area 0."""
    g = Grid(grid)
    if g.m == 0 or g.n == 0:
        return g.area()
    g.set(0, 0, 99)
    return g.get(0, 0)


def neighbors4(r: int, c: int, m: int, n: int) -> list[list[int]]:
    """Orthogonal neighbors still on the board (nested lists for assertability)."""
    out: list[list[int]] = []
    for dr, dc in DIRS4:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc, m, n):
            out.append([nr, nc])
    return out


def neighbor4_count(a: list[int]) -> int:
    """CLI surface (array_only): encode [r, c, m, n] → in-bounds 4-neigh count."""
    if len(a) != 4:
        raise ValueError("precondition: [r, c, m, n]")
    r, c, m, n = a[0], a[1], a[2], a[3]
    return len(neighbors4(r, c, m, n))


def to_flat(r: int, c: int, n: int) -> int:
    """Row-major index; n = column count (stride)."""
    return r * n + c


def to_rc(i: int, n: int) -> list[int]:
    """Inverse of row-major flat index → [r, c]."""
    return [i // n, i % n]


def pack(grid: list[list[int]]) -> list[int]:
    """Flatten rectangular grid into a 1D list (array substrate)."""
    if not grid:
        return []
    m, n = len(grid), len(grid[0])
    if n == 0:
        return []
    out = [0] * (m * n)
    for r in range(m):
        if len(grid[r]) != n:
            raise ValueError("precondition: rectangular rows")
        for c in range(n):
            out[to_flat(r, c, n)] = grid[r][c]
    return out


def shape_of(cells: list[list[int]]) -> list[int]:
    """Return [m, n]. Empty list → [0, 0]. Zero-width rows → [m, 0]."""
    if not cells:
        return [0, 0]
    m = len(cells)
    n = len(cells[0])
    for row in cells:
        if len(row) != n:
            raise ValueError("precondition: rectangular")
    return [m, n]


def is_empty_shape(m: int, n: int) -> bool:
    return m == 0 or n == 0


def area(m: int, n: int) -> int:
    return m * n


def empty_shape_area(grid: list[list[int]]) -> int:
    """CLI surface (matrix): m*n area; empty m=0 or n=0 → 0."""
    mn = shape_of(grid)
    return area(mn[0], mn[1])


def neighbors(
    r: int, c: int, m: int, n: int, dirs: tuple[tuple[int, int], ...]
) -> list[list[int]]:
    out: list[list[int]] = []
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc, m, n):
            out.append([nr, nc])
    return out


def geometry_deg4_deg8(a: list[int]) -> list[int]:
    """CLI surface (array_only): [r, c, m, n] → [len4, len8]."""
    if len(a) != 4:
        raise ValueError("precondition: [r, c, m, n]")
    r, c, m, n = a[0], a[1], a[2], a[3]
    n4 = neighbors(r, c, m, n, DIRS4)
    n8 = neighbors(r, c, m, n, DIRS8)
    return [len(n4), len(n8)]


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def _copy_grid(grid: list[list[int]]) -> list[list[int]]:
    return [list(row) for row in grid]


def trace_in_bounds_get_set(
    grid: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    buf = _copy_grid(grid)
    step = 0
    if not buf:
        events.append(
            TraceEvent(
                step, {"m": 0, "n": 0, "area": 0, "cell00": None}, "empty → area 0"
            )
        )
        return 0, events
    m = len(buf)
    n = len(buf[0])
    events.append(
        TraceEvent(
            step,
            {"m": m, "n": n, "cell00": buf[0][0] if n else None},
            "shape fixed",
        )
    )
    if m == 0 or n == 0:
        step += 1
        events.append(
            TraceEvent(
                step, {"m": m, "n": n, "area": 0, "cell00": None}, "empty shape → area 0"
            )
        )
        return 0, events
    # gate in_bounds(0,0)
    ok = 0 <= 0 < m and 0 <= 0 < n
    step += 1
    events.append(
        TraceEvent(
            step,
            {"r": 0, "c": 0, "in_bounds": ok, "before": buf[0][0]},
            "pre set gate",
        )
    )
    buf[0][0] = 99
    step += 1
    events.append(
        TraceEvent(
            step,
            {"r": 0, "c": 0, "after": buf[0][0], "grid": _copy_grid(buf)},
            "set (0,0)=99 · get",
        )
    )
    return buf[0][0], events


def trace_neighbor4_count(a: list[int]) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if len(a) != 4:
        raise ValueError("precondition: [r, c, m, n]")
    r, c, m, n = a[0], a[1], a[2], a[3]
    step = 0
    events.append(
        TraceEvent(
            step, {"r": r, "c": c, "m": m, "n": n, "count": 0, "seen": []}, "init"
        )
    )
    seen: list[list[int]] = []
    for dr, dc in DIRS4:
        nr, nc = r + dr, c + dc
        ok = in_bounds(nr, nc, m, n)
        step += 1
        if ok:
            seen.append([nr, nc])
            note = "keep in-bounds"
        else:
            note = "drop OOB"
        events.append(
            TraceEvent(
                step,
                {
                    "r": r,
                    "c": c,
                    "cand": [nr, nc],
                    "in_bounds": ok,
                    "count": len(seen),
                    "seen": [list(p) for p in seen],
                },
                note,
            )
        )
    return len(seen), events


def trace_pack(grid: list[list[int]]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    if not grid:
        events.append(TraceEvent(step, {"m": 0, "n": 0, "out": []}, "empty → []"))
        return [], events
    m, n = len(grid), len(grid[0])
    if n == 0:
        events.append(
            TraceEvent(step, {"m": m, "n": 0, "out": []}, "zero-width → []")
        )
        return [], events
    out = [0] * (m * n)
    events.append(
        TraceEvent(
            step, {"m": m, "n": n, "out": list(out)}, "alloc flat m*n"
        )
    )
    for r in range(m):
        if len(grid[r]) != n:
            raise ValueError("precondition: rectangular rows")
        for c in range(n):
            i = to_flat(r, c, n)
            out[i] = grid[r][c]
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "r": r,
                        "c": c,
                        "flat": i,
                        "val": grid[r][c],
                        "out": list(out),
                    },
                    "write row-major",
                )
            )
    return out, events


def trace_empty_shape_area(
    grid: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    if not grid:
        events.append(
            TraceEvent(
                step,
                {"m": 0, "n": 0, "is_empty": True, "area": 0},
                "no rows → (0,0)",
            )
        )
        return 0, events
    m = len(grid)
    n = len(grid[0])
    for row in grid:
        if len(row) != n:
            raise ValueError("precondition: rectangular")
    empty = m == 0 or n == 0
    ar = m * n
    events.append(
        TraceEvent(
            step,
            {"m": m, "n": n, "is_empty": empty, "area": ar},
            "shape · empty iff m=0 or n=0",
        )
    )
    return ar, events


def trace_geometry_deg4_deg8(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    if len(a) != 4:
        raise ValueError("precondition: [r, c, m, n]")
    r, c, m, n = a[0], a[1], a[2], a[3]
    step = 0
    events.append(
        TraceEvent(
            step,
            {"r": r, "c": c, "m": m, "n": n, "n4": [], "n8": []},
            "pin geometry at cell",
        )
    )
    n4: list[list[int]] = []
    for dr, dc in DIRS4:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc, m, n):
            n4.append([nr, nc])
    step += 1
    events.append(
        TraceEvent(
            step,
            {"deg4": len(n4), "n4": [list(p) for p in n4]},
            "4-neigh (rook)",
        )
    )
    n8: list[list[int]] = []
    for dr, dc in DIRS8:
        nr, nc = r + dr, c + dc
        if in_bounds(nr, nc, m, n):
            n8.append([nr, nc])
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "deg4": len(n4),
                "deg8": len(n8),
                "n8": [list(p) for p in n8],
                "result": [len(n4), len(n8)],
            },
            "8-neigh (king) · compare degrees",
        )
    )
    return [len(n4), len(n8)], events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_in_bounds_get_set() -> int:
    g = Grid([[1, 2, 3], [4, 5, 6]])
    assert g.m == 2 and g.n == 3
    assert g.in_bounds(0, 0) and g.in_bounds(1, 2)
    assert not g.in_bounds(-1, 0) and not g.in_bounds(0, 3) and not g.in_bounds(2, 0)
    assert g.get(0, 1) == 2
    g.set(1, 1, 99)
    assert g.get(1, 1) == 99
    try:
        g.get(2, 0)
        assert False, "OOB get must refuse"
    except IndexError:
        pass
    try:
        g.set(0, -1, 0)
        assert False, "OOB set must refuse"
    except IndexError:
        pass
    result = in_bounds_get_set([[1, 2, 3], [4, 5, 6]])
    assert result == 99
    assert in_bounds_get_set([]) == 0
    tr, events = trace_in_bounds_get_set([[1, 2], [3, 4]])
    assert tr == 99 and events
    return result


def demo_four_neighbor_generator() -> int:
    m, n = 3, 4
    # corner
    assert {tuple(p) for p in neighbors4(0, 0, m, n)} == {(0, 1), (1, 0)}
    # edge
    assert {tuple(p) for p in neighbors4(0, 1, m, n)} == {
        (0, 0),
        (0, 2),
        (1, 1),
    }
    # interior
    assert len(neighbors4(1, 1, m, n)) == 4
    assert neighbors4(0, 0, 1, 1) == []
    result = neighbor4_count([1, 1, 3, 4])
    assert result == 4
    assert neighbor4_count([0, 0, 3, 4]) == 2
    assert neighbor4_count([0, 0, 1, 1]) == 0
    tr, events = trace_neighbor4_count([1, 1, 3, 4])
    assert tr == result and events
    return result


def demo_row_major_flat_index() -> list[int]:
    n = 3
    assert to_flat(0, 0, n) == 0
    assert to_flat(0, 2, n) == 2
    assert to_flat(1, 0, n) == 3
    assert to_flat(1, 2, n) == 5
    assert to_rc(5, n) == [1, 2]
    assert to_rc(0, n) == [0, 0]
    m = 2
    for r in range(m):
        for c in range(n):
            i = to_flat(r, c, n)
            assert to_rc(i, n) == [r, c]
    grid = [[1, 2, 3], [4, 5, 6]]
    result = pack(grid)
    assert result == [1, 2, 3, 4, 5, 6]
    assert pack([]) == []
    tr, events = trace_pack(grid)
    assert tr == result and events
    return result


def demo_empty_shape_m0_or_n0() -> int:
    assert shape_of([]) == [0, 0]
    assert is_empty_shape(0, 0) and area(0, 0) == 0
    assert shape_of([[], [], []]) == [3, 0]
    assert is_empty_shape(3, 0) and area(3, 0) == 0
    assert shape_of([[1], [2]]) == [2, 1]
    assert not is_empty_shape(2, 1)
    result = empty_shape_area([])
    assert result == 0
    assert empty_shape_area([[], []]) == 0
    assert empty_shape_area([[7, 8]]) == 2
    tr, events = trace_empty_shape_area([[], [], []])
    assert tr == 0 and events
    return result


def demo_four_vs_eight_geometry_pin() -> list[int]:
    m, n = 3, 3
    r, c = 1, 1
    n4 = {tuple(p) for p in neighbors(r, c, m, n, DIRS4)}
    n8 = {tuple(p) for p in neighbors(r, c, m, n, DIRS8)}
    assert n4 == {(0, 1), (2, 1), (1, 0), (1, 2)}
    assert len(n4) == 4 and len(n8) == 8
    assert n4.issubset(n8)
    diags = n8 - n4
    assert diags == {(0, 0), (0, 2), (2, 0), (2, 2)}
    c4 = {tuple(p) for p in neighbors(0, 0, m, n, DIRS4)}
    c8 = {tuple(p) for p in neighbors(0, 0, m, n, DIRS8)}
    assert c4 == {(0, 1), (1, 0)}
    assert c8 == {(0, 1), (1, 0), (1, 1)}
    assert c4.issubset(c8) and len(c8) == 3
    result = geometry_deg4_deg8([1, 1, 3, 3])
    assert result == [4, 8]
    assert geometry_deg4_deg8([0, 0, 3, 3]) == [2, 3]
    tr, events = trace_geometry_deg4_deg8([1, 1, 3, 3])
    assert tr == result and events
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-in-bounds-get-set",
        band="B1",
        kind="pattern",
        category_id="matrix-as-grid",
        meta_ids=list(_META),
        title="In-bounds get/set",
        problem=(
            "Grid holds m×n cells. in_bounds(r,c) is pure. get/set refuse "
            "out-of-bounds before indexing. Post: set then get returns the "
            "written value. Empty shape → area 0."
        ),
        steps=[
            "Fix shape (m, n) from rectangular rows",
            "in_bounds ⇔ 0 ≤ r < m ∧ 0 ≤ c < n",
            "get/set gate on in_bounds; then cells[r][c]",
            "CLI: set (0,0)=99 then return get(0,0); empty → area 0",
            "Assert round-trip and OOB raises",
        ],
        input_kind="matrix",
        demo=demo_in_bounds_get_set,
        trace_fn=trace_in_bounds_get_set,
    ),
    Case(
        id="cat-madp-b1-four-neighbor-generator",
        band="B1",
        kind="pattern",
        category_id="matrix-as-grid",
        meta_ids=list(_META),
        title="Four-neighbor generator",
        problem=(
            "Four cardinal deltas; emit only in-bounds neighbors. Grid is an "
            "implicit graph: vertices are cells; edges are orthogonal "
            "adjacencies. Degree ≤ 4. CLI encodes [r,c,m,n] → neighbor count."
        ),
        steps=[
            "DIRS4 = (−1,0),(1,0),(0,−1),(0,1)",
            "For each delta, candidate = (r+dr, c+dc)",
            "Keep iff in_bounds",
            "Corner degree 2; edge 3; interior 4",
            "Return count of kept neighbors",
        ],
        input_kind="array_only",
        demo=demo_four_neighbor_generator,
        trace_fn=trace_neighbor4_count,
    ),
    Case(
        id="cat-madp-b1-row-major-flat-index",
        band="B1",
        kind="pattern",
        category_id="matrix-as-grid",
        meta_ids=list(_META),
        title="Row-major flat index",
        problem=(
            "Row-major map flat(r,c) = r*n + c with inverse r,c = divmod(i, n). "
            "Bijection between in-bounds cells and 0..m*n−1. Pack grid to 1D list."
        ),
        steps=[
            "Fix n = cols as stride",
            "to_flat(r,c) = r*n + c (pre: in bounds)",
            "to_rc(i) = (i // n, i % n)",
            "Round-trip all cells; scan flat length m*n",
            "pack: write each cell at flat index",
        ],
        input_kind="matrix",
        demo=demo_row_major_flat_index,
        trace_fn=trace_pack,
    ),
    Case(
        id="cat-madp-b1-empty-shape-m0-or-n0",
        band="B1",
        kind="pattern",
        category_id="matrix-as-grid",
        meta_ids=list(_META),
        title="Empty shape m0 or n0",
        problem=(
            "Shape with m=0 or n=0 is the empty grid. Cell ops refuse; area = "
            "m*n == 0. Empty is a declared domain edge, not an afterthought."
        ),
        steps=[
            "Normalize: cells==[] → (0,0); else m=len, n=len(row0)",
            "If m==0 or n==0: mark empty; no legal (r,c)",
            "area = m*n",
            "CLI returns area (0 for empty shapes)",
            "Assert get refuses on empty domain",
        ],
        input_kind="matrix",
        demo=demo_empty_shape_m0_or_n0,
        trace_fn=trace_empty_shape_area,
    ),
    Case(
        id="cat-madp-b1-four-vs-eight-geometry-pin",
        band="B1",
        kind="pattern",
        category_id="matrix-as-grid",
        meta_ids=list(_META),
        title="Four vs eight geometry pin",
        problem=(
            "Pin geometry before search. 4-neigh = rook one step; 8-neigh = king "
            "one step. Same cells, different edge sets. CLI: [r,c,m,n] → "
            "[deg4, deg8]."
        ),
        steps=[
            "DIRS4 cardinal; DIRS8 cardinal + diagonals",
            "Filter both through in_bounds",
            "Interior: deg4=4, deg8=8",
            "Assert 4-set ⊂ 8-set; diagonals only in 8",
            "Return [len4, len8]",
        ],
        input_kind="array_only",
        demo=demo_four_vs_eight_geometry_pin,
        trace_fn=trace_geometry_deg4_deg8,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-matrix-as-grid",
    band="B1",
    category_id="matrix-as-grid",
    title="Matrix as Grid",
    case_ids=[c.id for c in CASES],
    summary=(
        "2D random-access grid ADT: shape m×n, in-bounds get/set, empty m=0|n=0, "
        "row-major flat index, four- vs eight-neighbor geometry pin. "
        "Pure-Python process demos only."
    ),
)
