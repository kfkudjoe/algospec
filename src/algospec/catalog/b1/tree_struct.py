"""Tree-struct B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/tree-struct/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Node types + structure helpers
# ---------------------------------------------------------------------------


class Node:
    """Binary tree node: two positional optional children."""

    def __init__(
        self,
        val: int,
        left: Node | None = None,
        right: Node | None = None,
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


class NNode:
    """N-ary node with ordered children list."""

    def __init__(
        self,
        val: int,
        children: list[NNode] | None = None,
    ) -> None:
        self.val = val
        self.children: list[NNode] = list(children) if children else []

    def add_child(self, child: NNode) -> None:
        self.children.append(child)

    def is_leaf(self) -> bool:
        return len(self.children) == 0


def has_left(n: Node | None) -> bool:
    return n is not None and n.left is not None


def has_right(n: Node | None) -> bool:
    return n is not None and n.right is not None


def mirror_shape(n: Node | None) -> Node | None:
    """Swap left/right recursively; proves chairs are distinct slots."""
    if n is None:
        return None
    return Node(n.val, mirror_shape(n.right), mirror_shape(n.left))


def bst_insert(root: Node | None, val: int) -> Node:
    """Insert val; ties go right (left = strictly smaller)."""
    if root is None:
        return Node(val)
    if val < root.val:
        root.left = bst_insert(root.left, val)
    else:
        root.right = bst_insert(root.right, val)
    return root


def bst_search(root: Node | None, val: int) -> bool:
    cur = root
    while cur is not None:
        if val == cur.val:
            return True
        if val < cur.val:
            cur = cur.left
        else:
            cur = cur.right
    return False


def inorder(root: Node | None) -> list[int]:
    if root is None:
        return []
    return inorder(root.left) + [root.val] + inorder(root.right)


def height(root: Node | None) -> int:
    """Node-count height: empty → 0; leaf → 1."""
    if root is None:
        return 0
    return 1 + max(height(root.left), height(root.right))


def size(root: Node | None) -> int:
    if root is None:
        return 0
    return 1 + size(root.left) + size(root.right)


def make_forest(n: int) -> list[int | None]:
    """n isolated roots: parent[i] is None for all i."""
    return [None] * n


def link(parent: list[int | None], child: int, p: int) -> None:
    """Make p the parent of child. Pre: child currently root; no self-loop."""
    if child == p:
        raise ValueError("self-parent forbidden")
    if parent[child] is not None:
        raise ValueError("child already has a parent")
    parent[child] = p


def roots(parent: list[int | None]) -> list[int]:
    return [i for i, p in enumerate(parent) if p is None]


def root_of(parent: list[int | None], i: int) -> int:
    """Walk parent pointers to root; detect cycle via step budget."""
    seen = 0
    while parent[i] is not None:
        i = parent[i]  # type: ignore[assignment]
        seen += 1
        if seen > len(parent):
            raise ValueError("cycle in parent map")
    return i


def preorder_nary(root: NNode | None) -> list[int]:
    if root is None:
        return []
    out = [root.val]
    for c in root.children:
        out.extend(preorder_nary(c))
    return out


def arity(root: NNode) -> int:
    return len(root.children)


def _left_spine(a: list[int]) -> Node | None:
    """Root a[0]; each next value is left child of previous."""
    if not a:
        return None
    root = Node(a[0])
    cur = root
    for v in a[1:]:
        cur.left = Node(v)
        cur = cur.left
    return root


def _right_spine_vals(n: Node | None) -> list[int]:
    out: list[int] = []
    cur = n
    while cur is not None:
        out.append(cur.val)
        if cur.left is not None:
            return []  # not a pure right spine
        cur = cur.right
    return out


# ---------------------------------------------------------------------------
# Pure solvers (CLI-friendly primaries)
# ---------------------------------------------------------------------------


def bst_search_insert_shape(a: list[int]) -> list[int]:
    """Insert sequence a into BST; return inorder keys."""
    r: Node | None = None
    for v in a:
        r = bst_insert(r, v)
    return inorder(r)


def height_size_observers(a: list[int]) -> int:
    """Build BST from a; return node-count height."""
    r: Node | None = None
    for v in a:
        r = bst_insert(r, v)
    return height(r)


def binary_node_left_right_contract(a: list[int]) -> bool:
    """Build left-spine from a; mirror; True iff right-spine values == a."""
    if not a:
        return True
    left = _left_spine(a)
    assert left is not None
    # left-only vs right-only chairs differ before mirror
    if len(a) > 1:
        assert has_left(left) and not has_right(left)
    m = mirror_shape(left)
    return _right_spine_vals(m) == a


def parent_pointer_forest(edges: list[int]) -> int:
    """Flat edge list [child, parent, ...]; return component root count.

    Nodes are 0..max(endpoint) inclusive. Odd trailing length is ignored.
    Empty edges → 0 roots.
    """
    if not edges:
        return 0
    pairs: list[tuple[int, int]] = []
    for i in range(0, len(edges) - 1, 2):
        pairs.append((edges[i], edges[i + 1]))
    if not pairs:
        return 0
    n = 0
    for c, p in pairs:
        if c > n:
            n = c
        if p > n:
            n = p
    n = n + 1
    parent = make_forest(n)
    for c, p in pairs:
        if parent[c] is None and c != p:
            link(parent, c, p)
    return len(roots(parent))


def parent_pointer_forest_n(n: int) -> int:
    """scalar_n path: KB demo edges on forest of size n (needs n >= 5)."""
    if n < 0:
        raise ValueError("n must be non-negative")
    parent = make_forest(n)
    if n >= 5:
        link(parent, 1, 0)
        link(parent, 2, 1)
        link(parent, 4, 3)
    elif n >= 2:
        link(parent, 1, 0)
    return len(roots(parent))


def nary_children_list_rep(a: list[int]) -> list[int]:
    """Root a[0] with ordered leaf children a[1:]; return preorder.

    Empty → []. Single → [a[0]].
    """
    if not a:
        return []
    root = NNode(a[0])
    for v in a[1:]:
        root.add_child(NNode(v))
    return preorder_nary(root)


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_bst_search_insert_shape(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    r: Node | None = None
    step = 0
    events.append(
        TraceEvent(step, {"val": None, "inorder": []}, "init")
    )
    for v in a:
        r = bst_insert(r, v)
        keys = inorder(r)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "val": v,
                    "inorder": list(keys),
                    "found": bst_search(r, v),
                },
                "insert · BST walk",
            )
        )
    return inorder(r), events


def trace_height_size_observers(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    r: Node | None = None
    step = 0
    events.append(
        TraceEvent(step, {"val": None, "height": 0, "size": 0}, "init")
    )
    for v in a:
        r = bst_insert(r, v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "val": v,
                    "height": height(r),
                    "size": size(r),
                },
                "insert · observers",
            )
        )
    return height(r), events


def trace_binary_node_left_right_contract(
    a: list[int],
) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"a": list(a), "left_spine": True, "ok": None},
            "init",
        )
    )
    if not a:
        events.append(TraceEvent(1, {"ok": True}, "empty → True"))
        return True, events
    left = _left_spine(a)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "root": a[0],
                "has_left": has_left(left),
                "has_right": has_right(left),
            },
            "build left spine",
        )
    )
    m = mirror_shape(left)
    vals = _right_spine_vals(m)
    ok = vals == a
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "mirror_right_vals": list(vals),
                "expected": list(a),
                "ok": ok,
            },
            "mirror · compare",
        )
    )
    return ok, events


def trace_parent_pointer_forest(
    edges: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"edge": None, "root_count": 0}, "init")
    )
    if not edges:
        return 0, events
    pairs: list[tuple[int, int]] = []
    for i in range(0, len(edges) - 1, 2):
        pairs.append((edges[i], edges[i + 1]))
    if not pairs:
        return 0, events
    n = 0
    for c, p in pairs:
        if c > n:
            n = c
        if p > n:
            n = p
    n = n + 1
    parent = make_forest(n)
    for c, p in pairs:
        note = "link"
        if parent[c] is not None or c == p:
            note = "skip"
        else:
            link(parent, c, p)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "child": c,
                    "parent": p,
                    "roots": roots(parent),
                    "root_count": len(roots(parent)),
                },
                note,
            )
        )
    return len(roots(parent)), events


def trace_nary_children_list_rep(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    if not a:
        events.append(TraceEvent(0, {"val": None, "preorder": []}, "empty"))
        return [], events
    root = NNode(a[0])
    events.append(
        TraceEvent(step, {"val": a[0], "arity": 0, "preorder": [a[0]]}, "root")
    )
    for v in a[1:]:
        root.add_child(NNode(v))
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "val": v,
                    "arity": arity(root),
                    "preorder": preorder_nary(root),
                },
                "add_child",
            )
        )
    return preorder_nary(root), events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_bst_search_insert_shape() -> list[int]:
    result = bst_search_insert_shape([5, 3, 7, 2, 4, 5])
    assert result == [2, 3, 4, 5, 5, 7]
    r: Node | None = None
    for v in (5, 3, 7, 2, 4, 5):
        r = bst_insert(r, v)
    assert r is not None and r.val == 5
    assert r.left is not None and r.left.val == 3
    assert r.right is not None and r.right.val == 7
    assert bst_search(r, 4) and bst_search(r, 5) and not bst_search(r, 9)
    keys = inorder(r)
    assert keys == sorted(keys)
    assert bst_search_insert_shape([]) == []
    assert bst_search_insert_shape([1]) == [1]
    return result


def demo_height_size_observers() -> int:
    # BST [5,3,7,2,4] → height 3
    result = height_size_observers([5, 3, 7, 2, 4])
    assert result == 3
    spine: Node | None = None
    for v in range(4):
        spine = Node(v, left=spine, right=None)
    assert size(spine) == 4 and height(spine) == 4
    bal = Node(1, Node(0), Node(2))
    assert size(bal) == 3 and height(bal) == 2
    heap_shape = Node(
        0,
        Node(1, Node(3), Node(4)),
        Node(2, Node(5), Node(6)),
    )
    assert size(heap_shape) == 7 and height(heap_shape) == 3
    assert height_size_observers([]) == 0
    assert height_size_observers([1]) == 1
    return result


def demo_binary_node_left_right_contract() -> bool:
    result = binary_node_left_right_contract([1, 2])
    assert result is True
    left_only = Node(1, left=Node(2), right=None)
    right_only = Node(1, left=None, right=Node(2))
    assert has_left(left_only) and not has_right(left_only)
    assert has_right(right_only) and not has_left(right_only)
    assert left_only.left is not None and left_only.left.val == 2
    assert right_only.right is not None and right_only.right.val == 2
    assert not has_left(None) and not has_right(None)
    m = mirror_shape(left_only)
    assert m is not None and has_right(m) and not has_left(m)
    assert m.right is not None and m.right.val == 2
    assert binary_node_left_right_contract([1, 2, 3]) is True
    assert binary_node_left_right_contract([]) is True
    assert binary_node_left_right_contract([9]) is True
    return result


def demo_parent_pointer_forest() -> int:
    # trees: 0<-1<-2 and 3<-4  → edges flat [1,0, 2,1, 4,3]
    result = parent_pointer_forest([1, 0, 2, 1, 4, 3])
    assert result == 2
    parent = make_forest(5)
    link(parent, 1, 0)
    link(parent, 2, 1)
    link(parent, 4, 3)
    assert roots(parent) == [0, 3]
    assert root_of(parent, 2) == 0
    assert root_of(parent, 4) == 3
    assert root_of(parent, 0) == 0
    try:
        link(parent, 1, 3)
        assert False, "must refuse second parent"
    except ValueError:
        pass
    edge_pairs = [(c, p) for c, p in enumerate(parent) if p is not None]
    assert set(edge_pairs) == {(1, 0), (2, 1), (4, 3)}
    assert parent_pointer_forest_n(5) == 2
    assert parent_pointer_forest([]) == 0
    return result


def demo_nary_children_list_rep() -> list[int]:
    result = nary_children_list_rep([0, 1, 2, 5])
    assert result == [0, 1, 2, 5]
    root = NNode(0)
    root.add_child(NNode(1))
    root.add_child(NNode(2, [NNode(3), NNode(4)]))
    root.add_child(NNode(5))
    assert arity(root) == 3
    assert root.children[1].val == 2
    assert preorder_nary(root) == [0, 1, 2, 3, 4, 5]
    assert root.children[0].is_leaf()
    assert not root.is_leaf()
    assert len(root.children) == 3 and root.children[2].val == 5
    assert nary_children_list_rep([]) == []
    assert nary_children_list_rep([7]) == [7]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_ADT_CONTRACT = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
]
_META_ADT_CONTRACT_INV = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-bst-search-insert-shape",
        band="B1",
        kind="pattern",
        category_id="tree-struct",
        meta_ids=list(_META_ADT_CONTRACT_INV),
        title="BST search/insert shape",
        problem=(
            "BST invariant: left subtree keys < node; right ≥ (ties go right). "
            "Search and insert follow the same compare walk. Return inorder."
        ),
        steps=[
            "Empty insert creates root",
            "Compare: go left if val < node.val else right",
            "Attach at first null chair",
            "Inorder keys non-decreasing",
        ],
        input_kind="array_only",
        demo=demo_bst_search_insert_shape,
        trace_fn=trace_bst_search_insert_shape,
    ),
    Case(
        id="cat-madp-b1-height-size-observers",
        band="B1",
        kind="pattern",
        category_id="tree-struct",
        meta_ids=list(_META_ADT_CONTRACT),
        title="Height/size observers",
        problem=(
            "Node-count height: empty → 0, leaf → 1, else 1 + max(child heights). "
            "Size = node count. CLI: build BST from a, return height."
        ),
        steps=[
            "Define empty base once (height 0)",
            "Recurse both children for height and size",
            "Size independent of balance",
            "Return height of BST built from insert order a",
        ],
        input_kind="array_only",
        demo=demo_height_size_observers,
        trace_fn=trace_height_size_observers,
    ),
    Case(
        id="cat-madp-b1-binary-node-left-right-contract",
        band="B1",
        kind="pattern",
        category_id="tree-struct",
        meta_ids=list(_META_ADT_CONTRACT),
        title="Binary node left/right contract",
        problem=(
            "Binary node has two positional optional children — left and right "
            "are different chairs. Mirror swaps chairs; proves independence."
        ),
        steps=[
            "Define Node(val, left=None, right=None)",
            "Build left-spine from array values",
            "mirror_shape swaps left/right recursively",
            "Return True iff mirrored right-spine values == a",
        ],
        input_kind="array_only",
        demo=demo_binary_node_left_right_contract,
        trace_fn=trace_binary_node_left_right_contract,
    ),
    Case(
        id="cat-madp-b1-parent-pointer-forest",
        band="B1",
        kind="pattern",
        category_id="tree-struct",
        meta_ids=list(_META_ADT_CONTRACT_INV),
        title="Parent-pointer forest",
        problem=(
            "Each node has ≤1 parent. A forest is a set of trees (multiple roots). "
            "CLI: flat edge list [child,parent,...] → component root count."
        ),
        steps=[
            "parent[i] = j or None; nodes 0..max endpoint",
            "link child under parent only if child is currently a root",
            "Discover roots: parent is None",
            "Return number of roots",
        ],
        input_kind="array_only",
        demo=demo_parent_pointer_forest,
        trace_fn=trace_parent_pointer_forest,
    ),
    Case(
        id="cat-madp-b1-nary-children-list-rep",
        band="B1",
        kind="pattern",
        category_id="tree-struct",
        meta_ids=list(_META_ADT_CONTRACT),
        title="N-ary children list rep",
        problem=(
            "N-ary node holds an ordered children: list[Node]. "
            "CLI: root a[0] with leaf children a[1:]; return preorder."
        ),
        steps=[
            "Node = value + children list (default empty)",
            "add_child appends in order",
            "Leaf iff len(children) == 0",
            "Preorder walks list left-to-right",
        ],
        input_kind="array_only",
        demo=demo_nary_children_list_rep,
        trace_fn=trace_nary_children_list_rep,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-tree-struct",
    band="B1",
    category_id="tree-struct",
    title="Tree struct",
    case_ids=[c.id for c in CASES],
    summary=(
        "Tree structure ADT: BST insert/inorder, height/size, binary left/right "
        "chairs + mirror, parent-pointer forest roots, n-ary children list."
    ),
)
