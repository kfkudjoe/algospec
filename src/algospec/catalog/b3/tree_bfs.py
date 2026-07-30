"""Tree-bfs B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/tree-bfs/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Queue = list + head index only. Trees via BST insert from array_only.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Local Node + BST build (B1-style insert)
# ---------------------------------------------------------------------------


class Node:
    """Binary tree node: two positional optional children."""

    __slots__ = ("val", "left", "right")

    def __init__(
        self,
        val: int,
        left: Node | None = None,
        right: Node | None = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


def bst_insert(root: Node | None, val: int) -> Node:
    """Insert val; ties go right (left = strictly smaller)."""
    if root is None:
        return Node(val)
    if val < root.val:
        root.left = bst_insert(root.left, val)
    else:
        root.right = bst_insert(root.right, val)
    return root


def bst_from(a: list[int]) -> Node | None:
    r: Node | None = None
    for v in a:
        r = bst_insert(r, v)
    return r


# ---------------------------------------------------------------------------
# Core BFS (Node-rooted) — list + head only
# ---------------------------------------------------------------------------


def level_order_nodes(root: Node | None) -> list[int]:
    """BFS level order: flat list of vals. Queue = list + head."""
    if root is None:
        return []
    out: list[int] = []
    q: list[Node] = [root]
    head = 0
    while head < len(q):
        u = q[head]
        head += 1
        out.append(u.val)
        if u.left is not None:
            q.append(u.left)
        if u.right is not None:
            q.append(u.right)
    return out


def levels_nodes(root: Node | None) -> list[list[int]]:
    """Level-boundary size snapshot → list of levels."""
    if root is None:
        return []
    res: list[list[int]] = []
    q: list[Node] = [root]
    head = 0
    while head < len(q):
        sz = len(q) - head
        row: list[int] = []
        for _ in range(sz):
            u = q[head]
            head += 1
            row.append(u.val)
            if u.left is not None:
                q.append(u.left)
            if u.right is not None:
                q.append(u.right)
        res.append(row)
    return res


def zigzag_nodes(root: Node | None) -> list[list[int]]:
    """Alternate emit direction; enqueue always L then R."""
    if root is None:
        return []
    res: list[list[int]] = []
    q: list[Node] = [root]
    head = 0
    left_to_right = True
    while head < len(q):
        sz = len(q) - head
        row: list[int] = []
        for _ in range(sz):
            u = q[head]
            head += 1
            row.append(u.val)
            if u.left is not None:
                q.append(u.left)
            if u.right is not None:
                q.append(u.right)
        if not left_to_right:
            row = row[::-1]
        res.append(row)
        left_to_right = not left_to_right
    return res


def first_depth_nodes(root: Node | None) -> list[list[int]]:
    """First-touch min depth as sorted [val, d] pairs (assertability)."""
    if root is None:
        return []
    dist: dict[int, int] = {}
    q: list[tuple[Node, int]] = [(root, 0)]
    head = 0
    while head < len(q):
        u, d = q[head]
        head += 1
        if u.val not in dist:
            dist[u.val] = d
        if u.left is not None:
            q.append((u.left, d + 1))
        if u.right is not None:
            q.append((u.right, d + 1))
    pairs = [[v, dist[v]] for v in dist]
    pairs.sort(key=lambda p: p[0])
    return pairs


def level_order_safe_nodes(root: Node | None) -> list[int]:
    """BFS that never enqueues None children (same as level_order)."""
    if root is None:
        return []
    out: list[int] = []
    q: list[Node] = [root]
    head = 0
    while head < len(q):
        u = q[head]
        head += 1
        out.append(u.val)
        if u.left is not None:
            q.append(u.left)
        if u.right is not None:
            q.append(u.right)
    return out


# ---------------------------------------------------------------------------
# CLI primaries (array_only)
# ---------------------------------------------------------------------------


def level_order(a: list[int]) -> list[int]:
    return level_order_nodes(bst_from(a))


def levels(a: list[int]) -> list[list[int]]:
    return levels_nodes(bst_from(a))


def zigzag(a: list[int]) -> list[list[int]]:
    return zigzag_nodes(bst_from(a))


def first_depth(a: list[int]) -> list[list[int]]:
    """Sorted list of [val, depth] pairs; root depth 0."""
    return first_depth_nodes(bst_from(a))


def level_order_safe(a: list[int]) -> list[int]:
    return level_order_safe_nodes(bst_from(a))


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_level_order(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    step = 0
    if root is None:
        events.append(TraceEvent(0, {"out": []}, "empty"))
        return [], events
    out: list[int] = []
    q: list[Node] = [root]
    head = 0
    events.append(
        TraceEvent(step, {"q": [root.val], "head": 0, "out": []}, "seed")
    )
    step += 1
    while head < len(q):
        u = q[head]
        head += 1
        out.append(u.val)
        if u.left is not None:
            q.append(u.left)
        if u.right is not None:
            q.append(u.right)
        events.append(
            TraceEvent(
                step,
                {
                    "deq": u.val,
                    "head": head,
                    "live": [n.val for n in q[head:]],
                    "out": list(out),
                },
                "deq · enq kids",
            )
        )
        step += 1
    return list(out), events


def trace_levels(a: list[int]) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    step = 0
    if root is None:
        events.append(TraceEvent(0, {"levels": []}, "empty"))
        return [], events
    res: list[list[int]] = []
    q: list[Node] = [root]
    head = 0
    depth = 0
    while head < len(q):
        sz = len(q) - head
        row: list[int] = []
        for _ in range(sz):
            u = q[head]
            head += 1
            row.append(u.val)
            if u.left is not None:
                q.append(u.left)
            if u.right is not None:
                q.append(u.right)
        res.append(row)
        events.append(
            TraceEvent(
                step,
                {"depth": depth, "sz": sz, "row": list(row), "levels": [list(r) for r in res]},
                "level snapshot",
            )
        )
        step += 1
        depth += 1
    return [list(r) for r in res], events


def trace_zigzag(a: list[int]) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    step = 0
    if root is None:
        events.append(TraceEvent(0, {"zigzag": []}, "empty"))
        return [], events
    res: list[list[int]] = []
    q: list[Node] = [root]
    head = 0
    left_to_right = True
    depth = 0
    while head < len(q):
        sz = len(q) - head
        row: list[int] = []
        for _ in range(sz):
            u = q[head]
            head += 1
            row.append(u.val)
            if u.left is not None:
                q.append(u.left)
            if u.right is not None:
                q.append(u.right)
        raw = list(row)
        if not left_to_right:
            row = row[::-1]
        res.append(row)
        events.append(
            TraceEvent(
                step,
                {
                    "depth": depth,
                    "ltr": left_to_right,
                    "raw": raw,
                    "emit": list(row),
                },
                "emit L→R" if left_to_right else "emit R→L flip",
            )
        )
        step += 1
        left_to_right = not left_to_right
        depth += 1
    return [list(r) for r in res], events


def trace_first_depth(a: list[int]) -> tuple[list[list[int]], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    step = 0
    if root is None:
        events.append(TraceEvent(0, {"pairs": []}, "empty"))
        return [], events
    dist: dict[int, int] = {}
    q: list[tuple[Node, int]] = [(root, 0)]
    head = 0
    while head < len(q):
        u, d = q[head]
        head += 1
        first = u.val not in dist
        if first:
            dist[u.val] = d
        events.append(
            TraceEvent(
                step,
                {
                    "val": u.val,
                    "d": d,
                    "first": first,
                    "dist": dict(dist),
                },
                "first touch" if first else "skip dup",
            )
        )
        step += 1
        if u.left is not None:
            q.append((u.left, d + 1))
        if u.right is not None:
            q.append((u.right, d + 1))
    pairs = [[v, dist[v]] for v in dist]
    pairs.sort(key=lambda p: p[0])
    events.append(
        TraceEvent(step, {"pairs": [list(p) for p in pairs]}, "sorted pairs")
    )
    return pairs, events


def trace_level_order_safe(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    step = 0
    if root is None:
        events.append(TraceEvent(0, {"out": [], "enqueued": 0}, "empty"))
        return [], events
    out: list[int] = []
    q: list[Node] = [root]
    head = 0
    enqueued = 1
    while head < len(q):
        u = q[head]
        head += 1
        out.append(u.val)
        kids: list[int] = []
        if u.left is not None:
            q.append(u.left)
            enqueued += 1
            kids.append(u.left.val)
        if u.right is not None:
            q.append(u.right)
            enqueued += 1
            kids.append(u.right.val)
        events.append(
            TraceEvent(
                step,
                {
                    "deq": u.val,
                    "enq_kids": kids,
                    "skipped_null": True,
                    "out": list(out),
                    "enqueued": enqueued,
                },
                "live only · null skip",
            )
        )
        step += 1
    return list(out), events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------

# BST insert order for KB sample:
#       4
#      / \
#     2   6
#    / \
#   1   3
_SAMPLE = [4, 2, 6, 1, 3]


def demo_level_order() -> list[int]:
    result = level_order(_SAMPLE)
    assert result == [4, 2, 6, 1, 3]
    assert level_order([]) == []
    assert level_order([1, 2, 3]) == [1, 2, 3]
    assert level_order_nodes(None) == []
    return result


def demo_levels() -> list[list[int]]:
    result = levels(_SAMPLE)
    assert result == [[4], [2, 6], [1, 3]]
    assert levels([]) == []
    assert levels([1]) == [[1]]
    return result


def demo_zigzag() -> list[list[int]]:
    result = zigzag(_SAMPLE)
    assert result == [[4], [6, 2], [1, 3]]
    assert zigzag([]) == []
    #        1
    #       / \
    #      2   3
    #     / \
    #    4   5   via insert [1,2,3,4,5] is right-skew chain — use hand tree via inserts
    # Balanced-ish: [1,0,3,2,4] →
    #       1
    #      / \
    #     0   3
    #        / \
    #       2   4
    z = zigzag([1, 0, 3, 2, 4])
    assert z == [[1], [3, 0], [2, 4]]
    return result


def demo_first_depth() -> list[list[int]]:
    result = first_depth(_SAMPLE)
    assert result == [[1, 2], [2, 1], [3, 2], [4, 0], [6, 1]]
    assert first_depth([]) == []
    assert first_depth([1]) == [[1, 0]]
    # duplicate val: first BFS touch wins (root)
    # insert [1, 2] then we can't easily create Node(1, Node(2), Node(1)) via BST
    # hand-check node API:
    dup = Node(1, Node(2), Node(1))
    pairs = first_depth_nodes(dup)
    by_val = {p[0]: p[1] for p in pairs}
    assert by_val[1] == 0
    return result


def demo_level_order_safe() -> list[int]:
    result = level_order_safe(_SAMPLE)
    assert result == [4, 2, 6, 1, 3]
    # skewed left spine via descending insert
    skew = [3, 2, 1]
    assert level_order_safe(skew) == [3, 2, 1]
    assert level_order_safe([]) == []
    # enqueue count equals node count
    root = bst_from(skew)
    assert root is not None
    q: list[Node] = [root]
    head = 0
    seen = 0
    while head < len(q):
        n = q[head]
        head += 1
        seen += 1
        if n.left is not None:
            q.append(n.left)
        if n.right is not None:
            q.append(n.right)
    assert seen == 3
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RC_ADT = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-adt-structure",
]
_META_RC = ["note-madp-meta-recursive-combinatorics"]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-level-order-list-queue-head",
        band="B3",
        kind="pattern",
        category_id="tree-bfs",
        meta_ids=list(_META_RC_ADT),
        title="Level order list queue head",
        problem=(
            "Classic level-order BFS using list + head index as FIFO queue "
            "(no deque). CLI: BST-insert a; return flat level-order vals."
        ),
        steps=[
            "Empty root → []",
            "Seed q=[root], head=0",
            "While head < len(q): take q[head], head+=1",
            "Enqueue non-null children at end",
            "Emit vals in dequeue order",
        ],
        input_kind="array_only",
        demo=demo_level_order,
        trace_fn=trace_level_order,
    ),
    Case(
        id="cat-madp-b3-level-boundary-size-snapshot",
        band="B3",
        kind="pattern",
        category_id="tree-bfs",
        meta_ids=list(_META_RC),
        title="Level boundary size snapshot",
        problem=(
            "Group values by depth: freeze sz = len(q)-head at phase start, "
            "then dequeue exactly sz nodes. CLI: BST from a → nested levels."
        ),
        steps=[
            "Seed queue with root",
            "Snapshot sz = live queue length",
            "Dequeue sz nodes into one row",
            "Enqueue their live children",
            "Append row; repeat until empty",
        ],
        input_kind="array_only",
        demo=demo_levels,
        trace_fn=trace_levels,
    ),
    Case(
        id="cat-madp-b3-zigzag-level-direction-flip",
        band="B3",
        kind="pattern",
        category_id="tree-bfs",
        meta_ids=list(_META_RC_ADT),
        title="Zigzag level direction flip",
        problem=(
            "Zigzag = BFS bands with direction flip on emit only. "
            "Children still enqueue left→right. CLI: BST from a → zigzag rows."
        ),
        steps=[
            "Standard level snapshot BFS",
            "Build row left-to-right from dequeues",
            "If reverse band: reverse row for emit",
            "Toggle direction flag",
            "Assert zigzag sample",
        ],
        input_kind="array_only",
        demo=demo_zigzag,
        trace_fn=trace_zigzag,
    ),
    Case(
        id="cat-madp-b3-depth-map-first-touch-min",
        band="B3",
        kind="pattern",
        category_id="tree-bfs",
        meta_ids=list(_META_RC),
        title="Depth map first touch min",
        problem=(
            "Map val → minimum depth (root depth 0) via BFS first touch. "
            "CLI return: sorted list of [val, d] pairs for assertability."
        ),
        steps=[
            "Seed (root, 0)",
            "On dequeue: record depth only if val unseen",
            "Enqueue live children at d+1",
            "BFS order ⇒ first touch is min depth",
            "Emit sorted [val, d] pairs",
        ],
        input_kind="array_only",
        demo=demo_first_depth,
        trace_fn=trace_first_depth,
    ),
    Case(
        id="cat-madp-b3-null-child-skip-not-enqueue",
        band="B3",
        kind="pattern",
        category_id="tree-bfs",
        meta_ids=list(_META_RC_ADT),
        title="Null child skip not enqueue",
        problem=(
            "Null children are skipped — never enqueued. Queue holds only live "
            "nodes. CLI: BST from a → level-order; enqueue count = node count."
        ),
        steps=[
            "Seed only if root non-null",
            "Dequeue live node only",
            "Enqueue left/right iff not None",
            "Enqueue count = node count",
            "Assert skew tree has no phantom slots",
        ],
        input_kind="array_only",
        demo=demo_level_order_safe,
        trace_fn=trace_level_order_safe,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-tree-bfs",
    band="B3",
    category_id="tree-bfs",
    title="Tree BFS",
    case_ids=[c.id for c in CASES],
    summary=(
        "Tree BFS: list+head level-order, level snapshot, zigzag emit flip, "
        "first-touch depth pairs, null-child skip. BST from insert sequence."
    ),
)
