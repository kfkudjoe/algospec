"""Matrix B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/matrix/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def spiral_order(grid: list[list[int]]) -> list[int]:
    """Contracting layer bounds R→D→L→U; empty shape → []."""
    if not grid or not grid[0]:
        return []
    top, bot = 0, len(grid) - 1
    left, right = 0, len(grid[0]) - 1
    out: list[int] = []
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            out.append(grid[top][c])
        top += 1
        for r in range(top, bot + 1):
            out.append(grid[r][right])
        right -= 1
        if top <= bot:
            for c in range(right, left - 1, -1):
                out.append(grid[bot][c])
            bot -= 1
        if left <= right:
            for r in range(bot, top - 1, -1):
                out.append(grid[r][left])
            left += 1
    return out


def rotate_90_cw(grid: list[list[int]]) -> list[list[int]]:
    """Square matrix: transpose then reverse each row. Mutates grid."""
    n = len(grid)
    for r in range(n):
        if len(grid[r]) != n:
            raise ValueError("square required")
    for r in range(n):
        for c in range(r + 1, n):
            grid[r][c], grid[c][r] = grid[c][r], grid[r][c]
    for r in range(n):
        grid[r].reverse()
    return grid


def rotate_90_cw_rings(grid: list[list[int]]) -> list[list[int]]:
    """In-place square rotate via four-swap on each layer ring."""
    n = len(grid)
    for layer in range(n // 2):
        first = layer
        last = n - 1 - layer
        for i in range(first, last):
            offset = i - first
            top = grid[first][i]
            # left -> top
            grid[first][i] = grid[last - offset][first]
            # bottom -> left
            grid[last - offset][first] = grid[last][last - offset]
            # right -> bottom
            grid[last][last - offset] = grid[i][last]
            # top -> right
            grid[i][last] = top
    return grid


def set_zeros(grid: list[list[int]]) -> list[list[int]]:
    """If cell is 0, zero its row and col. O(1) extra via first row/col markers."""
    if not grid or not grid[0]:
        return grid
    m, n = len(grid), len(grid[0])
    first_row_zero = any(grid[0][c] == 0 for c in range(n))
    first_col_zero = any(grid[r][0] == 0 for r in range(m))
    for r in range(1, m):
        for c in range(1, n):
            if grid[r][c] == 0:
                grid[r][0] = 0
                grid[0][c] = 0
    for r in range(1, m):
        for c in range(1, n):
            if grid[r][0] == 0 or grid[0][c] == 0:
                grid[r][c] = 0
    if first_row_zero:
        for c in range(n):
            grid[0][c] = 0
    if first_col_zero:
        for r in range(m):
            grid[r][0] = 0
    return grid


def stair_search(grid: list[list[int]], target: int) -> list[int]:
    """Rows/cols nondecreasing; start top-right. Return [r, c] or [-1, -1]."""
    if not grid or not grid[0]:
        return [-1, -1]
    m, n = len(grid), len(grid[0])
    r, c = 0, n - 1
    while r < m and c >= 0:
        v = grid[r][c]
        if v == target:
            return [r, c]
        if v > target:
            c -= 1
        else:
            r += 1
    return [-1, -1]


# ---------------------------------------------------------------------------
# Trace steppers (copy-on-mutate; result must match solvers)
# ---------------------------------------------------------------------------


def _copy_grid(grid: list[list[int]]) -> list[list[int]]:
    return [list(row) for row in grid]


def trace_spiral_order(
    grid: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not grid or not grid[0]:
        events.append(
            TraceEvent(0, {"top": None, "bot": None, "left": None, "right": None, "out": []}, "empty → []")
        )
        return [], events
    top, bot = 0, len(grid) - 1
    left, right = 0, len(grid[0]) - 1
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"top": top, "bot": bot, "left": left, "right": right, "out": []},
            "init bounds",
        )
    )
    while top <= bot and left <= right:
        for c in range(left, right + 1):
            out.append(grid[top][c])
        top += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "top": top,
                    "bot": bot,
                    "left": left,
                    "right": right,
                    "out": list(out),
                    "leg": "right",
                },
                "walk top → contract top",
            )
        )
        for r in range(top, bot + 1):
            out.append(grid[r][right])
        right -= 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "top": top,
                    "bot": bot,
                    "left": left,
                    "right": right,
                    "out": list(out),
                    "leg": "down",
                },
                "walk right → contract right",
            )
        )
        if top <= bot:
            for c in range(right, left - 1, -1):
                out.append(grid[bot][c])
            bot -= 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "top": top,
                        "bot": bot,
                        "left": left,
                        "right": right,
                        "out": list(out),
                        "leg": "left",
                    },
                    "walk bottom → contract bot",
                )
            )
        if left <= right:
            for r in range(bot, top - 1, -1):
                out.append(grid[r][left])
            left += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "top": top,
                        "bot": bot,
                        "left": left,
                        "right": right,
                        "out": list(out),
                        "leg": "up",
                    },
                    "walk left → contract left",
                )
            )
    return out, events


def trace_rotate_90_cw(
    grid: list[list[int]],
) -> tuple[list[list[int]], list[TraceEvent]]:
    buf = _copy_grid(grid)
    events: list[TraceEvent] = []
    n = len(buf)
    step = 0
    events.append(
        TraceEvent(step, {"grid": _copy_grid(buf), "phase": "init"}, "init")
    )
    for r in range(n):
        if len(buf[r]) != n:
            raise ValueError("square required")
    for r in range(n):
        for c in range(r + 1, n):
            buf[r][c], buf[c][r] = buf[c][r], buf[r][c]
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"r": r, "c": c, "grid": _copy_grid(buf), "phase": "transpose"},
                    "swap diagonal",
                )
            )
    for r in range(n):
        buf[r].reverse()
        step += 1
        events.append(
            TraceEvent(
                step,
                {"r": r, "grid": _copy_grid(buf), "phase": "reflect"},
                "reverse row",
            )
        )
    return buf, events


def trace_rotate_90_cw_rings(
    grid: list[list[int]],
) -> tuple[list[list[int]], list[TraceEvent]]:
    buf = _copy_grid(grid)
    events: list[TraceEvent] = []
    n = len(buf)
    step = 0
    events.append(
        TraceEvent(step, {"grid": _copy_grid(buf), "layer": None, "i": None}, "init")
    )
    for layer in range(n // 2):
        first = layer
        last = n - 1 - layer
        for i in range(first, last):
            offset = i - first
            top = buf[first][i]
            buf[first][i] = buf[last - offset][first]
            buf[last - offset][first] = buf[last][last - offset]
            buf[last][last - offset] = buf[i][last]
            buf[i][last] = top
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "layer": layer,
                        "i": i,
                        "offset": offset,
                        "grid": _copy_grid(buf),
                    },
                    "four-swap",
                )
            )
    return buf, events


def trace_set_zeros(
    grid: list[list[int]],
) -> tuple[list[list[int]], list[TraceEvent]]:
    buf = _copy_grid(grid)
    events: list[TraceEvent] = []
    if not buf or not buf[0]:
        events.append(TraceEvent(0, {"grid": buf, "phase": "empty"}, "empty no-op"))
        return buf, events
    m, n = len(buf), len(buf[0])
    first_row_zero = any(buf[0][c] == 0 for c in range(n))
    first_col_zero = any(buf[r][0] == 0 for r in range(m))
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "grid": _copy_grid(buf),
                "first_row_zero": first_row_zero,
                "first_col_zero": first_col_zero,
                "phase": "flags",
            },
            "record first row/col zeros",
        )
    )
    for r in range(1, m):
        for c in range(1, n):
            if buf[r][c] == 0:
                buf[r][0] = 0
                buf[0][c] = 0
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"r": r, "c": c, "grid": _copy_grid(buf), "phase": "mark"},
                        "mark borders",
                    )
                )
    for r in range(1, m):
        for c in range(1, n):
            if buf[r][0] == 0 or buf[0][c] == 0:
                buf[r][c] = 0
    step += 1
    events.append(
        TraceEvent(
            step,
            {"grid": _copy_grid(buf), "phase": "interior"},
            "zero interior by markers",
        )
    )
    if first_row_zero:
        for c in range(n):
            buf[0][c] = 0
    if first_col_zero:
        for r in range(m):
            buf[r][0] = 0
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "grid": _copy_grid(buf),
                "first_row_zero": first_row_zero,
                "first_col_zero": first_col_zero,
                "phase": "borders",
            },
            "zero first row/col if flagged",
        )
    )
    return buf, events


def trace_stair_search(
    grid: list[list[int]], target: int
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not grid or not grid[0]:
        events.append(
            TraceEvent(
                0,
                {"r": None, "c": None, "val": None, "target": target},
                "empty → miss",
            )
        )
        return [-1, -1], events
    m, n = len(grid), len(grid[0])
    r, c = 0, n - 1
    step = 0
    events.append(
        TraceEvent(
            step,
            {"r": r, "c": c, "val": grid[r][c], "target": target},
            "start top-right",
        )
    )
    while r < m and c >= 0:
        v = grid[r][c]
        if v == target:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"r": r, "c": c, "val": v, "target": target},
                    "found",
                )
            )
            return [r, c], events
        if v > target:
            c -= 1
            note = "too big → left"
        else:
            r += 1
            note = "too small → down"
        step += 1
        if r < m and c >= 0:
            events.append(
                TraceEvent(
                    step,
                    {"r": r, "c": c, "val": grid[r][c], "target": target},
                    note,
                )
            )
        else:
            events.append(
                TraceEvent(
                    step,
                    {"r": r, "c": c, "val": None, "target": target},
                    note + " · miss",
                )
            )
            return [-1, -1], events
    return [-1, -1], events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_spiral_order() -> list[int]:
    result = spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    assert result == [1, 2, 3, 6, 9, 8, 7, 4, 5]
    assert spiral_order([[1, 2], [3, 4]]) == [1, 2, 4, 3]
    assert spiral_order([[1]]) == [1]
    assert spiral_order([]) == []
    assert spiral_order([[]]) == []
    return result


def demo_rotate_90_cw() -> list[list[int]]:
    g = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    result = rotate_90_cw(g)
    assert result == [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
    g2 = [[1, 2], [3, 4]]
    assert rotate_90_cw(g2) == [[3, 1], [4, 2]]
    assert rotate_90_cw([[1]]) == [[1]]
    return result


def demo_rotate_90_cw_rings() -> list[list[int]]:
    g = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    result = rotate_90_cw_rings(g)
    assert result == [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
    g2 = [[1, 2], [3, 4]]
    assert rotate_90_cw_rings(g2) == [[3, 1], [4, 2]]
    assert rotate_90_cw_rings([[1]]) == [[1]]
    return result


def demo_set_zeros() -> list[list[int]]:
    g = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]
    result = set_zeros(g)
    assert result == [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
    g2 = [[0, 1], [1, 1]]
    assert set_zeros(g2) == [[0, 0], [0, 1]]
    assert set_zeros([]) == []
    return result


def demo_stair_search() -> list[int]:
    mat = [
        [1, 4, 7],
        [2, 5, 8],
        [3, 6, 9],
    ]
    result = stair_search(mat, 5)
    assert result == [1, 1]
    assert stair_search(mat, 1) == [0, 0]
    assert stair_search(mat, 9) == [2, 2]
    assert stair_search(mat, 10) == [-1, -1]
    assert stair_search([], 1) == [-1, -1]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_MOTION_ADT = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-adt-structure",
]
_META_MOTION_INV = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-spiral-layer-bounds-contract",
        band="B2",
        kind="pattern",
        category_id="matrix",
        meta_ids=list(_META_MOTION_ADT),
        title="Spiral layer bounds contract",
        problem=(
            "Traverse an m×n matrix in clockwise spiral order. Maintain "
            "layer bounds top/bot/left/right; walk R→D→L→U and contract one "
            "side per leg; stop when bounds cross. Guard single row/col legs."
        ),
        steps=[
            "Seed top=0, bot=m−1, left=0, right=n−1",
            "While bounds valid: walk top row left→right; top += 1",
            "Walk right col top→bot; right −= 1",
            "If top≤bot: walk bot row right→left; bot −= 1",
            "If left≤right: walk left col bot→top; left += 1",
        ],
        input_kind="matrix",
        demo=demo_spiral_order,
        trace_fn=trace_spiral_order,
    ),
    Case(
        id="cat-madp-b2-rotate-90-transpose-then-reflect",
        band="B2",
        kind="pattern",
        category_id="matrix",
        meta_ids=list(_META_MOTION_INV),
        title="Rotate 90 transpose then reflect",
        problem=(
            "Rotate a square matrix 90° clockwise in place: transpose across "
            "the main diagonal, then reverse each row (horizontal reflect)."
        ),
        steps=[
            "Pin square n×n (raise if not)",
            "Transpose: swap grid[r][c] with grid[c][r] for c > r",
            "Reflect: reverse each row",
            "Return mutated grid",
            "Oracle: (r,c) → (c, n−1−r)",
        ],
        input_kind="matrix",
        demo=demo_rotate_90_cw,
        trace_fn=trace_rotate_90_cw,
    ),
    Case(
        id="cat-madp-b2-stair-search-sorted-row-col",
        band="B2",
        kind="pattern",
        category_id="matrix",
        meta_ids=list(_META_MOTION_INV),
        title="Stair search sorted row col",
        problem=(
            "Search target in a matrix with rows and columns nondecreasing. "
            "Start at top-right corner saddle; move left if too big, down if "
            "too small. O(m+n). Return [r, c] or [-1, -1]."
        ),
        steps=[
            "r = 0, c = n − 1 (top-right)",
            "While in bounds: compare grid[r][c] to target",
            "Equal → return [r, c]",
            "Too big → c −= 1 (eliminate column); else r += 1 (eliminate row)",
            "Exit bounds → miss [-1, -1]",
        ],
        input_kind="matrix_t",
        demo=demo_stair_search,
        trace_fn=trace_stair_search,
    ),
    Case(
        id="cat-madp-b2-set-zeros-row-col-markers",
        band="B2",
        kind="pattern",
        category_id="matrix",
        meta_ids=list(_META_MOTION_INV),
        title="Set zeros row col markers",
        problem=(
            "If any cell is 0, set its entire row and column to 0. Use first "
            "row/col as O(1) markers: record whether they themselves contain "
            "zero, mark interior zeros on borders, zero interior, then borders."
        ),
        steps=[
            "Record first_row_zero / first_col_zero flags",
            "Scan interior: if 0, mark grid[r][0] and grid[0][c]",
            "Second pass: zero interior cells whose row/col marker is 0",
            "If first_row_zero: zero entire first row",
            "If first_col_zero: zero entire first column",
        ],
        input_kind="matrix",
        demo=demo_set_zeros,
        trace_fn=trace_set_zeros,
    ),
    Case(
        id="cat-madp-b2-layer-four-swap-ring-walk",
        band="B2",
        kind="pattern",
        category_id="matrix",
        meta_ids=list(_META_MOTION_ADT),
        title="Layer four swap ring walk",
        problem=(
            "Rotate a square matrix 90° CW in place by walking each layer ring "
            "and four-cycling cells (top ← left ← bottom ← right ← top) without "
            "a full transpose pass."
        ),
        steps=[
            "For layer in 0 .. n//2 − 1",
            "first = layer; last = n − 1 − layer",
            "For i along the edge [first, last): offset = i − first",
            "Four-way assign with temp holding top",
            "Match transpose+reflect oracle on square inputs",
        ],
        input_kind="matrix",
        demo=demo_rotate_90_cw_rings,
        trace_fn=trace_rotate_90_cw_rings,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-matrix",
    band="B2",
    category_id="matrix",
    title="Matrix",
    case_ids=[c.id for c in CASES],
    summary=(
        "Grid motion scripts: spiral layer bounds, transpose+reflect rotate, "
        "Young-tableau stair search, set-zeros markers, four-swap ring walk. "
        "Pure-Python process demos only."
    ),
)
