"""Linked-list ADT B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/linked-list/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.

Oracle surface: solvers and trace_fn return value lists —
never Node objects (build nodes inside; emit via to_list).
"""

from __future__ import annotations

from dataclasses import dataclass

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.listnode import Node, from_list, to_list

# ---------------------------------------------------------------------------
# Local doubly-linked node (not in util.listnode)
# ---------------------------------------------------------------------------


@dataclass
class DNode:
    """Doubly-linked list node."""

    val: int
    prev: DNode | None = None
    next: DNode | None = None


class DoublyList:
    """Minimal doubly list with O(1) unlink by node reference."""

    def __init__(self) -> None:
        self.head: DNode | None = None
        self.tail: DNode | None = None

    def append(self, val: int) -> DNode:
        node = DNode(val)
        if self.tail is None:
            self.head = self.tail = node
            return node
        node.prev = self.tail
        self.tail.next = node
        self.tail = node
        return node

    def unlink(self, node: DNode) -> None:
        """Unlink node in O(1). Pre: node is in this list."""
        left, right = node.prev, node.next
        if left is not None:
            left.next = right
        else:
            self.head = right
        if right is not None:
            right.prev = left
        else:
            self.tail = left
        node.prev = node.next = None

    def to_list(self) -> list[int]:
        out: list[int] = []
        cur = self.head
        while cur is not None:
            out.append(cur.val)
            cur = cur.next
        return out


class DummyList:
    """Singly list with dummy head (no payload on dummy)."""

    def __init__(self) -> None:
        self.dummy = Node(0)  # val unused on dummy

    def insert_after(self, pred: Node, val: int) -> Node:
        nxt = pred.next
        node = Node(val, nxt)
        pred.next = node
        return node

    def delete_after(self, pred: Node) -> int:
        victim = pred.next
        if victim is None:
            raise ValueError("delete_after: no successor")
        pred.next = victim.next
        victim.next = None
        return victim.val

    def to_list(self) -> list[int]:
        return to_list(self.dummy.next)


# ---------------------------------------------------------------------------
# Pure-Python solvers (value-list wrappers)
# ---------------------------------------------------------------------------


def reverse_list(vals: list[int]) -> list[int]:
    """In-place three-pointer reverse of singly list; return values."""
    head = from_list(vals)
    prev: Node | None = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    return to_list(prev)


def delete_value(vals: list[int], x: int) -> list[int]:
    """Delete first node with val==x (orphan-next-save); return remaining.

    Missing target → list unchanged.
    """
    head = from_list(vals)
    dummy = Node(0, head)
    pred = dummy
    cur = head
    while cur is not None:
        if cur.val == x:
            nxt = cur.next  # save before unlink
            pred.next = nxt
            cur.next = None
            return to_list(dummy.next)
        pred = cur
        cur = cur.next
    return to_list(dummy.next)


def splice_after_idx(vals: list[int], after_index: int, value: int) -> list[int]:
    """Splice ``value`` immediately after index ``after_index`` (0-based).

    Pre: 0 <= after_index < len(vals). O(n) find + O(1) rewire.
    CLI: list_lr with left=after_index, right=value.
    """
    n = len(vals)
    if n == 0:
        raise ValueError("splice_after_idx on empty list")
    if not (0 <= after_index < n):
        raise ValueError(
            f"after_index {after_index} out of range for length {n}"
        )
    head = from_list(vals)
    assert head is not None
    p: Node = head
    for _ in range(after_index):
        assert p.next is not None
        p = p.next
    node = Node(value)
    old = p.next
    node.next = old
    p.next = node
    return to_list(head)


def dummy_build(vals: list[int]) -> list[int]:
    """Build via DummyList inserts after tail; return sequence.

    CLI array_only: each value inserted in order after current tail.
    """
    L = DummyList()
    pred = L.dummy
    for v in vals:
        pred = L.insert_after(pred, v)
    return L.to_list()


def doubly_demo_unlink(vals: list[int]) -> list[int]:
    """Build doubly list from vals; unlink every middle node (not ends).

    n<=2 → identity. CLI array_only primary result is remaining values.
    """
    D = DoublyList()
    nodes: list[DNode] = []
    for v in vals:
        nodes.append(D.append(v))
    n = len(nodes)
    if n <= 2:
        return D.to_list()
    # unlink middles front-to-back (keep stable refs collected first)
    for i in range(1, n - 1):
        D.unlink(nodes[i])
    return D.to_list()


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def _cursor_val(node: Node | None) -> int | None:
    return None if node is None else node.val


def trace_reverse_list(vals: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step three-pointer reverse; emit values after each rewire."""
    events: list[TraceEvent] = []
    step = 0
    head = from_list(vals)
    prev: Node | None = None
    cur = head
    events.append(
        TraceEvent(
            step,
            {
                "prev": None,
                "cur": _cursor_val(cur),
                "nxt": _cursor_val(cur.next) if cur else None,
                "vals": to_list(cur),
            },
            "init",
        )
    )
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "prev": _cursor_val(prev),
                    "cur": _cursor_val(cur),
                    "nxt": _cursor_val(nxt.next) if nxt and nxt.next else (
                        _cursor_val(cur) if cur is not None else None
                    ),
                    "vals_rev_prefix": to_list(prev),
                },
                "rewire cur→prev; advance",
            )
        )
    return to_list(prev), events


def trace_delete_value(
    vals: list[int], x: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step first-hit delete with saved next before unlink."""
    events: list[TraceEvent] = []
    step = 0
    head = from_list(vals)
    dummy = Node(0, head)
    pred = dummy
    cur = head
    events.append(
        TraceEvent(
            step,
            {
                "x": x,
                "pred": "dummy",
                "cur": _cursor_val(cur),
                "saved_nxt": None,
                "vals": to_list(dummy.next),
            },
            "init dummy",
        )
    )
    while cur is not None:
        if cur.val == x:
            nxt = cur.next
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "x": x,
                        "pred": "dummy" if pred is dummy else pred.val,
                        "cur": cur.val,
                        "saved_nxt": _cursor_val(nxt),
                        "vals": to_list(dummy.next),
                    },
                    "saved_next_then_rewire",
                )
            )
            pred.next = nxt
            cur.next = None
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "x": x,
                        "pred": "dummy" if pred is dummy else pred.val,
                        "cur": None,
                        "saved_nxt": _cursor_val(nxt),
                        "vals": to_list(dummy.next),
                    },
                    "unlinked",
                )
            )
            return to_list(dummy.next), events
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "pred": "dummy" if pred is dummy else pred.val,
                    "cur": cur.val,
                    "saved_nxt": None,
                    "vals": to_list(dummy.next),
                },
                "compare miss; advance",
            )
        )
        pred = cur
        cur = cur.next
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "x": x,
                "pred": "dummy" if pred is dummy else pred.val,
                "cur": None,
                "saved_nxt": None,
                "vals": to_list(dummy.next),
            },
            "target_absent",
        )
    )
    return to_list(dummy.next), events


def trace_splice_after_idx(
    vals: list[int], after_index: int, value: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step walk to index then O(1) splice."""
    events: list[TraceEvent] = []
    step = 0
    n = len(vals)
    events.append(
        TraceEvent(
            step,
            {
                "after_index": after_index,
                "value": value,
                "i": None,
                "vals": list(vals),
            },
            "init",
        )
    )
    if n == 0:
        raise ValueError("splice_after_idx on empty list")
    if not (0 <= after_index < n):
        raise ValueError(
            f"after_index {after_index} out of range for length {n}"
        )
    head = from_list(vals)
    assert head is not None
    p: Node = head
    for i in range(after_index):
        assert p.next is not None
        p = p.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "after_index": after_index,
                    "value": value,
                    "i": i + 1,
                    "p": p.val,
                    "vals": to_list(head),
                },
                "walk",
            )
        )
    node = Node(value)
    old = p.next
    node.next = old
    p.next = node
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "after_index": after_index,
                "value": value,
                "i": after_index,
                "p": p.val,
                "old_next": _cursor_val(old),
                "vals": to_list(head),
            },
            "splice O(1)",
        )
    )
    return to_list(head), events


def trace_dummy_build(vals: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step DummyList inserts after advancing tail pred."""
    events: list[TraceEvent] = []
    step = 0
    L = DummyList()
    pred = L.dummy
    events.append(
        TraceEvent(
            step, {"v": None, "vals": L.to_list()}, "init dummy"
        )
    )
    for v in vals:
        pred = L.insert_after(pred, v)
        step += 1
        events.append(
            TraceEvent(
                step, {"v": v, "vals": L.to_list()}, "insert_after tail"
            )
        )
    return L.to_list(), events


def trace_doubly_demo_unlink(
    vals: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step append all then unlink middles."""
    events: list[TraceEvent] = []
    step = 0
    D = DoublyList()
    nodes: list[DNode] = []
    events.append(
        TraceEvent(step, {"op": "init", "vals": []}, "init empty doubly")
    )
    for v in vals:
        nodes.append(D.append(v))
        step += 1
        events.append(
            TraceEvent(
                step, {"op": "append", "v": v, "vals": D.to_list()}, "append"
            )
        )
    n = len(nodes)
    if n <= 2:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"op": "identity", "vals": D.to_list()},
                "n<=2 no middle unlink",
            )
        )
        return D.to_list(), events
    for i in range(1, n - 1):
        D.unlink(nodes[i])
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "op": "unlink",
                    "v": nodes[i].val,
                    "i": i,
                    "vals": D.to_list(),
                },
                "unlink middle",
            )
        )
    return D.to_list(), events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_reverse_list() -> list[int]:
    for src in [[], [1], [1, 2, 3, 4]]:
        assert reverse_list(src) == list(reversed(src))
    result = reverse_list([1, 2, 3, 4])
    assert result == [4, 3, 2, 1]
    n = Node(7)
    assert reverse_list([7]) == [7]
    # node identity on unit
    from algospec.util.listnode import from_list as fl, to_list as tl

    h = fl([7])
    assert h is not None
    prev: Node | None = None
    cur: Node | None = h
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    assert prev is h and prev.next is None
    assert tl(prev) == [7]
    return result


def demo_delete_value() -> list[int]:
    result = delete_value([1, 2, 3, 4], 3)
    assert result == [1, 2, 4]
    assert delete_value([1, 2], 9) == [1, 2]
    assert delete_value([1, 2, 3], 1) == [2, 3]
    assert delete_value([1, 2, 3], 3) == [1, 2]
    assert delete_value([], 1) == []
    assert delete_value([5], 5) == []
    # trace discipline: saved next present
    _, events = trace_delete_value([1, 2, 3, 4], 3)
    notes = [e.note for e in events]
    assert "saved_next_then_rewire" in notes
    return result


def demo_splice_after_idx() -> list[int]:
    result = splice_after_idx([1, 3], 0, 2)
    assert result == [1, 2, 3]
    assert splice_after_idx([1, 2, 3], 2, 4) == [1, 2, 3, 4]
    assert splice_after_idx([1, 2, 3, 4], 0, 9) == [1, 9, 2, 3, 4]
    try:
        splice_after_idx([], 0, 1)
        assert False, "expected ValueError"
    except ValueError:
        pass
    try:
        splice_after_idx([1, 2], 5, 0)
        assert False, "expected ValueError"
    except ValueError:
        pass
    return result


def demo_dummy_build() -> list[int]:
    # CLI primary: sequential inserts
    result = dummy_build([10, 20, 30])
    assert result == [10, 20, 30]
    assert dummy_build([]) == []
    assert dummy_build([7]) == [7]
    # full insert/delete contract from KB
    L = DummyList()
    a = L.insert_after(L.dummy, 10)
    b = L.insert_after(a, 20)
    L.insert_after(b, 30)
    assert L.to_list() == [10, 20, 30]
    assert L.delete_after(a) == 20
    assert L.to_list() == [10, 30]
    assert L.delete_after(L.dummy) == 10
    assert L.to_list() == [30]
    assert L.delete_after(L.dummy) == 30
    assert L.to_list() == []
    try:
        L.delete_after(L.dummy)
        assert False
    except ValueError:
        pass
    return result


def demo_doubly_demo_unlink() -> list[int]:
    result = doubly_demo_unlink([1, 2, 3])
    assert result == [1, 3]
    assert doubly_demo_unlink([1, 2, 3, 4, 5]) == [1, 5]
    assert doubly_demo_unlink([1]) == [1]
    assert doubly_demo_unlink([1, 2]) == [1, 2]
    assert doubly_demo_unlink([]) == []
    # full sequential unlink contract
    D = DoublyList()
    a, b, c = D.append(1), D.append(2), D.append(3)
    assert D.to_list() == [1, 2, 3]
    D.unlink(b)
    assert D.to_list() == [1, 3] and a.next is c and c.prev is a
    D.unlink(a)
    assert D.to_list() == [3] and D.head is c and D.tail is c
    D.unlink(c)
    assert D.to_list() == [] and D.head is None and D.tail is None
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
        id="cat-madp-b1-reverse-singly-three-ptr",
        band="B1",
        kind="pattern",
        category_id="linked-list",
        meta_ids=list(_META_ADT_INV),
        title="Reverse singly three-ptr",
        problem=(
            "Reverse an acyclic singly list in place with three pointers "
            "(prev, cur, nxt). Same node objects; return new head as value list."
        ),
        steps=[
            "prev=None; cur=head",
            "Save nxt = cur.next before overwrite",
            "cur.next = prev; advance prev,cur",
            "Return prev as new head (value list)",
            "Invariant: prev chain is reverse of processed prefix",
        ],
        input_kind="list_values",
        demo=demo_reverse_list,
        trace_fn=trace_reverse_list,
    ),
    Case(
        id="cat-madp-b1-orphan-next-save-trace",
        band="B1",
        kind="pattern",
        category_id="linked-list",
        meta_ids=list(_META_ADT_INV),
        title="Orphan next save trace",
        problem=(
            "Delete the first node with value x. Must save successor before "
            "rewiring pred.next — otherwise the rest of the list is orphaned."
        ),
        steps=[
            "dummy → head; pred trails cur",
            "On hit: nxt = cur.next (save)",
            "pred.next = nxt; orphan cur",
            "Miss → list unchanged",
            "Emit remaining values",
        ],
        input_kind="list_x",
        demo=demo_delete_value,
        trace_fn=trace_delete_value,
    ),
    Case(
        id="cat-madp-b1-splice-after-node-o1",
        band="B1",
        kind="pattern",
        category_id="linked-list",
        meta_ids=list(_META_ADT),
        title="Splice after node O(1)",
        problem=(
            "Given a live predecessor at after_index, splice a new value "
            "immediately after it in O(1) rewire. CLI: list_lr left=index, "
            "right=value."
        ),
        steps=[
            "Walk to node at after_index",
            "old = p.next",
            "node.next = old; p.next = node",
            "Order matters: set node.next before or via temp",
            "Emit full value list",
        ],
        input_kind="list_lr",
        demo=demo_splice_after_idx,
        trace_fn=trace_splice_after_idx,
    ),
    Case(
        id="cat-madp-b1-dummy-head-insert-delete",
        band="B1",
        kind="pattern",
        category_id="linked-list",
        meta_ids=list(_META_ADT),
        title="Dummy head insert delete",
        problem=(
            "Singly list with dummy head unifies empty and mid ops. "
            "insert_after / delete_after share one rewire path. CLI builds "
            "from array via sequential inserts."
        ),
        steps=[
            "dummy next is public sequence head",
            "insert_after(pred,v): pred → new → old_next",
            "delete_after(pred): unlink pred.next (save first)",
            "Empty list: pred = dummy for both ops",
            "Emit value list after inserts",
        ],
        input_kind="array_only",
        demo=demo_dummy_build,
        trace_fn=trace_dummy_build,
    ),
    Case(
        id="cat-madp-b1-doubly-unlink-by-node",
        band="B1",
        kind="pattern",
        category_id="linked-list",
        meta_ids=list(_META_ADT),
        title="Doubly unlink by node",
        problem=(
            "Doubly list supports O(1) unlink given the node: bridge "
            "left/right and clear ends. CLI: append vals then unlink middles."
        ),
        steps=[
            "Append all values; keep node refs",
            "For each middle node: left.next=right; right.prev=left",
            "Update head/tail when ends move",
            "Orphan node.prev/next",
            "Emit remaining values",
        ],
        input_kind="array_only",
        demo=demo_doubly_demo_unlink,
        trace_fn=trace_doubly_demo_unlink,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-linked-list",
    band="B1",
    category_id="linked-list",
    title="Linked list",
    case_ids=[c.id for c in CASES],
    summary=(
        "Linked-list ADT: three-ptr reverse, orphan-next delete, O(1) splice, "
        "dummy-head insert/delete, doubly unlink. Oracle value lists only."
    ),
)
