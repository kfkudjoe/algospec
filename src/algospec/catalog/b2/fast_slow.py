"""Fast-slow B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/fast-slow/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.

Oracle surface: solvers and trace_fn return bools / ints / value lists —
never Node objects (use to_list / .val / -1 sentinels).
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.listnode import Node, from_list, to_list, wire_cycle

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled fast/slow process)
# ---------------------------------------------------------------------------


def has_cycle(head: Node | None) -> bool:
    """Floyd cycle detect: True iff list has a cycle."""
    slow = head
    fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def has_cycle_vals(vals: list[int], cycle_at: int = -1) -> bool:
    """Value-list wrapper: build list (+ optional cycle) then detect."""
    head = wire_cycle(from_list(vals), cycle_at)
    return has_cycle(head)


def cycle_entry(head: Node | None) -> Node | None:
    """Return cycle entry node, or None if acyclic (Floyd phase-2)."""
    slow = head
    fast = head
    met: Node | None = None
    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
        if slow is fast:
            met = slow
            break
    if met is None:
        return None
    p = head
    q = met
    while p is not q:
        p = p.next  # type: ignore[union-attr]
        q = q.next  # type: ignore[union-attr]
    return p


def cycle_entry_vals(vals: list[int], cycle_at: int = -1) -> int:
    """Entry node value, or -1 if acyclic / empty."""
    head = wire_cycle(from_list(vals), cycle_at)
    ent = cycle_entry(head)
    return ent.val if ent is not None else -1


def middle_node(head: Node | None) -> Node | None:
    """Middle node: second middle when even count. Pre: acyclic."""
    slow = head
    fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
    return slow


def middle_val(vals: list[int]) -> int:
    """Middle node value; empty → -1."""
    m = middle_node(from_list(vals))
    return m.val if m is not None else -1


def remove_nth_from_end(head: Node | None, n: int) -> Node | None:
    """Remove nth node from end (1-based). Pre: 1 <= n <= length."""
    dummy = Node(0, head)
    fast: Node | None = dummy
    slow: Node | None = dummy
    for _ in range(n + 1):
        assert fast is not None
        fast = fast.next
    while fast is not None:
        assert slow is not None
        slow = slow.next
        fast = fast.next
    assert slow is not None and slow.next is not None
    slow.next = slow.next.next
    return dummy.next


def remove_nth(vals: list[int], n: int) -> list[int]:
    """Value-list wrapper: remove nth-from-end; return remaining values."""
    return to_list(remove_nth_from_end(from_list(vals), n))


def sum_sq_digits(x: int) -> int:
    """Sum of squares of decimal digits of x (non-negative)."""
    s = 0
    while x > 0:
        d = x % 10
        s += d * d
        x //= 10
    return s


def is_happy(n: int) -> bool:
    """True iff digit-square orbit reaches 1 (tortoise/hare on state)."""
    slow = n
    fast = sum_sq_digits(n)
    while slow != fast:
        if slow == 1 or fast == 1:
            return True
        slow = sum_sq_digits(slow)
        fast = sum_sq_digits(sum_sq_digits(fast))
    return slow == 1


# ---------------------------------------------------------------------------
# Trace steppers (build nodes inside; result = oracle primitive)
# ---------------------------------------------------------------------------


def _cursor_val(node: Node | None) -> int | None:
    return None if node is None else node.val


def trace_has_cycle_vals(
    vals: list[int], cycle_at: int = -1
) -> tuple[bool, list[TraceEvent]]:
    """Step tortoise–hare cycle detect on value list + cycle_at."""
    head = wire_cycle(from_list(vals), cycle_at)
    events: list[TraceEvent] = []
    slow = head
    fast = head
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "slow": _cursor_val(slow),
                "fast": _cursor_val(fast),
                "cycle_at": cycle_at,
            },
            "init",
        )
    )
    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
        step += 1
        if slow is fast:
            events.append(
                TraceEvent(
                    step,
                    {
                        "slow": _cursor_val(slow),
                        "fast": _cursor_val(fast),
                        "cycle_at": cycle_at,
                    },
                    "meet → cycle",
                )
            )
            return True, events
        events.append(
            TraceEvent(
                step,
                {
                    "slow": _cursor_val(slow),
                    "fast": _cursor_val(fast),
                    "cycle_at": cycle_at,
                },
                "advance 1/2",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "slow": _cursor_val(slow),
                "fast": _cursor_val(fast),
                "cycle_at": cycle_at,
            },
            "fast null → acyclic",
        )
    )
    return False, events


def trace_cycle_entry_vals(
    vals: list[int], cycle_at: int = -1
) -> tuple[int, list[TraceEvent]]:
    """Step Floyd detect + head-reset entry; result entry val or -1."""
    head = wire_cycle(from_list(vals), cycle_at)
    events: list[TraceEvent] = []
    slow = head
    fast = head
    met: Node | None = None
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "phase": 1,
                "slow": _cursor_val(slow),
                "fast": _cursor_val(fast),
                "p": None,
                "q": None,
            },
            "phase1 init",
        )
    )
    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
        step += 1
        if slow is fast:
            met = slow
            events.append(
                TraceEvent(
                    step,
                    {
                        "phase": 1,
                        "slow": _cursor_val(slow),
                        "fast": _cursor_val(fast),
                        "p": None,
                        "q": _cursor_val(met),
                    },
                    "meet",
                )
            )
            break
        events.append(
            TraceEvent(
                step,
                {
                    "phase": 1,
                    "slow": _cursor_val(slow),
                    "fast": _cursor_val(fast),
                    "p": None,
                    "q": None,
                },
                "advance 1/2",
            )
        )
    if met is None:
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": 1,
                    "slow": _cursor_val(slow),
                    "fast": _cursor_val(fast),
                    "p": None,
                    "q": None,
                },
                "no meet → -1",
            )
        )
        return -1, events

    p = head
    q = met
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": 2,
                "slow": _cursor_val(slow),
                "fast": _cursor_val(fast),
                "p": _cursor_val(p),
                "q": _cursor_val(q),
            },
            "phase2 reset p=head",
        )
    )
    while p is not q:
        p = p.next  # type: ignore[union-attr]
        q = q.next  # type: ignore[union-attr]
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": 2,
                    "slow": _cursor_val(slow),
                    "fast": _cursor_val(fast),
                    "p": _cursor_val(p),
                    "q": _cursor_val(q),
                },
                "both rate 1",
            )
        )
    assert p is not None
    return p.val, events


def trace_middle_val(vals: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step half-rate mid walk; result mid value or -1."""
    head = from_list(vals)
    events: list[TraceEvent] = []
    slow = head
    fast = head
    step = 0
    events.append(
        TraceEvent(
            step,
            {"slow": _cursor_val(slow), "fast": _cursor_val(fast)},
            "init",
        )
    )
    if head is None:
        return -1, events
    while fast is not None and fast.next is not None:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {"slow": _cursor_val(slow), "fast": _cursor_val(fast)},
                "advance 1/2",
            )
        )
    assert slow is not None
    return slow.val, events


def trace_remove_nth(
    vals: list[int], n: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step gap-n remove from end; result remaining value list."""
    head = from_list(vals)
    events: list[TraceEvent] = []
    dummy = Node(0, head)
    fast: Node | None = dummy
    slow: Node | None = dummy
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "n": n,
                "slow": "dummy",
                "fast": "dummy",
                "vals": list(vals),
            },
            "init dummy",
        )
    )
    for i in range(n + 1):
        assert fast is not None
        fast = fast.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "n": n,
                    "slow": "dummy" if slow is dummy else _cursor_val(slow),
                    "fast": _cursor_val(fast),
                    "vals": list(vals),
                },
                f"lead fast step {i + 1}/{n + 1}",
            )
        )
    while fast is not None:
        assert slow is not None
        slow = slow.next
        fast = fast.next
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "n": n,
                    "slow": "dummy" if slow is dummy else _cursor_val(slow),
                    "fast": _cursor_val(fast),
                    "vals": list(vals),
                },
                "joint walk",
            )
        )
    assert slow is not None and slow.next is not None
    victim = slow.next.val
    slow.next = slow.next.next
    out = to_list(dummy.next)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "n": n,
                "slow": "dummy" if slow is dummy else _cursor_val(slow),
                "fast": None,
                "victim": victim,
                "vals": out,
            },
            "unlink victim",
        )
    )
    return out, events


def trace_is_happy(n: int) -> tuple[bool, list[TraceEvent]]:
    """Step digit-square tortoise/hare; result bool."""
    events: list[TraceEvent] = []
    slow = n
    fast = sum_sq_digits(n)
    step = 0
    events.append(
        TraceEvent(step, {"slow": slow, "fast": fast}, "init slow=n fast=f(n)")
    )
    while slow != fast:
        if slow == 1 or fast == 1:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"slow": slow, "fast": fast},
                    "hit 1 early → happy",
                )
            )
            return True, events
        slow = sum_sq_digits(slow)
        fast = sum_sq_digits(sum_sq_digits(fast))
        step += 1
        events.append(
            TraceEvent(
                step,
                {"slow": slow, "fast": fast},
                "f(slow) / f(f(fast))",
            )
        )
    happy = slow == 1
    step += 1
    events.append(
        TraceEvent(
            step,
            {"slow": slow, "fast": fast},
            "meet → happy" if happy else "meet → unhappy cycle",
        )
    )
    return happy, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_has_cycle_vals() -> bool:
    assert has_cycle_vals([1, 2, 3], -1) is False
    assert has_cycle_vals([1, 2, 3], 1) is True  # 1→2→3→2
    assert has_cycle_vals([], -1) is False
    assert has_cycle_vals([0], 0) is True
    result = has_cycle_vals([1, 2, 3, 4], 2)
    assert result is True
    return result


def demo_cycle_entry_vals() -> int:
    # 0→1→2→3→4→2  entry val 2
    assert cycle_entry_vals([0, 1, 2, 3, 4], 2) == 2
    assert cycle_entry_vals([1, 2, 3], -1) == -1
    assert cycle_entry_vals([], -1) == -1
    result = cycle_entry_vals([0, 1, 2, 3, 4], 2)
    return result


def demo_middle_val() -> int:
    for vals in [[1], [1, 2], [1, 2, 3], [1, 2, 3, 4], [1, 2, 3, 4, 5]]:
        assert middle_val(vals) == vals[len(vals) // 2]
    assert middle_val([]) == -1
    result = middle_val([1, 2, 3, 4, 5])
    assert result == 3
    return result


def demo_remove_nth() -> list[int]:
    assert remove_nth([1, 2, 3, 4, 5], 2) == [1, 2, 3, 5]
    assert remove_nth([1], 1) == []
    assert remove_nth([1, 2], 2) == [2]
    result = remove_nth([1, 2, 3, 4, 5], 2)
    return result


def demo_is_happy() -> bool:
    assert is_happy(19) is True
    assert is_happy(2) is False
    assert is_happy(1) is True
    assert is_happy(7) is True
    assert is_happy(4) is False
    result = is_happy(19)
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
        id="cat-madp-b2-cycle-detect-meet-or-null",
        band="B2",
        kind="pattern",
        category_id="fast-slow",
        meta_ids=list(_META_MOTION_ADT),
        title="Cycle detect meet or null",
        problem=(
            "Detect whether a singly linked list has a cycle. "
            "Slow moves 1, fast moves 2. Meet ⇒ cycle; fast hits null ⇒ acyclic."
        ),
        steps=[
            "slow = fast = head",
            "While fast and fast.next: slow+=1, fast+=2",
            "If slow is fast → cycle True",
            "Exit loop → False",
            "Empty / unit (no self-loop): False",
        ],
        input_kind="list_cycle",
        demo=demo_has_cycle_vals,
        trace_fn=trace_has_cycle_vals,
    ),
    Case(
        id="cat-madp-b2-cycle-entry-reset-after-meet",
        band="B2",
        kind="pattern",
        category_id="fast-slow",
        meta_ids=list(_META_MOTION_ADT),
        title="Cycle entry reset after meet",
        problem=(
            "If list has a cycle, return the entry node value (first of the cycle); "
            "else -1. Phase 1: detect meet. Phase 2: reset one pointer to head; "
            "both advance rate 1 until equal."
        ),
        steps=[
            "Floyd until meet or null",
            "If no meet → -1",
            "p = head; q = meet; both ×1 until p is q",
            "That node is cycle entry",
            "Emit entry.val (oracle int, not Node)",
        ],
        input_kind="list_cycle",
        demo=demo_cycle_entry_vals,
        trace_fn=trace_cycle_entry_vals,
    ),
    Case(
        id="cat-madp-b2-middle-node-half-rate-stop",
        band="B2",
        kind="pattern",
        category_id="fast-slow",
        meta_ids=list(_META_MOTION_ADT),
        title="Middle node half-rate stop",
        problem=(
            "Return middle value of acyclic list. Odd: exact center. "
            "Even: second of the two middles. Empty → -1. Single pass, O(1) aux."
        ),
        steps=[
            "slow = fast = head",
            "While fast and fast.next: slow +=1, fast +=2",
            "When loop ends, slow is middle under second-mid policy",
            "Empty → -1; unit → head.val",
            "Oracle: vals[len//2]",
        ],
        input_kind="list_values",
        demo=demo_middle_val,
        trace_fn=trace_middle_val,
    ),
    Case(
        id="cat-madp-b2-remove-nth-gap-fast-first",
        band="B2",
        kind="pattern",
        category_id="fast-slow",
        meta_ids=list(_META_MOTION_ADT),
        title="Remove nth gap fast-first",
        problem=(
            "Remove the nth node from the end (1-based n). Dummy head; open gap "
            "of n between fast and slow; joint walk; unlink. Return remaining values."
        ),
        steps=[
            "dummy → head; fast = slow = dummy",
            "Advance fast n+1 steps (gap n to target)",
            "Advance both until fast is None",
            "slow.next = slow.next.next (delete)",
            "Return to_list(dummy.next)",
        ],
        input_kind="list_n",
        demo=demo_remove_nth,
        trace_fn=trace_remove_nth,
    ),
    Case(
        id="cat-madp-b2-happy-digit-tortoise-hare-state",
        band="B2",
        kind="pattern",
        category_id="fast-slow",
        meta_ids=list(_META_MOTION_INV),
        title="Happy digit tortoise-hare state",
        problem=(
            "A number is happy if iterating f(x)=sum of squares of digits reaches 1. "
            "Unhappy numbers cycle without 1. Tortoise/hare on integer state space."
        ),
        steps=[
            "Define f(x) via digit squares",
            "slow = n, fast = f(n)",
            "While slow ≠ fast: slow=f(slow), fast=f(f(fast))",
            "If meet at 1 → happy; else unhappy cycle",
            "Optional early exit if either hits 1",
        ],
        input_kind="scalar_n",
        demo=demo_is_happy,
        trace_fn=trace_is_happy,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-fast-slow",
    band="B2",
    category_id="fast-slow",
    title="Fast slow",
    case_ids=[c.id for c in CASES],
    summary=(
        "Rate duals on lists and state orbits: cycle detect/entry, mid, gap-n, "
        "happy digits. Pure-Python process demos; oracle primitives only."
    ),
)
