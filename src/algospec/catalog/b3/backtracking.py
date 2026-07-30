"""Backtracking B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/backtracking/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
CLI primary prefers count (int) for large enumerations; demos keep full KB asserts.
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


# ---------------------------------------------------------------------------
# Pure-Python solvers (hand-rolled choose / explore / unchoose)
# ---------------------------------------------------------------------------


def permutations_bt_all(a: list[int]) -> list[list[int]]:
    """All permutations of a via choose→explore→unchoose (positions distinct)."""
    n = len(a)
    out: list[list[int]] = []
    path: list[int] = []
    used = [False] * n

    def dfs() -> None:
        if len(path) == n:
            out.append(list(path))
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            path.append(a[i])
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return out


def permutations_bt(a: list[int]) -> int:
    """CLI primary: count of permutations (n!); no full emit."""
    n = len(a)
    used = [False] * n
    count = [0]

    def dfs(depth: int) -> None:
        if depth == n:
            count[0] += 1
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            dfs(depth + 1)
            used[i] = False

    dfs(0)
    return count[0]


def subset_sum_paths(a: list[int], target: int) -> list[list[int]]:
    """All subsets whose values sum to target; prune when partial exceeds.

    Pre:  a non-negative ints (demo assumes >= 0).
    Post: each emitted multiset path sums to target; discovery order after sort.
    """
    b = list(a)
    for i in range(1, len(b)):
        key = b[i]
        j = i - 1
        while j >= 0 and b[j] > key:
            b[j + 1] = b[j]
            j -= 1
        b[j + 1] = key

    n = len(b)
    out: list[list[int]] = []
    path: list[int] = []

    def dfs(start: int, s: int) -> None:
        if s == target:
            out.append(list(path))
            return
        if s > target:
            return
        for i in range(start, n):
            if s + b[i] > target:
                break
            path.append(b[i])
            dfs(i + 1, s + b[i])
            path.pop()

    dfs(0, 0)
    return out


def letter_combinations(digits: str) -> list[str]:
    """Phone-pad combinations using one shared path buffer.

    Pre:  digits string of keys '2'..'9' (demo ignores '0','1').
    Post: all length-|digits| strings; empty digits → [].
    """
    if not digits:
        return []
    mp = {
        "2": "abc",
        "3": "def",
        "4": "ghi",
        "5": "jkl",
        "6": "mno",
        "7": "pqrs",
        "8": "tuv",
        "9": "wxyz",
    }
    out: list[str] = []
    path: list[str] = []

    def dfs(i: int) -> None:
        if i == len(digits):
            out.append("".join(path))
            return
        letters = mp.get(digits[i], "")
        for ch in letters:
            path.append(ch)
            dfs(i + 1)
            path.pop()

    dfs(0)
    return out


def colorings_count(
    n: int, edges: list[tuple[int, int]], k: int, mrv: bool
) -> tuple[int, int]:
    """Count proper k-colorings; return (solutions, nodes_visited).

    Pre:  nodes 0..n-1; undirected edges; k >= 1.
    Post: solutions = number of proper assignments; nodes = dfs entries.
    """
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    color = [-1] * n
    nodes = [0]
    sols = [0]

    def legal(v: int, c: int) -> bool:
        for w in adj[v]:
            if color[w] == c:
                return False
        return True

    def pick() -> int:
        if not mrv:
            for i in range(n):
                if color[i] < 0:
                    return i
            return -1
        best, best_cnt = -1, 10**9
        for i in range(n):
            if color[i] >= 0:
                continue
            cnt = 0
            for c in range(k):
                if legal(i, c):
                    cnt += 1
            if cnt < best_cnt:
                best_cnt = cnt
                best = i
        return best

    def dfs() -> None:
        nodes[0] += 1
        v = pick()
        if v < 0:
            sols[0] += 1
            return
        for c in range(k):
            if not legal(v, c):
                continue
            color[v] = c
            dfs()
            color[v] = -1

    dfs()
    return sols[0], nodes[0]


def colorings_k3(streams: list[list[int]]) -> int:
    """CLI primary: proper 3-colorings count from edge streams (lists kind)."""
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    sols, _ = colorings_count(n, edges, 3, mrv=False)
    return sols


def n_queens(n: int, enumerate_boards: bool = False):
    """N-queens: count (default) or enumerate boards under one search.

    Pre:  n >= 0.
    Post: if enumerate_boards: list of boards (row → col); else int count.
    """
    if n < 0:
        raise ValueError("n >= 0")
    cols = [False] * n
    d1 = [False] * (2 * n)  # row - col + (n-1)
    d2 = [False] * (2 * n)  # row + col
    place = [-1] * n
    out_boards: list[list[int]] = []
    count = [0]

    def dfs(row: int) -> None:
        if row == n:
            count[0] += 1
            if enumerate_boards:
                out_boards.append(list(place))
            return
        for c in range(n):
            id1 = row - c + (n - 1)
            id2 = row + c
            if cols[c] or d1[id1] or d2[id2]:
                continue
            cols[c] = d1[id1] = d2[id2] = True
            place[row] = c
            dfs(row + 1)
            cols[c] = d1[id1] = d2[id2] = False
            place[row] = -1

    dfs(0)
    if enumerate_boards:
        return out_boards
    return count[0]


def n_queens_count(n: int) -> int:
    """CLI primary: solution count only."""
    return int(n_queens(n, enumerate_boards=False))


# ---------------------------------------------------------------------------
# Trace steppers (result must match CLI primary solvers)
# ---------------------------------------------------------------------------


def trace_permutations_bt(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through used-mask perm count; emit total at leaves."""
    events: list[TraceEvent] = []
    n = len(a)
    used = [False] * n
    path: list[int] = []
    count = [0]
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "path": [], "count": 0}, "init")
    )

    def dfs() -> None:
        nonlocal step
        if len(path) == n:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"n": n, "path": list(path), "count": count[0]},
                    "leaf +1",
                )
            )
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            path.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "n": n,
                        "choose_i": i,
                        "path": list(path),
                        "count": count[0],
                    },
                    f"choose a[{i}]={a[i]}",
                )
            )
            dfs()
            path.pop()
            used[i] = False
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"n": n, "path": list(path), "count": count[0]},
                    "unchoose",
                )
            )

    dfs()
    return count[0], events


def trace_subset_sum_paths(
    a: list[int], target: int
) -> tuple[list[list[int]], list[TraceEvent]]:
    """Step through pruned subset-sum path search."""
    events: list[TraceEvent] = []
    b = list(a)
    for i in range(1, len(b)):
        key = b[i]
        j = i - 1
        while j >= 0 and b[j] > key:
            b[j + 1] = b[j]
            j -= 1
        b[j + 1] = key
    n = len(b)
    out: list[list[int]] = []
    path: list[int] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"b": list(b), "target": target, "path": [], "s": 0},
            "sort+init",
        )
    )

    def dfs(start: int, s: int) -> None:
        nonlocal step
        if s == target:
            out.append(list(path))
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "path": list(path),
                        "s": s,
                        "out_len": len(out),
                    },
                    "hit target",
                )
            )
            return
        if s > target:
            step += 1
            events.append(
                TraceEvent(step, {"path": list(path), "s": s}, "prune s>target")
            )
            return
        for i in range(start, n):
            if s + b[i] > target:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"i": i, "cand": b[i], "s": s},
                        "prune sorted break",
                    )
                )
                break
            path.append(b[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "path": list(path), "s": s + b[i]},
                    f"choose {b[i]}",
                )
            )
            dfs(i + 1, s + b[i])
            path.pop()
            step += 1
            events.append(
                TraceEvent(step, {"path": list(path), "s": s}, "unchoose")
            )

    dfs(0, 0)
    return out, events


def trace_letter_combinations(digits: str) -> tuple[list[str], list[TraceEvent]]:
    """Step through shared-buffer phone-pad DFS."""
    events: list[TraceEvent] = []
    step = 0
    if not digits:
        events.append(TraceEvent(step, {"digits": digits, "out": []}, "empty → []"))
        return [], events
    mp = {
        "2": "abc",
        "3": "def",
        "4": "ghi",
        "5": "jkl",
        "6": "mno",
        "7": "pqrs",
        "8": "tuv",
        "9": "wxyz",
    }
    out: list[str] = []
    path: list[str] = []
    events.append(
        TraceEvent(step, {"digits": digits, "path": "", "out": []}, "init")
    )

    def dfs(i: int) -> None:
        nonlocal step
        if i == len(digits):
            s = "".join(path)
            out.append(s)
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "emit": s, "out_len": len(out)},
                    "emit join(path)",
                )
            )
            return
        letters = mp.get(digits[i], "")
        for ch in letters:
            path.append(ch)
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "ch": ch,
                        "path": "".join(path),
                    },
                    f"choose '{ch}'",
                )
            )
            dfs(i + 1)
            path.pop()
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "path": "".join(path)},
                    "unchoose",
                )
            )

    dfs(0)
    return out, events


def trace_colorings_k3(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    """Step through fixed-order 3-coloring count on edge streams."""
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    k = 3
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    color = [-1] * n
    sols = [0]
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "k": k, "edges": [list(e) for e in edges], "sols": 0},
            "build adj",
        )
    )

    def legal(v: int, c: int) -> bool:
        for w in adj[v]:
            if color[w] == c:
                return False
        return True

    def pick() -> int:
        for i in range(n):
            if color[i] < 0:
                return i
        return -1

    def dfs() -> None:
        nonlocal step
        v = pick()
        if v < 0:
            sols[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"color": list(color), "sols": sols[0]},
                    "complete coloring +1",
                )
            )
            return
        for c in range(k):
            if not legal(v, c):
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"v": v, "c": c, "color": list(color)},
                        "illegal color skip",
                    )
                )
                continue
            color[v] = c
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"v": v, "c": c, "color": list(color)},
                    f"assign color[{v}]={c}",
                )
            )
            dfs()
            color[v] = -1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"v": v, "color": list(color)},
                    "undo assign",
                )
            )

    dfs()
    return sols[0], events


def trace_n_queens_count(n: int) -> tuple[int, list[TraceEvent]]:
    """Step through N-queens count policy."""
    events: list[TraceEvent] = []
    if n < 0:
        raise ValueError("n >= 0")
    cols = [False] * n
    d1 = [False] * (2 * n)
    d2 = [False] * (2 * n)
    place = [-1] * n
    count = [0]
    step = 0
    events.append(TraceEvent(step, {"n": n, "row": 0, "count": 0}, "init"))

    def dfs(row: int) -> None:
        nonlocal step
        if row == n:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"row": row, "place": list(place), "count": count[0]},
                    "leaf +1",
                )
            )
            return
        for c in range(n):
            id1 = row - c + (n - 1)
            id2 = row + c
            if cols[c] or d1[id1] or d2[id2]:
                continue
            cols[c] = d1[id1] = d2[id2] = True
            place[row] = c
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"row": row, "c": c, "place": list(place), "count": count[0]},
                    f"place queen row={row} col={c}",
                )
            )
            dfs(row + 1)
            cols[c] = d1[id1] = d2[id2] = False
            place[row] = -1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"row": row, "place": list(place), "count": count[0]},
                    "unplace",
                )
            )

    dfs(0)
    return count[0], events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke) — full KB asserts
# ---------------------------------------------------------------------------


def demo_permutations_bt() -> int:
    assert permutations_bt_all([]) == [[]]
    assert permutations_bt_all([1]) == [[1]]
    got = permutations_bt_all([1, 2, 3])
    assert len(got) == 6
    assert [1, 2, 3] in got and [3, 2, 1] in got
    assert permutations_bt_all([7, 7]) == [[7, 7], [7, 7]]
    result = permutations_bt([1, 2, 3])
    assert result == 6
    assert permutations_bt([]) == 1
    assert permutations_bt([1]) == 1
    return result


def demo_subset_sum_paths() -> list[list[int]]:
    result = subset_sum_paths([1, 2, 3, 6], 6)
    assert result == [[1, 2, 3], [6]]
    assert subset_sum_paths([2, 4], 5) == []
    assert subset_sum_paths([], 0) == [[]]
    assert subset_sum_paths([5], 5) == [[5]]
    assert subset_sum_paths([1, 1, 1], 2) == [[1, 1], [1, 1], [1, 1]]
    return result


def demo_letter_combinations() -> list[str]:
    assert letter_combinations("") == []
    assert letter_combinations("2") == ["a", "b", "c"]
    result = letter_combinations("23")
    assert result == [
        "ad",
        "ae",
        "af",
        "bd",
        "be",
        "bf",
        "cd",
        "ce",
        "cf",
    ]
    r = letter_combinations("2")
    r[0] = "Z"
    assert letter_combinations("2")[0] == "a"
    return result


def demo_colorings_k3() -> int:
    edges_tri = [(0, 1), (1, 2), (0, 2)]
    s0, n0 = colorings_count(3, edges_tri, 3, mrv=False)
    s1, n1 = colorings_count(3, edges_tri, 3, mrv=True)
    assert s0 == s1 == 6  # 3! color permutations
    assert n1 <= n0
    edges_ch = [(0, 1), (1, 2)]
    sc0, _ = colorings_count(3, edges_ch, 2, mrv=False)
    sc1, _ = colorings_count(3, edges_ch, 2, mrv=True)
    assert sc0 == sc1 == 2
    assert colorings_count(1, [], 2, mrv=True) == (2, 1 + 2)
    # CLI primary: triangle under k=3
    result = colorings_k3([[0, 1], [1, 2], [0, 2]])
    assert result == 6
    return result


def demo_n_queens_count() -> int:
    assert n_queens(0, False) == 1
    assert n_queens(1, False) == 1
    assert n_queens(2, False) == 0
    assert n_queens(4, False) == 2
    boards = n_queens(4, True)
    assert len(boards) == 2
    assert boards[0] == [1, 3, 0, 2] or boards[0] == [2, 0, 3, 1]
    assert n_queens(4, False) == len(n_queens(4, True))
    result = n_queens_count(4)
    assert result == 2
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RC = ["note-madp-meta-recursive-combinatorics"]
_META_RC_RES = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-resource-model",
]
_META_RC_ADT = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-adt-structure",
]
_META_RC_PC = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-problem-contract",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-choose-explore-unchoose-template",
        band="B3",
        kind="pattern",
        category_id="backtracking",
        meta_ids=list(_META_RC),
        title="Choose explore unchoose template",
        problem=(
            "Classic choose → explore → unchoose skeleton for permutations "
            "of a list without built-in combinatorics. CLI primary returns count."
        ),
        steps=[
            "used[] marks which indices already chosen",
            "if path length == n: count++ (CLI) or emit copy (demo)",
            "for each free i: path.append(a[i]); used[i]=True",
            "recurse; then used[i]=False; path.pop()",
            "After full tree, path empty; used all False",
        ],
        input_kind="array_only",
        demo=demo_permutations_bt,
        trace_fn=trace_permutations_bt,
    ),
    Case(
        id="cat-madp-b3-prune-before-recurse-feasibility",
        band="B3",
        kind="pattern",
        category_id="backtracking",
        meta_ids=list(_META_RC_RES),
        title="Prune before recurse feasibility",
        problem=(
            "Before recursing, test whether the partial can still reach subset "
            "sum target. If sum exceeds target (sorted break), cut."
        ),
        steps=[
            "Sort ascending for early break prune",
            "if sum == target: emit path copy",
            "if sum > target: return (hard cut)",
            "for i in start..n: if sum+a[i] > target: break",
            "choose a[i]; recurse i+1; unchoose",
        ],
        input_kind="pair_sum",
        demo=demo_subset_sum_paths,
        trace_fn=trace_subset_sum_paths,
    ),
    Case(
        id="cat-madp-b3-partial-solution-shared-buffer",
        band="B3",
        kind="pattern",
        category_id="backtracking",
        meta_ids=list(_META_RC_ADT),
        title="Partial solution shared buffer",
        problem=(
            "One shared path buffer for phone-pad DFS; copy only when emitting "
            "a complete string via join. Empty digits → []."
        ),
        steps=[
            "map digit → letters",
            "dfs(i): if i == len(digits): emit ''.join(path)",
            "for letter in map[digits[i]]: append; dfs(i+1); pop",
            "Never store path without join / list(path)",
        ],
        input_kind="string_only",
        demo=demo_letter_combinations,
        trace_fn=trace_letter_combinations,
    ),
    Case(
        id="cat-madp-b3-constraint-order-branch-factor",
        band="B3",
        kind="pattern",
        category_id="backtracking",
        meta_ids=list(_META_RC),
        title="Constraint order branch factor",
        problem=(
            "Proper k-colorings of an undirected graph (edges via lists). "
            "CLI primary: fixed k=3, return solution count. MRV vs fixed order "
            "share solution multiset; MRV may visit fewer nodes."
        ),
        steps=[
            "Build undirected adj from edge streams",
            "Select next free var (fixed order or MRV)",
            "for each legal color: assign; recurse; undo",
            "Count complete proper assignments",
            "CLI: k fixed to 3",
        ],
        input_kind="lists",
        demo=demo_colorings_k3,
        trace_fn=trace_colorings_k3,
    ),
    Case(
        id="cat-madp-b3-count-vs-enumerate-emit-policy",
        band="B3",
        kind="pattern",
        category_id="backtracking",
        meta_ids=list(_META_RC_PC),
        title="Count vs enumerate emit policy",
        problem=(
            "Same N-queens search tree; count policy returns int; enumerate "
            "returns boards. CLI primary is count (scalar_n)."
        ),
        steps=[
            "Place queens row by row; cols/diags bool arrays",
            "count mode: leaf += 1",
            "enum mode: leaf → append board snapshot",
            "unchoose col/diags",
            "CLI: return int count only",
        ],
        input_kind="scalar_n",
        demo=demo_n_queens_count,
        trace_fn=trace_n_queens_count,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-backtracking",
    band="B3",
    category_id="backtracking",
    title="Backtracking",
    case_ids=[c.id for c in CASES],
    summary=(
        "Choose/explore/unchoose search: perms template, pruned subset-sum, "
        "shared-buffer letter combos, k-colorings, N-queens count vs enumerate."
    ),
)
