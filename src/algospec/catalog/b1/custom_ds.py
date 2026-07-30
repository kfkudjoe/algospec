"""Custom-ds B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/custom-ds/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python custom DS + CLI solvers
# ---------------------------------------------------------------------------


class OrderedBag:
    """Set with insertion-order listing; map + list dual-write."""

    def __init__(self) -> None:
        self._map: dict[int, bool] = {}
        self._order: list[int] = []

    def _inv(self) -> None:
        assert set(self._map.keys()) == set(self._order)
        assert len(self._map) == len(self._order)

    def contains(self, x: int) -> bool:
        return x in self._map

    def add(self, x: int) -> bool:
        if x in self._map:
            return False
        self._map[x] = True
        self._order.append(x)
        self._inv()
        return True

    def remove(self, x: int) -> bool:
        if x not in self._map:
            return False
        del self._map[x]
        self._order = [y for y in self._order if y != x]
        self._inv()
        return True

    def order(self) -> list[int]:
        return list(self._order)


def ordered_bag_order(a: list[int]) -> list[int]:
    """CLI (array_only): insert unique values in order → insertion-order list."""
    s = OrderedBag()
    for x in a:
        s.add(x)
    return s.order()


class DenseSet:
    """Insert/remove/contains with dense arr + index map; swap-delete remove."""

    def __init__(self) -> None:
        self._arr: list[int] = []
        self._idx: dict[int, int] = {}

    def _inv(self) -> None:
        assert len(self._arr) == len(self._idx)
        for i, k in enumerate(self._arr):
            assert self._idx[k] == i

    def contains(self, x: int) -> bool:
        return x in self._idx

    def insert(self, x: int) -> bool:
        if x in self._idx:
            return False
        self._idx[x] = len(self._arr)
        self._arr.append(x)
        self._inv()
        return True

    def remove(self, x: int) -> bool:
        if x not in self._idx:
            return False
        i = self._idx[x]
        last = self._arr[-1]
        self._arr[i] = last
        self._idx[last] = i
        self._arr.pop()
        del self._idx[x]
        self._inv()
        return True

    def as_list(self) -> list[int]:
        return list(self._arr)


def dense_insert_delete(a: list[int]) -> list[int]:
    """CLI (array_only): insert unique a, remove first if any → packed list."""
    d = DenseSet()
    for x in a:
        d.insert(x)
    if a:
        # delete the first input value (may already be unique-skipped later)
        d.remove(a[0])
    return d.as_list()


class CounterStack:
    """Stack that also answers multiplicity of a value in O(1)."""

    def __init__(self) -> None:
        self._vals: list[int] = []
        self._freq: dict[int, int] = {}

    def push(self, x: int) -> None:
        self._vals.append(x)
        self._freq[x] = self._freq.get(x, 0) + 1

    def pop(self) -> int:
        if not self._vals:
            raise IndexError("pop empty")
        x = self._vals.pop()
        self._freq[x] -= 1
        if self._freq[x] == 0:
            del self._freq[x]
        return x

    def top(self) -> int:
        if not self._vals:
            raise IndexError("top empty")
        return self._vals[-1]

    def count(self, x: int) -> int:
        return self._freq.get(x, 0)

    def size(self) -> int:
        return len(self._vals)


def counter_stack_top_count(a: list[int]) -> int:
    """CLI (array_only): push all of a; return count of top (0 if empty)."""
    cs = CounterStack()
    for x in a:
        cs.push(x)
    if not a:
        return 0
    return cs.count(cs.top())


class MinStack:
    """Template: each mutator updates _vals and _mins together."""

    def __init__(self) -> None:
        self._vals: list[int] = []
        self._mins: list[int] = []

    def _inv(self) -> None:
        assert len(self._vals) == len(self._mins)
        if self._vals:
            # running min tops dominate
            assert self._mins[-1] == min(self._vals)

    def push(self, x: int) -> None:
        self._vals.append(x)
        if not self._mins:
            self._mins.append(x)
        else:
            m = x if x < self._mins[-1] else self._mins[-1]
            self._mins.append(m)
        self._inv()

    def pop(self) -> int:
        if not self._vals:
            raise IndexError("pop empty")
        self._mins.pop()
        x = self._vals.pop()
        self._inv()
        return x

    def top(self) -> int:
        if not self._vals:
            raise IndexError("top empty")
        return self._vals[-1]

    def get_min(self) -> int:
        if not self._mins:
            raise IndexError("get_min empty")
        return self._mins[-1]


def min_stack_get_min(a: list[int]) -> int:
    """CLI (array_only): push all of a then get_min. Empty refuses."""
    if not a:
        raise ValueError("precondition: non-empty")
    ms = MinStack()
    for x in a:
        ms.push(x)
    return ms.get_min()


class BagBag:
    """Multiset-like bag; public API never returns live inner storage."""

    def __init__(self) -> None:
        self._data: list[int] = []

    def add(self, x: int) -> None:
        self._data.append(x)

    def size(self) -> int:
        return len(self._data)

    def items(self) -> list[int]:
        """Return a *copy* of contents (value surface, not handle)."""
        return list(self._data)

    def count(self, x: int) -> int:
        n = 0
        for y in self._data:
            if y == x:
                n += 1
        return n


def bag_sorted_items(a: list[int]) -> list[int]:
    """CLI (array_only): add all of a → sorted copy of items (no handle leak)."""
    b = BagBag()
    for x in a:
        b.add(x)
    items = b.items()
    # pure insertion sort for stable assert order (ban itertools)
    out = list(items)
    for i in range(1, len(out)):
        key = out[i]
        j = i - 1
        while j >= 0 and out[j] > key:
            out[j + 1] = out[j]
            j -= 1
        out[j + 1] = key
    return out


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_ordered_bag_order(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    pos: dict[int, bool] = {}
    order: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"i": None, "x": None, "order": [], "map": {}}, "init")
    )
    for i, x in enumerate(a):
        step += 1
        if x in pos:
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "x": x,
                        "order": list(order),
                        "map": dict(pos),
                        "added": False,
                    },
                    "duplicate · skip dual-write",
                )
            )
            continue
        pos[x] = True
        order.append(x)
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "x": x,
                    "order": list(order),
                    "map": dict(pos),
                    "added": True,
                },
                "dual-write map + list",
            )
        )
    return list(order), events


def trace_dense_insert_delete(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    arr: list[int] = []
    idx: dict[int, int] = {}
    step = 0
    events.append(
        TraceEvent(step, {"arr": [], "idx": {}, "phase": "init"}, "init dense set")
    )
    for i, x in enumerate(a):
        step += 1
        if x in idx:
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "x": x, "arr": list(arr), "idx": dict(idx), "ins": False},
                    "duplicate insert skip",
                )
            )
            continue
        idx[x] = len(arr)
        arr.append(x)
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "arr": list(arr), "idx": dict(idx), "ins": True},
                "insert dual-write",
            )
        )
    if a:
        x = a[0]
        step += 1
        if x not in idx:
            events.append(
                TraceEvent(
                    step,
                    {"x": x, "arr": list(arr), "idx": dict(idx)},
                    "remove miss (already absent)",
                )
            )
        else:
            i = idx[x]
            last = arr[-1]
            arr[i] = last
            idx[last] = i
            arr.pop()
            del idx[x]
            events.append(
                TraceEvent(
                    step,
                    {
                        "x": x,
                        "hole": i,
                        "last": last,
                        "arr": list(arr),
                        "idx": dict(idx),
                    },
                    "swap-delete dual-write",
                )
            )
    return list(arr), events


def trace_counter_stack_top_count(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    vals: list[int] = []
    freq: dict[int, int] = {}
    step = 0
    events.append(
        TraceEvent(step, {"vals": [], "freq": {}, "top_count": 0}, "init CounterStack")
    )
    for i, x in enumerate(a):
        vals.append(x)
        freq[x] = freq.get(x, 0) + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "x": x,
                    "vals": list(vals),
                    "freq": dict(freq),
                    "top": vals[-1],
                    "top_count": freq[vals[-1]],
                },
                "push · dual-write vals+freq",
            )
        )
    if not a:
        return 0, events
    result = freq[vals[-1]]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"top": vals[-1], "top_count": result, "size": len(vals)},
            "budget: top O(1) · count O(1)",
        )
    )
    return result, events


def trace_min_stack_get_min(a: list[int]) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not a:
        events.append(
            TraceEvent(0, {"vals": [], "mins": []}, "empty refuse")
        )
        raise ValueError("precondition: non-empty")
    vals: list[int] = []
    mins: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"vals": [], "mins": []}, "init MinStack")
    )
    for i, x in enumerate(a):
        vals.append(x)
        if not mins:
            mins.append(x)
        else:
            m = x if x < mins[-1] else mins[-1]
            mins.append(m)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "x": x,
                    "vals": list(vals),
                    "mins": list(mins),
                    "get_min": mins[-1],
                },
                "push dual-write vals+mins",
            )
        )
    result = mins[-1]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"get_min": result, "top": vals[-1], "size": len(vals)},
            "get_min O(1) surface",
        )
    )
    return result, events


def trace_bag_sorted_items(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    data: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"data": [], "snap": []}, "init BagBag")
    )
    for i, x in enumerate(a):
        data.append(x)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "data": list(data), "size": len(data)},
                "add private",
            )
        )
    # items() = copy
    snap = list(data)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"snap": list(snap), "data": list(data), "same_id": False},
            "items() returns copy · no handle leak",
        )
    )
    # insertion sort copy
    out = list(snap)
    for i in range(1, len(out)):
        key = out[i]
        j = i - 1
        while j >= 0 and out[j] > key:
            out[j + 1] = out[j]
            j -= 1
        out[j + 1] = key
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "key": key, "out": list(out)},
                "sort for assert surface",
            )
        )
    if len(out) <= 1:
        step += 1
        events.append(
            TraceEvent(step, {"out": list(out)}, "sorted surface ready")
        )
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_map_list_membership_dual_write() -> list[int]:
    s = OrderedBag()
    assert s.add(3) and s.add(1) and s.add(4)
    assert s.contains(1) and not s.contains(2)
    assert s.order() == [3, 1, 4]
    assert s.add(3) is False
    assert s.remove(1) is True
    assert not s.contains(1) and s.order() == [3, 4]
    assert s.remove(9) is False
    s._inv()
    result = ordered_bag_order([3, 1, 4, 3, 1])
    assert result == [3, 1, 4]
    tr, events = trace_ordered_bag_order([3, 1, 4, 3, 1])
    assert tr == result and events
    return result


def demo_dense_array_index_map_swap_del() -> list[int]:
    d = DenseSet()
    for v in (10, 20, 30, 40):
        assert d.insert(v)
    assert d.remove(20) is True
    assert not d.contains(20)
    assert set(d.as_list()) == {10, 30, 40}
    assert d.remove(40) is True
    assert set(d.as_list()) == {10, 30}
    assert d.insert(20) is True
    assert d.contains(20)
    d._inv()
    result = dense_insert_delete([10, 20, 30, 40])
    # insert all then remove 10 (first) → remaining packed (order: swap last into hole)
    assert set(result) == {20, 30, 40}
    assert len(result) == 3
    tr, events = trace_dense_insert_delete([10, 20, 30, 40])
    assert tr == result and events
    return result


def demo_public_op_budget_table() -> int:
    cs = CounterStack()
    cs.push(2)
    cs.push(3)
    cs.push(2)
    assert cs.top() == 2 and cs.count(2) == 2 and cs.size() == 3
    assert cs.pop() == 2 and cs.count(2) == 1
    assert cs.pop() == 3 and cs.count(3) == 0
    assert cs.top() == 2 and cs.size() == 1
    result = counter_stack_top_count([2, 3, 2])
    assert result == 2  # top is 2, count(2)=2
    assert counter_stack_top_count([]) == 0
    assert counter_stack_top_count([1, 1, 1]) == 3
    tr, events = trace_counter_stack_top_count([2, 3, 2])
    assert tr == result and events
    return result


def demo_dual_write_mutator_template() -> int:
    ms = MinStack()
    ms.push(5)
    ms.push(2)
    ms.push(3)
    assert ms.get_min() == 2 and ms.top() == 3
    assert ms.pop() == 3 and ms.get_min() == 2
    assert ms.pop() == 2 and ms.get_min() == 5
    assert ms.pop() == 5
    try:
        ms.pop()
        assert False, "empty pop must refuse"
    except IndexError:
        pass
    result = min_stack_get_min([5, 2, 3])
    assert result == 2
    assert min_stack_get_min([7]) == 7
    assert min_stack_get_min([4, 1, 3, 0, 2]) == 0
    tr, events = trace_min_stack_get_min([5, 2, 3])
    assert tr == result and events
    return result


def demo_no_inner_handle_leak() -> list[int]:
    b = BagBag()
    b.add(1)
    b.add(2)
    b.add(1)
    snap = b.items()
    assert snap == [1, 2, 1]
    snap.append(99)
    snap[0] = -1
    assert b.items() == [1, 2, 1]
    assert b.size() == 3
    assert b.count(1) == 2
    assert not hasattr(BagBag, "data")
    result = bag_sorted_items([3, 1, 2, 1])
    assert result == [1, 1, 2, 3]
    # mutation of returned items must not pierce bag
    b2 = BagBag()
    for x in [3, 1, 2]:
        b2.add(x)
    leaked = b2.items()
    leaked.clear()
    assert b2.size() == 3
    tr, events = trace_bag_sorted_items([3, 1, 2, 1])
    assert tr == result and events
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_ADT_CONTRACT_INV = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
    "note-madp-meta-invariant-progress",
]
_META_ADT_RESOURCE = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-resource-model",
    "note-madp-meta-problem-contract",
    "note-madp-meta-invariant-progress",
]
_META_ADT_CONTRACT = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-map-list-membership-dual-write",
        band="B1",
        kind="pattern",
        category_id="custom-ds",
        meta_ids=list(_META_ADT_CONTRACT_INV),
        title="Map-list membership dual-write",
        problem=(
            "OrderedBag with public add/remove/contains/order. Invariant: key in "
            "map ⇔ key appears once in list. Dual-write on every mutator. CLI: "
            "insert unique a in order → insertion-order list."
        ),
        steps=[
            "map: key → True; list: insertion order",
            "add: if new, append list and set map",
            "remove: del map; rebuild list without key",
            "Assert membership ⇔ map and list agree",
            "CLI returns order() after unique inserts",
        ],
        input_kind="array_only",
        demo=demo_map_list_membership_dual_write,
        trace_fn=trace_ordered_bag_order,
    ),
    Case(
        id="cat-madp-b1-dense-array-index-map-swap-del",
        band="B1",
        kind="pattern",
        category_id="custom-ds",
        meta_ids=list(_META_ADT_CONTRACT_INV),
        title="Dense array index-map swap-del",
        problem=(
            "DenseSet — map key→index + dense array. remove swaps with last + "
            "pop in O(1) avg and updates map for the swapped key. CLI: insert a, "
            "delete first, return packed list."
        ),
        steps=[
            "arr packed; idx[key] = position in arr",
            "remove: i = idx[key]; last = arr[-1]",
            "arr[i] = last; idx[last] = i; pop arr; del idx[key]",
            "Assert idx[k] always valid for live keys; no holes",
            "CLI: insert unique a then remove a[0] → packed list",
        ],
        input_kind="array_only",
        demo=demo_dense_array_index_map_swap_del,
        trace_fn=trace_dense_insert_delete,
    ),
    Case(
        id="cat-madp-b1-public-op-budget-table",
        band="B1",
        kind="pattern",
        category_id="custom-ds",
        meta_ids=list(_META_ADT_RESOURCE),
        title="Public op budget table",
        problem=(
            "Design object is a budget table (op → target time) before code. "
            "CounterStack push/pop/top/count in O(1) via value stack + frequency "
            "map. CLI: push a → count of top."
        ),
        steps=[
            "Write public ops + target complexity",
            "Assign each op to inner ADT ops",
            "Implement only paths that sum to budget",
            "Assert functional post; document budgets",
            "CLI: push all → count(top)",
        ],
        input_kind="array_only",
        demo=demo_public_op_budget_table,
        trace_fn=trace_counter_stack_top_count,
    ),
    Case(
        id="cat-madp-b1-dual-write-mutator-template",
        band="B1",
        kind="pattern",
        category_id="custom-ds",
        meta_ids=list(_META_ADT_CONTRACT_INV),
        title="Dual-write mutator template",
        problem=(
            "Every mutating public op follows: pre-check → write inner A → write "
            "inner B → assert invariant. MinStack (value stack + parallel min "
            "stack) with equal lengths always. CLI: push a then get_min → int."
        ),
        steps=[
            "Name inners and the joint invariant",
            "Template: pre → dual write → post check",
            "push: both append; pop: both pop",
            "Refuse empty pop/top/get_min on same gate",
            "CLI: push a → get_min",
        ],
        input_kind="array_only",
        demo=demo_dual_write_mutator_template,
        trace_fn=trace_min_stack_get_min,
    ),
    Case(
        id="cat-madp-b1-no-inner-handle-leak",
        band="B1",
        kind="pattern",
        category_id="custom-ds",
        meta_ids=list(_META_ADT_CONTRACT),
        title="No inner handle leak",
        problem=(
            "Public ops return values or copies, never live inner containers. "
            "BagBag items() returns a new list. Mutating the returned list must "
            "not change the bag. CLI: add a → sorted items list."
        ),
        steps=[
            "Store _data private",
            "items() → list(_data) copy",
            "Mutating the returned list must not change the bag",
            "No public attribute for the raw store",
            "CLI returns sorted copy of items",
        ],
        input_kind="array_only",
        demo=demo_no_inner_handle_leak,
        trace_fn=trace_bag_sorted_items,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-custom-ds",
    band="B1",
    category_id="custom-ds",
    title="Custom Data Structures",
    case_ids=[c.id for c in CASES],
    summary=(
        "Public op contracts over composed ADTs: map↔list dual-write, dense "
        "swap-delete, op budget tables, mutator template (MinStack), no inner "
        "handle leak. Pure-Python process demos only."
    ),
)
