"""Stack/queue ADT B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/stack-queue/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# ADT implementations (hand-rolled; no collections.deque)
# ---------------------------------------------------------------------------


class ListStack:
    """Stack ADT: LIFO; top at end of internal list."""

    def __init__(self) -> None:
        self._a: list[int] = []

    def push(self, x: int) -> None:
        self._a.append(x)

    def pop(self) -> int:
        if not self._a:
            raise IndexError("pop from empty stack")
        return self._a.pop()

    def peek(self) -> int:
        if not self._a:
            raise IndexError("peek empty stack")
        return self._a[-1]

    def is_empty(self) -> bool:
        return len(self._a) == 0

    def size(self) -> int:
        return len(self._a)


class StrictStack:
    """Stack with named refuse policy on empty pop."""

    def __init__(self) -> None:
        self._a: list[int] = []

    def push(self, x: int) -> None:
        self._a.append(x)

    def pop(self) -> int:
        if not self._a:
            raise IndexError("empty stack pop refused")
        return self._a.pop()

    def is_empty(self) -> bool:
        return not self._a


class StrictQueue:
    """Queue with named refuse policy on empty dequeue (list front)."""

    def __init__(self) -> None:
        self._a: list[int] = []

    def enqueue(self, x: int) -> None:
        self._a.append(x)

    def dequeue(self) -> int:
        if not self._a:
            raise IndexError("empty queue dequeue refused")
        return self._a.pop(0)

    def is_empty(self) -> bool:
        return not self._a


class TwoStackQueue:
    """FIFO queue simulated with two LIFO stacks; transfer when out empty."""

    def __init__(self) -> None:
        self._in: list[int] = []
        self._out: list[int] = []

    def enqueue(self, x: int) -> None:
        self._in.append(x)

    def _transfer(self) -> None:
        if self._out:
            return
        while self._in:
            self._out.append(self._in.pop())

    def dequeue(self) -> int:
        self._transfer()
        if not self._out:
            raise IndexError("dequeue empty queue")
        return self._out.pop()

    def front(self) -> int:
        self._transfer()
        if not self._out:
            raise IndexError("front empty queue")
        return self._out[-1]

    def is_empty(self) -> bool:
        return not self._in and not self._out


class RingQueue:
    """Fixed-capacity FIFO ring buffer on a list."""

    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._cap = capacity
        self._buf: list[int | None] = [None] * capacity
        self._head = 0
        self._tail = 0
        self._size = 0

    def enqueue(self, x: int) -> None:
        if self._size == self._cap:
            raise OverflowError("ring queue full")
        self._buf[self._tail] = x
        self._tail = (self._tail + 1) % self._cap
        self._size += 1

    def dequeue(self) -> int:
        if self._size == 0:
            raise IndexError("dequeue empty queue")
        x = self._buf[self._head]
        assert x is not None
        self._buf[self._head] = None
        self._head = (self._head + 1) % self._cap
        self._size -= 1
        return x

    def is_empty(self) -> bool:
        return self._size == 0

    def is_full(self) -> bool:
        return self._size == self._cap


RING_CAP_DEFAULT = 3


# ---------------------------------------------------------------------------
# Pure-Python solvers (CLI-friendly primary results)
# ---------------------------------------------------------------------------


def stack_drain_order(a: list[int]) -> list[int]:
    """Push all then pop all; return pop sequence (LIFO)."""
    st: list[int] = []
    for x in a:
        st.append(x)
    out: list[int] = []
    while st:
        out.append(st.pop())
    return out


def queue_drain_order(a: list[int]) -> list[int]:
    """Enqueue all then dequeue all (list front); return FIFO sequence."""
    q: list[int] = []
    for x in a:
        q.append(x)
    out: list[int] = []
    while q:
        out.append(q.pop(0))
    return out


def list_stack_drain(a: list[int]) -> list[int]:
    """ListStack push-all then pop-all; return LIFO order."""
    s = ListStack()
    for x in a:
        s.push(x)
    out: list[int] = []
    while not s.is_empty():
        out.append(s.pop())
    return out


def two_stack_queue_drain(a: list[int]) -> list[int]:
    """TwoStackQueue enqueue-all then dequeue-all; return FIFO order."""
    q = TwoStackQueue()
    for x in a:
        q.enqueue(x)
    out: list[int] = []
    while not q.is_empty():
        out.append(q.dequeue())
    return out


def ring_process(a: list[int], capacity: int = RING_CAP_DEFAULT) -> list[int]:
    """Fill ring of fixed capacity from stream (stop when full), then drain.

    Items beyond capacity are not enqueued. Returns dequeued FIFO list.
    CLI array_only uses capacity=3.
    """
    q = RingQueue(capacity)
    for x in a:
        if q.is_full():
            break
        q.enqueue(x)
    out: list[int] = []
    while not q.is_empty():
        out.append(q.dequeue())
    return out


def strict_stack_drain(a: list[int]) -> list[int]:
    """StrictStack push-all then pop-all (happy path); return LIFO order."""
    s = StrictStack()
    for x in a:
        s.push(x)
    out: list[int] = []
    while not s.is_empty():
        out.append(s.pop())
    return out


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_stack_drain_order(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step push-all then pop-all LIFO drain."""
    events: list[TraceEvent] = []
    step = 0
    st: list[int] = []
    events.append(
        TraceEvent(step, {"phase": "init", "st": [], "out": []}, "init")
    )
    for x in a:
        st.append(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "push", "x": x, "st": list(st), "out": []},
                "push",
            )
        )
    out: list[int] = []
    while st:
        v = st.pop()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "pop", "x": v, "st": list(st), "out": list(out)},
                "pop",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "done", "st": list(st), "out": list(out)},
            "done LIFO",
        )
    )
    return out, events


def trace_list_stack_drain(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step ListStack push/pop contract."""
    events: list[TraceEvent] = []
    step = 0
    s = ListStack()
    events.append(
        TraceEvent(
            step,
            {"phase": "init", "size": 0, "out": []},
            "init empty stack",
        )
    )
    for x in a:
        s.push(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "push",
                    "x": x,
                    "size": s.size(),
                    "top": s.peek(),
                    "out": [],
                },
                "push",
            )
        )
    out: list[int] = []
    while not s.is_empty():
        v = s.pop()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "pop",
                    "x": v,
                    "size": s.size(),
                    "top": None if s.is_empty() else s.peek(),
                    "out": list(out),
                },
                "pop",
            )
        )
    return out, events


def trace_two_stack_queue_drain(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step two-stack queue enqueue/dequeue with lazy transfer."""
    events: list[TraceEvent] = []
    step = 0
    q = TwoStackQueue()
    events.append(
        TraceEvent(
            step,
            {"phase": "init", "in": [], "out_s": [], "result": []},
            "init",
        )
    )
    for x in a:
        q.enqueue(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "enqueue",
                    "x": x,
                    "in": list(q._in),
                    "out_s": list(q._out),
                    "result": [],
                },
                "enqueue → in",
            )
        )
    result: list[int] = []
    while not q.is_empty():
        # peek transfer state before dequeue
        need_xfer = not q._out and bool(q._in)
        v = q.dequeue()
        result.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "dequeue",
                    "x": v,
                    "transferred": need_xfer,
                    "in": list(q._in),
                    "out_s": list(q._out),
                    "result": list(result),
                },
                "transfer+pop out" if need_xfer else "pop out",
            )
        )
    return result, events


def trace_ring_process(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step fixed-cap ring fill then drain (capacity=3)."""
    events: list[TraceEvent] = []
    step = 0
    cap = RING_CAP_DEFAULT
    q = RingQueue(cap)
    events.append(
        TraceEvent(
            step,
            {
                "phase": "init",
                "cap": cap,
                "size": 0,
                "head": 0,
                "tail": 0,
                "out": [],
            },
            "init ring",
        )
    )
    for x in a:
        if q.is_full():
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "phase": "skip",
                        "x": x,
                        "cap": cap,
                        "size": q._size,
                        "head": q._head,
                        "tail": q._tail,
                        "out": [],
                    },
                    "full → stop enqueue",
                )
            )
            break
        q.enqueue(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "enqueue",
                    "x": x,
                    "cap": cap,
                    "size": q._size,
                    "head": q._head,
                    "tail": q._tail,
                    "out": [],
                },
                "enqueue",
            )
        )
    out: list[int] = []
    while not q.is_empty():
        v = q.dequeue()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "dequeue",
                    "x": v,
                    "cap": cap,
                    "size": q._size,
                    "head": q._head,
                    "tail": q._tail,
                    "out": list(out),
                },
                "dequeue",
            )
        )
    return out, events


def trace_strict_stack_drain(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    """Step StrictStack happy-path drain."""
    events: list[TraceEvent] = []
    step = 0
    s = StrictStack()
    events.append(
        TraceEvent(step, {"phase": "init", "out": []}, "init strict stack")
    )
    for x in a:
        s.push(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "push", "x": x, "out": []},
                "push",
            )
        )
    out: list[int] = []
    while not s.is_empty():
        v = s.pop()
        out.append(v)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "pop", "x": v, "out": list(out)},
                "pop",
            )
        )
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_stack_drain_order() -> list[int]:
    def oracle_lifo(seq: list[int]) -> list[int]:
        return list(reversed(seq))

    def oracle_fifo(seq: list[int]) -> list[int]:
        return list(seq)

    for seq in [[], [1], [1, 2, 3, 4]]:
        assert stack_drain_order(seq) == oracle_lifo(seq)
        assert queue_drain_order(seq) == oracle_fifo(seq)
    result = stack_drain_order([1, 2, 3, 4])
    assert result == [4, 3, 2, 1]
    return result


def demo_list_stack_drain() -> list[int]:
    s = ListStack()
    assert s.is_empty()
    s.push(1)
    s.push(2)
    s.push(3)
    assert s.peek() == 3 and s.size() == 3
    assert s.pop() == 3
    assert s.pop() == 2
    assert s.pop() == 1
    assert s.is_empty()
    s.push(10)
    s.push(20)
    assert s.pop() == 20 and s.pop() == 10
    result = list_stack_drain([1, 2, 3])
    assert result == [3, 2, 1]
    assert list_stack_drain([]) == []
    return result


def demo_two_stack_queue_drain() -> list[int]:
    q = TwoStackQueue()
    for x in [1, 2, 3]:
        q.enqueue(x)
    assert q.front() == 1
    assert q.dequeue() == 1
    q.enqueue(4)
    assert q.dequeue() == 2
    assert q.dequeue() == 3
    assert q.dequeue() == 4
    assert q.is_empty()
    result = two_stack_queue_drain([1, 2, 3, 4])
    assert result == [1, 2, 3, 4]
    assert two_stack_queue_drain([]) == []
    assert two_stack_queue_drain([7]) == [7]
    return result


def demo_ring_process() -> list[int]:
    q = RingQueue(3)
    q.enqueue(10)
    q.enqueue(20)
    q.enqueue(30)
    assert q.is_full()
    try:
        q.enqueue(40)
        assert False
    except OverflowError:
        pass
    assert q.dequeue() == 10
    q.enqueue(40)  # wrap tail
    assert q.dequeue() == 20
    assert q.dequeue() == 30
    assert q.dequeue() == 40
    assert q.is_empty()
    result = ring_process([1, 2, 3, 4, 5])
    assert result == [1, 2, 3]  # cap 3; rest skipped
    assert ring_process([1, 2]) == [1, 2]
    assert ring_process([]) == []
    return result


def demo_strict_stack_drain() -> list[int]:
    st = StrictStack()
    try:
        st.pop()
        assert False
    except IndexError as e:
        assert "refused" in str(e)
    # None-like: use 0 as legal payload under refuse policy
    st.push(0)
    assert st.pop() == 0
    q = StrictQueue()
    try:
        q.dequeue()
        assert False
    except IndexError:
        pass
    q.enqueue(1)
    assert q.dequeue() == 1
    result = strict_stack_drain([1, 2, 3])
    assert result == [3, 2, 1]
    assert strict_stack_drain([]) == []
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
        id="cat-madp-b1-lifo-fifo-order-oracle",
        band="B1",
        kind="pattern",
        category_id="stack-queue",
        meta_ids=list(_META_ADT_INV),
        title="LIFO FIFO order oracle",
        problem=(
            "Acceptance oracles for access discipline: push-all/pop-all yields "
            "reverse (LIFO); enqueue-all/dequeue-all yields arrival order (FIFO). "
            "CLI primary is stack_drain_order."
        ),
        steps=[
            "Push every element of a onto a stack",
            "Pop until empty; collect pop sequence",
            "Oracle LIFO: reverse(a); oracle FIFO: list(a)",
            "Queue peer: drain front for contrast",
            "Emit LIFO drain list",
        ],
        input_kind="array_only",
        demo=demo_stack_drain_order,
        trace_fn=trace_stack_drain_order,
    ),
    Case(
        id="cat-madp-b1-list-stack-push-pop-contract",
        band="B1",
        kind="pattern",
        category_id="stack-queue",
        meta_ids=list(_META_ADT),
        title="List stack push pop contract",
        problem=(
            "Array-backed ListStack: push/pop/peek/size/is_empty with LIFO laws. "
            "Empty pop raises. CLI: push all then pop all → list."
        ),
        steps=[
            "push appends at end (top)",
            "pop removes/returns top; refuse if empty",
            "peek observes top; size unchanged",
            "Segment push-then-pop reverses that segment",
            "Emit drained LIFO list",
        ],
        input_kind="array_only",
        demo=demo_list_stack_drain,
        trace_fn=trace_list_stack_drain,
    ),
    Case(
        id="cat-madp-b1-two-stack-simulate-queue",
        band="B1",
        kind="pattern",
        category_id="stack-queue",
        meta_ids=list(_META_ADT),
        title="Two stack simulate queue",
        problem=(
            "Queue via in_s (enqueue) and out_s (dequeue). Transfer only when "
            "out is empty. Amortized O(1); FIFO order."
        ),
        steps=[
            "enqueue → push in_s",
            "dequeue → if out empty, pour in→out; then pop out",
            "Each element moves in→out at most once",
            "Empty when both stacks empty",
            "Emit FIFO drain list",
        ],
        input_kind="array_only",
        demo=demo_two_stack_queue_drain,
        trace_fn=trace_two_stack_queue_drain,
    ),
    Case(
        id="cat-madp-b1-ring-buffer-fifo",
        band="B1",
        kind="pattern",
        category_id="stack-queue",
        meta_ids=list(_META_ADT),
        title="Ring buffer FIFO",
        problem=(
            "Fixed-capacity ring buffer FIFO: head/tail mod capacity, full "
            "refuses enqueue, empty refuses dequeue. CLI: stream with cap=3, "
            "fill then drain accepted prefix."
        ),
        steps=[
            "Allocate buf[cap]; head=tail=size=0",
            "enqueue at tail; advance tail mod cap",
            "dequeue at head; advance head mod cap",
            "Full → OverflowError; empty → IndexError",
            "Emit drained list (first min(n,3) of stream)",
        ],
        input_kind="array_only",
        demo=demo_ring_process,
        trace_fn=trace_ring_process,
    ),
    Case(
        id="cat-madp-b1-empty-pop-refuse-policy",
        band="B1",
        kind="pattern",
        category_id="stack-queue",
        meta_ids=list(_META_ADT),
        title="Empty pop refuse policy",
        problem=(
            "Named refuse policy on empty pop/dequeue (IndexError), not silent "
            "None. Happy path: push all then drain. Demo asserts empty refuse."
        ),
        steps=[
            "Policy: empty pop raises IndexError with refuse message",
            "Legal payload may be any int — refuse is about size, not value",
            "Queue peer: empty dequeue refuses",
            "Happy path: push sequence then pop all",
            "Emit LIFO drain list",
        ],
        input_kind="array_only",
        demo=demo_strict_stack_drain,
        trace_fn=trace_strict_stack_drain,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-stack-queue",
    band="B1",
    category_id="stack-queue",
    title="Stack queue",
    case_ids=[c.id for c in CASES],
    summary=(
        "Stack/queue ADT: LIFO/FIFO order oracles, list stack contract, "
        "two-stack queue, fixed ring buffer, empty-pop refuse. Pure-Python "
        "process demos only (no collections.deque)."
    ),
)
