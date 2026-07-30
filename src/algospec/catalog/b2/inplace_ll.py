"""In-place linked-list B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/inplace-ll/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.

Oracle surface: solvers and trace_fn return value lists / primitives —
never Node objects (build nodes inside; emit via to_list).
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.listnode import Node, from_list, to_list

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled pointer rewire; value-list wrappers)
# ---------------------------------------------------------------------------


def remove_elements(vals: list[int], x: int) -> list[int]:
    """Unlink all nodes with value == x; return remaining values."""
    head = from_list(vals)
    dummy = Node(0, head)
    prev = dummy
    cur = head
    while cur is not None:
        if cur.val == x:
            prev.next = cur.next
        else:
            prev = cur
        cur = cur.next
    return to_list(dummy.next)


def reverse_k_group(vals: list[int], k: int) -> list[int]:
    """Reverse every contiguous group of exactly k nodes; trailing <k identity."""
    head = from_list(vals)
    if head is None or k <= 1:
        return list(vals)

    dummy = Node(0, head)
    prev_tail = dummy

    while True:
        probe: Node | None = prev_tail
        for _ in range(k):
            assert probe is not None
            probe = probe.next
            if probe is None:
                return to_list(dummy.next)

        group_start = prev_tail.next
        cur = group_start
        rev: Node | None = None
        for _ in range(k):
            assert cur is not None
            nxt = cur.next
            cur.next = rev
            rev = cur
            cur = nxt

        prev_tail.next = rev
        assert group_start is not None
        group_start.next = cur
        prev_tail = group_start


def reverse_between(vals: list[int], left: int, right: int) -> list[int]:
    """Reverse sublist positions left..right (1-based inclusive)."""
    head = from_list(vals)
    if head is None or left == right:
        return list(vals)

    dummy = Node(0, head)
    prev: Node | None = dummy
    for _ in range(left - 1):
        assert prev is not None
        prev = prev.next

    assert prev is not None
    seg_head = prev.next
    cur = seg_head
    rev: Node | None = None
    for _ in range(right - left + 1):
        assert cur is not None
        nxt = cur.next
        cur.next = rev
        rev = cur
        cur = nxt

    prev.next = rev
    assert seg_head is not None
    seg_head.next = cur
    return to_list(dummy.next)


def reverse_list(head: Node | None) -> Node | None:
    """Full reverse; return new head. Pre: acyclic."""
    prev: Node | None = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    return prev


def reorder_list(vals: list[int]) -> list[int]:
    """In-place L0→Ln→L1→Ln-1… reorder; return value list."""
    head = from_list(vals)
    if head is None or head.next is None or head.next.next is None:
        return list(vals)

    slow: Node | None = head
    fast: Node | None = head
    while (
        fast is not None
        and fast.next is not None
        and fast.next.next is not None
    ):
        assert slow is not None
        slow = slow.next
        fast = fast.next.next

    assert slow is not None
    second = slow.next
    slow.next = None
    second = reverse_list(second)

    first: Node | None = head
    while second is not None:
        assert first is not None
        fn, sn = first.next, second.next
        first.next = second
        second.next = fn
        first, second = fn, sn
    return to_list(head)


def swap_pairs(vals: list[int]) -> list[int]:
    """Swap every two adjacent nodes by rewiring; odd tail identity."""
    head = from_list(vals)
    dummy = Node(0, head)
    prev = dummy
    while prev.next is not None and prev.next.next is not None:
        a = prev.next
        b = a.next
        assert b is not None
        rest = b.next
        prev.next = b
        b.next = a
        a.next = rest
        prev = a
    return to_list(dummy.next)


# ---------------------------------------------------------------------------
# Trace steppers (build nodes inside; result = value list)
# ---------------------------------------------------------------------------


def _cursor_val(node: Node | None) -> int | None:
    return None if node is None else node.val


def trace_remove_elements(
    vals: list[int], x: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step dummy-head value unlink; result remaining values."""
    head = from_list(vals)
    events: list[TraceEvent] = []
    dummy = Node(0, head)
    prev = dummy
    cur = head
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "x": x,
                "prev": "dummy",
                "cur": _cursor_val(cur),
                "vals": to_list(dummy.next),
            },
            "init",
        )
    )
    while cur is not None:
        if cur.val == x:
            prev.next = cur.next
            note = "unlink"
        else:
            prev = cur
            note = "keep prev=cur"
        cur = cur.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "x": x,
                    "prev": "dummy" if prev is dummy else _cursor_val(prev),
                    "cur": _cursor_val(cur),
                    "vals": to_list(dummy.next),
                },
                note,
            )
        )
    return to_list(dummy.next), events


def trace_reverse_k_group(
    vals: list[int], k: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step count→reverse→rewire k-groups; result value list.

    ``k`` is the group size (CLI list_n passes n-as-k).
    """
    events: list[TraceEvent] = []
    head = from_list(vals)
    step = 0
    if head is None or k <= 1:
        out = list(vals)
        events.append(
            TraceEvent(
                step,
                {"k": k, "vals": out, "group": None},
                "identity (empty or k<=1)",
            )
        )
        return out, events

    dummy = Node(0, head)
    prev_tail = dummy
    group_i = 0
    events.append(
        TraceEvent(
            step,
            {"k": k, "vals": to_list(dummy.next), "group": group_i},
            "init dummy",
        )
    )

    while True:
        probe: Node | None = prev_tail
        for _ in range(k):
            assert probe is not None
            probe = probe.next
            if probe is None:
                out = to_list(dummy.next)
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"k": k, "vals": out, "group": group_i},
                        "incomplete group → stop",
                    )
                )
                return out, events

        group_start = prev_tail.next
        cur = group_start
        rev: Node | None = None
        for j in range(k):
            assert cur is not None
            nxt = cur.next
            cur.next = rev
            rev = cur
            cur = nxt
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "k": k,
                        "group": group_i,
                        "rev_head": _cursor_val(rev),
                        "next_group": _cursor_val(cur),
                        "vals": None,
                        "phase": "reverse",
                        "i": j,
                    },
                    f"reverse step {j + 1}/{k}",
                )
            )

        prev_tail.next = rev
        assert group_start is not None
        group_start.next = cur
        prev_tail = group_start
        group_i += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "k": k,
                    "group": group_i - 1,
                    "vals": to_list(dummy.next),
                    "phase": "rewire",
                },
                "rewire group done",
            )
        )


def trace_reverse_between(
    vals: list[int], left: int, right: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step segment reverse left..right; result value list."""
    events: list[TraceEvent] = []
    head = from_list(vals)
    step = 0
    if head is None or left == right:
        out = list(vals)
        events.append(
            TraceEvent(
                step,
                {"left": left, "right": right, "vals": out},
                "identity",
            )
        )
        return out, events

    dummy = Node(0, head)
    prev: Node | None = dummy
    for i in range(left - 1):
        assert prev is not None
        prev = prev.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "left": left,
                    "right": right,
                    "prev": _cursor_val(prev),
                    "vals": to_list(dummy.next),
                },
                f"walk to left-1 ({i + 1}/{left - 1})",
            )
        )

    assert prev is not None
    seg_head = prev.next
    cur = seg_head
    rev: Node | None = None
    length = right - left + 1
    for j in range(length):
        assert cur is not None
        nxt = cur.next
        cur.next = rev
        rev = cur
        cur = nxt
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "left": left,
                    "right": right,
                    "rev_head": _cursor_val(rev),
                    "cur": _cursor_val(cur),
                    "vals": None,
                },
                f"reverse {j + 1}/{length}",
            )
        )

    prev.next = rev
    assert seg_head is not None
    seg_head.next = cur
    out = to_list(dummy.next)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"left": left, "right": right, "vals": out},
            "rewire outer",
        )
    )
    return out, events


def trace_reorder_list(vals: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step mid-split → reverse second → zip merge; result value list."""
    events: list[TraceEvent] = []
    head = from_list(vals)
    step = 0
    events.append(
        TraceEvent(step, {"phase": "init", "vals": list(vals)}, "init")
    )
    if head is None or head.next is None or head.next.next is None:
        return list(vals), events

    slow: Node | None = head
    fast: Node | None = head
    while (
        fast is not None
        and fast.next is not None
        and fast.next.next is not None
    ):
        assert slow is not None
        slow = slow.next
        fast = fast.next.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "mid",
                    "slow": _cursor_val(slow),
                    "fast": _cursor_val(fast),
                },
                "mid advance",
            )
        )

    assert slow is not None
    second = slow.next
    slow.next = None
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "split",
                "first_tail": _cursor_val(slow),
                "second_head": _cursor_val(second),
            },
            "cut mid",
        )
    )

    second = reverse_list(second)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "reverse", "second_head": _cursor_val(second)},
            "reversed second half",
        )
    )

    first: Node | None = head
    while second is not None:
        assert first is not None
        fn, sn = first.next, second.next
        first.next = second
        second.next = fn
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "merge",
                    "first": _cursor_val(fn),
                    "second": _cursor_val(sn),
                    "vals": to_list(head),
                },
                "zip pair",
            )
        )
        first, second = fn, sn

    out = to_list(head)
    step += 1
    events.append(
        TraceEvent(step, {"phase": "done", "vals": out}, "done")
    )
    return out, events


def trace_swap_pairs(vals: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step adjacent pair rewire; result value list."""
    events: list[TraceEvent] = []
    head = from_list(vals)
    dummy = Node(0, head)
    prev = dummy
    step = 0
    events.append(
        TraceEvent(
            step,
            {"prev": "dummy", "vals": to_list(dummy.next)},
            "init",
        )
    )
    pair_i = 0
    while prev.next is not None and prev.next.next is not None:
        a = prev.next
        b = a.next
        assert b is not None
        rest = b.next
        prev.next = b
        b.next = a
        a.next = rest
        prev = a
        pair_i += 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "pair": pair_i,
                    "a": a.val,
                    "b": b.val,
                    "prev": _cursor_val(prev),
                    "vals": to_list(dummy.next),
                },
                "swap pair",
            )
        )
    out = to_list(dummy.next)
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_remove_elements() -> list[int]:
    for src, v, exp in [
        ([1, 2, 6, 3, 4, 5, 6], 6, [1, 2, 3, 4, 5]),
        ([7, 7, 7], 7, []),
        ([1, 2, 3], 4, [1, 2, 3]),
        ([], 1, []),
        ([1], 1, []),
        ([1, 1, 2, 1], 1, [2]),
    ]:
        assert remove_elements(src, v) == exp
    result = remove_elements([1, 2, 6, 3, 4, 5, 6], 6)
    return result


def demo_reverse_k_group() -> list[int]:
    def expect(a: list[int], k: int) -> list[int]:
        out = list(a)
        n = len(out)
        i = 0
        while i + k <= n:
            out[i : i + k] = reversed(out[i : i + k])
            i += k
        return out

    for src, k in [
        ([1, 2, 3, 4, 5], 2),
        ([1, 2, 3, 4, 5], 3),
        ([1, 2, 3, 4], 4),
        ([1], 1),
        ([1, 2], 3),
    ]:
        assert reverse_k_group(src, k) == expect(src, k)
    result = reverse_k_group([1, 2, 3, 4, 5], 2)
    assert result == [2, 1, 4, 3, 5]
    return result


def demo_reverse_between() -> list[int]:
    def expect(a: list[int], left: int, right: int) -> list[int]:
        out = list(a)
        lo, hi = left - 1, right
        out[lo:hi] = reversed(out[lo:hi])
        return out

    for src, L, R in [
        ([1, 2, 3, 4, 5], 2, 4),
        ([1, 2, 3], 1, 3),
        ([5], 1, 1),
        ([1, 2, 3, 4], 1, 2),
    ]:
        assert reverse_between(src, L, R) == expect(src, L, R)
    result = reverse_between([1, 2, 3, 4, 5], 2, 4)
    assert result == [1, 4, 3, 2, 5]
    return result


def demo_reorder_list() -> list[int]:
    def expect(a: list[int]) -> list[int]:
        out: list[int] = []
        i, j = 0, len(a) - 1
        toggle = True
        while i <= j:
            if toggle:
                out.append(a[i])
                i += 1
            else:
                out.append(a[j])
                j -= 1
            toggle = not toggle
        return out

    for src in [[], [1], [1, 2], [1, 2, 3], [1, 2, 3, 4], [1, 2, 3, 4, 5]]:
        assert reorder_list(src) == expect(src)
    result = reorder_list([1, 2, 3, 4, 5])
    assert result == [1, 5, 2, 4, 3]
    return result


def demo_swap_pairs() -> list[int]:
    def expect(a: list[int]) -> list[int]:
        out = list(a)
        for i in range(0, len(out) - 1, 2):
            out[i], out[i + 1] = out[i + 1], out[i]
        return out

    for src in [[], [1], [1, 2], [1, 2, 3], [1, 2, 3, 4], [1, 2, 3, 4, 5]]:
        assert swap_pairs(src) == expect(src)
    result = swap_pairs([1, 2, 3, 4])
    assert result == [2, 1, 4, 3]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_MOTION_INV = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-reverse-singly-three-ptr-segment",
        band="B2",
        kind="pattern",
        category_id="inplace-ll",
        meta_ids=list(_META_MOTION_INV),
        title="Reverse singly three-ptr segment",
        problem=(
            "Reverse the contiguous segment of a singly list from 1-based positions "
            "left..right in place with three pointers. Outer order intact; O(1) aux."
        ),
        steps=[
            "Dummy head; walk prev to node before left",
            "seg_head = prev.next; reverse right-left+1 steps",
            "prev.next = new segment head; old seg_head.next = remainder",
            "Return to_list(dummy.next)",
            "Identity when left == right or empty",
        ],
        input_kind="list_lr",
        demo=demo_reverse_between,
        trace_fn=trace_reverse_between,
    ),
    Case(
        id="cat-madp-b2-reverse-k-group-phase-rewire",
        band="B2",
        kind="pattern",
        category_id="inplace-ll",
        meta_ids=list(_META_MOTION_INV),
        title="Reverse k-group phase rewire",
        problem=(
            "Reverse nodes in groups of exactly k. Incomplete trailing group is "
            "identity. Phases: count k → reverse group → rewire prev_tail → advance."
        ),
        steps=[
            "From group head, walk k steps; if short, stop",
            "Three-ptr reverse exactly k nodes",
            "prev_tail → new head; old head → next group",
            "prev_tail = old head; advance",
            "Return to_list(dummy.next)",
        ],
        input_kind="list_n",
        demo=demo_reverse_k_group,
        trace_fn=trace_reverse_k_group,
    ),
    Case(
        id="cat-madp-b2-split-mid-reverse-second-merge",
        band="B2",
        kind="pattern",
        category_id="inplace-ll",
        meta_ids=list(_META_MOTION_INV),
        title="Split mid reverse second merge",
        problem=(
            "Reorder list as L0→Ln→L1→Ln-1→…. Phases: fast-slow mid split → reverse "
            "second half → alternate merge. Same nodes; O(1) aux."
        ),
        steps=[
            "slow/fast from head; when fast ends, slow at mid",
            "cut: second = slow.next; slow.next = None",
            "reverse second half three-ptr",
            "merge: alternate take from first then second",
            "Return to_list(head)",
        ],
        input_kind="list_values",
        demo=demo_reorder_list,
        trace_fn=trace_reorder_list,
    ),
    Case(
        id="cat-madp-b2-swap-adjacent-pairs-rewire",
        band="B2",
        kind="pattern",
        category_id="inplace-ll",
        meta_ids=list(_META_MOTION_INV),
        title="Swap adjacent pairs rewire",
        problem=(
            "Swap every two adjacent nodes by pointer rewire (not value exchange). "
            "Odd leftover stays. Dummy head unifies empty/head cases."
        ),
        steps=[
            "dummy → head; prev = dummy",
            "While prev.next and prev.next.next: a,b = pair",
            "prev.next=b; a.next=b.next; b.next=a; prev=a",
            "Return to_list(dummy.next)",
            "Invariant: all pairs before prev are swapped",
        ],
        input_kind="list_values",
        demo=demo_swap_pairs,
        trace_fn=trace_swap_pairs,
    ),
    Case(
        id="cat-madp-b2-dummy-head-unlink-by-value-scan",
        band="B2",
        kind="pattern",
        category_id="inplace-ll",
        meta_ids=list(_META_MOTION_INV),
        title="Dummy-head unlink by value scan",
        problem=(
            "Remove every node whose value equals x using a dummy head and scan "
            "pair (prev, cur). One path for head and mid. Return remaining values."
        ),
        steps=[
            "dummy.next = head; prev = dummy; cur = head",
            "If cur.val == x: prev.next = cur.next else prev = cur",
            "Always cur = cur.next",
            "Return to_list(dummy.next)",
            "Invariant: no deleted x in prefix ending at prev",
        ],
        input_kind="list_x",
        demo=demo_remove_elements,
        trace_fn=trace_remove_elements,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-inplace-ll",
    band="B2",
    category_id="inplace-ll",
    title="Inplace ll",
    case_ids=[c.id for c in CASES],
    summary=(
        "In-place singly-list rewires: segment reverse, k-group, split-merge, "
        "pair swap, value unlink. Oracle value lists only."
    ),
)
