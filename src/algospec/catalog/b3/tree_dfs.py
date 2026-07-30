"""Tree-dfs B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/tree-dfs/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Trees built via BST insert from array_only sequences (B1 style).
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
# Core walks (Node-rooted)
# ---------------------------------------------------------------------------


def preorder_nodes(root: Node | None) -> list[int]:
    out: list[int] = []

    def walk(n: Node | None) -> None:
        if n is None:
            return
        out.append(n.val)
        walk(n.left)
        walk(n.right)

    walk(root)
    return out


def inorder_nodes(root: Node | None) -> list[int]:
    out: list[int] = []

    def walk(n: Node | None) -> None:
        if n is None:
            return
        walk(n.left)
        out.append(n.val)
        walk(n.right)

    walk(root)
    return out


def postorder_nodes(root: Node | None) -> list[int]:
    out: list[int] = []

    def walk(n: Node | None) -> None:
        if n is None:
            return
        walk(n.left)
        walk(n.right)
        out.append(n.val)

    walk(root)
    return out


def preorder_iter_nodes(root: Node | None) -> list[int]:
    """Explicit list-stack DFS ≈ preorder call tree. Push R then L."""
    if root is None:
        return []
    st: list[Node] = [root]
    out: list[int] = []
    while st:
        u = st.pop()
        out.append(u.val)
        if u.right is not None:
            st.append(u.right)
        if u.left is not None:
            st.append(u.left)
    return out


def path_to_nodes(root: Node | None, target: int) -> list[int]:
    """Path root→target via back-pop; [] if missing (assertability)."""
    path: list[int] = []

    def walk(n: Node | None) -> bool:
        if n is None:
            return False
        path.append(n.val)
        if n.val == target:
            return True
        if walk(n.left) or walk(n.right):
            return True
        path.pop()
        return False

    if walk(root):
        return list(path)
    return []


# ---------------------------------------------------------------------------
# CLI primaries (array_only / array_x)
# ---------------------------------------------------------------------------


def preorder(a: list[int]) -> list[int]:
    """Build BST from a; return preorder vals."""
    return preorder_nodes(bst_from(a))


def inorder(a: list[int]) -> list[int]:
    """Build BST from a; return inorder vals (sorted if unique)."""
    return inorder_nodes(bst_from(a))


def postorder(a: list[int]) -> list[int]:
    """Build BST from a; return postorder vals."""
    return postorder_nodes(bst_from(a))


def preorder_iter(a: list[int]) -> list[int]:
    """Build BST from a; iterative preorder via explicit stack."""
    return preorder_iter_nodes(bst_from(a))


def path_to(a: list[int], x: int) -> list[int]:
    """Build BST from a; path root→x or [] if absent."""
    return path_to_nodes(bst_from(a), x)


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_preorder(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"a": list(a), "out": []}, "build BST · start preorder")
    )
    step += 1

    def walk(n: Node | None) -> None:
        nonlocal step
        if n is None:
            return
        out.append(n.val)
        events.append(
            TraceEvent(
                step,
                {"visit": n.val, "out": list(out)},
                "visit before children",
            )
        )
        step += 1
        walk(n.left)
        walk(n.right)

    walk(root)
    return list(out), events


def trace_inorder(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"a": list(a), "out": []}, "build BST · start inorder")
    )
    step += 1

    def walk(n: Node | None) -> None:
        nonlocal step
        if n is None:
            return
        walk(n.left)
        out.append(n.val)
        events.append(
            TraceEvent(
                step,
                {"visit": n.val, "out": list(out)},
                "visit between children",
            )
        )
        step += 1
        walk(n.right)

    walk(root)
    return list(out), events


def trace_postorder(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"a": list(a), "out": []}, "build BST · start postorder")
    )
    step += 1

    def walk(n: Node | None) -> None:
        nonlocal step
        if n is None:
            return
        walk(n.left)
        walk(n.right)
        out.append(n.val)
        events.append(
            TraceEvent(
                step,
                {"visit": n.val, "out": list(out)},
                "visit after children",
            )
        )
        step += 1

    walk(root)
    return list(out), events


def trace_preorder_iter(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    step = 0
    if root is None:
        events.append(TraceEvent(0, {"out": []}, "empty"))
        return [], events
    st: list[Node] = [root]
    out: list[int] = []
    events.append(
        TraceEvent(step, {"stack": [root.val], "out": []}, "seed stack")
    )
    step += 1
    while st:
        u = st.pop()
        out.append(u.val)
        if u.right is not None:
            st.append(u.right)
        if u.left is not None:
            st.append(u.left)
        events.append(
            TraceEvent(
                step,
                {
                    "pop": u.val,
                    "stack": [n.val for n in st],
                    "out": list(out),
                },
                "pop · push R then L",
            )
        )
        step += 1
    return list(out), events


def trace_path_to(a: list[int], x: int) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    root = bst_from(a)
    path: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"a": list(a), "target": x, "path": []}, "start")
    )
    step += 1

    def walk(n: Node | None) -> bool:
        nonlocal step
        if n is None:
            return False
        path.append(n.val)
        events.append(
            TraceEvent(
                step,
                {"enter": n.val, "path": list(path), "target": x},
                "push",
            )
        )
        step += 1
        if n.val == x:
            events.append(
                TraceEvent(
                    step,
                    {"found": n.val, "path": list(path)},
                    "hit target",
                )
            )
            step += 1
            return True
        if walk(n.left) or walk(n.right):
            return True
        path.pop()
        events.append(
            TraceEvent(
                step,
                {"exit": n.val, "path": list(path)},
                "back-pop",
            )
        )
        step += 1
        return False

    ok = walk(root)
    result = list(path) if ok else []
    events.append(
        TraceEvent(step, {"result": list(result), "found": ok}, "done")
    )
    return result, events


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


def demo_preorder() -> list[int]:
    result = preorder(_SAMPLE)
    assert result == [4, 2, 1, 3, 6]
    assert preorder([]) == []
    assert preorder([7]) == [7]
    assert preorder_nodes(None) == []
    return result


def demo_inorder() -> list[int]:
    result = inorder(_SAMPLE)
    assert result == [1, 2, 3, 4, 6]
    assert inorder([]) == []
    assert inorder([5, 3, 8]) == [3, 5, 8]
    keys = inorder([5, 3, 7, 2, 4])
    assert keys == sorted(keys)
    return result


def demo_postorder() -> list[int]:
    result = postorder(_SAMPLE)
    assert result == [1, 3, 2, 6, 4]
    assert postorder([]) == []
    assert postorder([1]) == [1]
    return result


def demo_preorder_iter() -> list[int]:
    result = preorder_iter(_SAMPLE)
    assert result == preorder(_SAMPLE) == [4, 2, 1, 3, 6]
    assert preorder_iter([]) == []
    assert preorder_iter([9, 10]) == preorder([9, 10])
    # right-skew: insert ascending
    assert preorder_iter([1, 2, 3]) == [1, 2, 3]
    return result


def demo_path_to() -> list[int]:
    result = path_to(_SAMPLE, 3)
    assert result == [4, 2, 3]
    assert path_to(_SAMPLE, 6) == [4, 6]
    assert path_to(_SAMPLE, 4) == [4]
    assert path_to(_SAMPLE, 99) == []
    assert path_to([], 1) == []
    assert path_to_nodes(None, 1) == []
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RC_ADT = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-adt-structure",
]
_META_RC = ["note-madp-meta-recursive-combinatorics"]
_META_RC_PROC = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-preorder-visit-before-children",
        band="B3",
        kind="pattern",
        category_id="tree-dfs",
        meta_ids=list(_META_RC_ADT),
        title="Preorder visit before children",
        problem=(
            "Preorder: visit root, then left, then right. "
            "CLI: BST-insert array a; return preorder value list."
        ),
        steps=[
            "Base: null → return",
            "Emit node val at enter (before children)",
            "Recurse left then right",
            "Empty tree → []",
        ],
        input_kind="array_only",
        demo=demo_preorder,
        trace_fn=trace_preorder,
    ),
    Case(
        id="cat-madp-b3-inorder-bst-sorted-emit",
        band="B3",
        kind="pattern",
        category_id="tree-dfs",
        meta_ids=list(_META_RC_ADT),
        title="Inorder BST sorted emit",
        problem=(
            "Inorder: left, visit, right. On a BST, emit is sorted ascending. "
            "CLI: BST-insert array a; return inorder keys."
        ),
        steps=[
            "Base: null → return",
            "Walk left subtree fully",
            "Visit (emit) between children",
            "Walk right subtree",
            "BST ⇒ nondecreasing emit",
        ],
        input_kind="array_only",
        demo=demo_inorder,
        trace_fn=trace_inorder,
    ),
    Case(
        id="cat-madp-b3-postorder-children-before-root",
        band="B3",
        kind="pattern",
        category_id="tree-dfs",
        meta_ids=list(_META_RC),
        title="Postorder children before root",
        problem=(
            "Postorder: left, right, then visit root. Useful when children must "
            "finish first (delete, height combine). CLI: BST from a → postorder."
        ),
        steps=[
            "Base: null → return",
            "Recurse both children first",
            "Visit only after both return",
            "Empty → []",
        ],
        input_kind="array_only",
        demo=demo_postorder,
        trace_fn=trace_postorder,
    ),
    Case(
        id="cat-madp-b3-explicit-stack-dfs-vs-call",
        band="B3",
        kind="pattern",
        category_id="tree-dfs",
        meta_ids=list(_META_RC_ADT),
        title="Explicit stack DFS vs call",
        problem=(
            "Iterative preorder via explicit list-stack equals recursive preorder. "
            "Push right then left so left pops first. CLI: BST from a → preorder_iter."
        ),
        steps=[
            "Seed stack with root if live",
            "Pop → emit",
            "Push right then left (LIFO ⇒ L first)",
            "Assert equals recursive preorder",
        ],
        input_kind="array_only",
        demo=demo_preorder_iter,
        trace_fn=trace_preorder_iter,
    ),
    Case(
        id="cat-madp-b3-path-root-to-node-back-pop",
        band="B3",
        kind="pattern",
        category_id="tree-dfs",
        meta_ids=list(_META_RC_PROC),
        title="Path root to node back-pop",
        problem=(
            "Path root→target via push on enter and back-pop on fail exit. "
            "CLI: BST from a, target x; return path list or [] if absent."
        ),
        steps=[
            "Append val on enter",
            "Hit target → keep path, success",
            "Try left then right",
            "On dead end: pop path frame",
            "Missing → [] (not None) for assertability",
        ],
        input_kind="array_x",
        demo=demo_path_to,
        trace_fn=trace_path_to,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-tree-dfs",
    band="B3",
    category_id="tree-dfs",
    title="Tree DFS",
    case_ids=[c.id for c in CASES],
    summary=(
        "Tree DFS: preorder/inorder/postorder, explicit-stack preorder, "
        "path root→node with back-pop. BST from insert sequence."
    ),
)
