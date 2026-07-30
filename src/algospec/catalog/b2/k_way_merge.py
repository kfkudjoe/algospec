"""K-way merge B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/k-way-merge/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Heaps: ``algospec.util.heap`` only.
"""

from __future__ import annotations

from typing import Any

from algospec.catalog.models import Case, Category, TraceEvent
from algospec.util.heap import MaxHeap, MinHeap  # noqa: F401 — MaxHeap reserved; MinHeap used

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled min-heap of stream heads)
# ---------------------------------------------------------------------------


def k_way_merge(lists: list[list[int]]) -> list[int]:
    """Merge k sorted ascending lists via hand-rolled min-heap of heads.

    Pre:  each list sorted non-decreasing (may be empty).
    Post: single sorted list = multiset union.
    """
    h = MinHeap()
    for li, lst in enumerate(lists):
        if lst:
            # entry: (value, list index, element index)
            h.push((lst[0], li, 0))

    out: list[int] = []
    while h:
        val, li, idx = h.pop()
        out.append(val)
        nxt = idx + 1
        if nxt < len(lists[li]):
            h.push((lists[li][nxt], li, nxt))
    return out


def k_way_merge_guarded(lists: list[list[int]]) -> list[int]:
    """k-way merge with explicit empty-stream skips.

    Pre:  lists may include empty streams; k may be 0.
    Post: sorted merge of non-empty content only.
    """
    h = MinHeap()
    seeded = 0
    for li, lst in enumerate(lists):
        if not lst:
            continue
        h.push((lst[0], li, 0))
        seeded += 1

    if seeded == 0:
        return []

    out: list[int] = []
    while h:
        val, li, idx = h.pop()
        out.append(val)
        nxt = idx + 1
        if nxt < len(lists[li]):
            h.push((lists[li][nxt], li, nxt))
    return out


def merge_with_same_list_push(lists: list[list[int]]) -> list[int]:
    """After each pop, push next only from the same stream (progress rule).

    Pre/Post: same as k-way merge of sorted lists.
    """
    h = MinHeap()
    for li, lst in enumerate(lists):
        if lst:
            h.push((lst[0], li, 0))

    out: list[int] = []
    same_list_pushes = 0

    while h:
        val, li, idx = h.pop()
        out.append(val)
        nxt = idx + 1
        # ONLY same list_i advances
        if nxt < len(lists[li]):
            h.push((lists[li][nxt], li, nxt))
            same_list_pushes += 1

    total = sum(len(x) for x in lists)
    assert len(out) == total
    non_empty = sum(1 for x in lists if x)
    assert same_list_pushes == total - non_empty
    return out


def two_pointer_merge(a: list[int], b: list[int]) -> list[int]:
    """Classic two-pointer merge of two sorted lists."""
    i = j = 0
    out: list[int] = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out


def two_pointer_merge_lists(lists: list[list[int]]) -> list[int]:
    """k=2 specialization: two-pointer merge via lists of length 2 (CLI kind).

    Accepts ``lists`` input_kind; uses first two streams (missing → []).
    """
    a = lists[0] if len(lists) > 0 else []
    b = lists[1] if len(lists) > 1 else []
    return two_pointer_merge(a, b)


def merge_matrix_rows(matrix: list[list[int]]) -> list[int]:
    """Merge sorted matrix rows as k streams.

    Pre:  each row sorted non-decreasing; rows may have equal length.
    Post: sorted list of all entries.
    Shape: empty matrix [] or all-empty rows → [].
    """
    if not matrix:
        return []

    h = MinHeap()
    for r, row in enumerate(matrix):
        if row:
            h.push((row[0], r, 0))

    out: list[int] = []
    while h:
        val, r, c = h.pop()
        out.append(val)
        nc = c + 1
        if nc < len(matrix[r]):
            h.push((matrix[r][nc], r, nc))
    return out


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def _trace_k_way(
    lists: list[list[int]], *, guarded: bool = False
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    h = MinHeap()
    seeded = 0
    step = 0
    for li, lst in enumerate(lists):
        if not lst:
            events.append(
                TraceEvent(step, {"li": li, "action": "skip empty"}, "seed skip")
            )
            step += 1
            continue
        h.push((lst[0], li, 0))
        seeded += 1
        events.append(
            TraceEvent(
                step,
                {"li": li, "val": lst[0], "heap": list(h.a)},
                "seed",
            )
        )
        step += 1

    if guarded and seeded == 0:
        events.append(TraceEvent(step, {"result": []}, "all empty"))
        return [], events

    out: list[int] = []
    while h:
        val, li, idx = h.pop()
        out.append(val)
        note = "pop emit"
        nxt = idx + 1
        if nxt < len(lists[li]):
            h.push((lists[li][nxt], li, nxt))
            note = "pop emit · same-list push"
        events.append(
            TraceEvent(
                step,
                {
                    "val": val,
                    "li": li,
                    "idx": idx,
                    "out": list(out),
                    "heap": list(h.a),
                },
                note,
            )
        )
        step += 1
    events.append(TraceEvent(step, {"result": out}, "done"))
    return out, events


def trace_k_way_merge(
    lists: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    return _trace_k_way(lists, guarded=False)


def trace_k_way_merge_guarded(
    lists: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    return _trace_k_way(lists, guarded=True)


def trace_merge_with_same_list_push(
    lists: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    # same process; demo asserts same-list push counts separately
    return _trace_k_way(lists, guarded=False)


def trace_two_pointer_merge_lists(
    lists: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    a = lists[0] if len(lists) > 0 else []
    b = lists[1] if len(lists) > 1 else []
    events: list[TraceEvent] = []
    i = j = 0
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(step, {"i": i, "j": j, "out": []}, "init")
    )
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            note = "take a"
            i += 1
        else:
            out.append(b[j])
            note = "take b"
            j += 1
        step += 1
        events.append(
            TraceEvent(step, {"i": i, "j": j, "out": list(out)}, note)
        )
    while i < len(a):
        out.append(a[i])
        i += 1
        step += 1
        events.append(
            TraceEvent(step, {"i": i, "j": j, "out": list(out)}, "drain a")
        )
    while j < len(b):
        out.append(b[j])
        j += 1
        step += 1
        events.append(
            TraceEvent(step, {"i": i, "j": j, "out": list(out)}, "drain b")
        )
    return out, events


def trace_merge_matrix_rows(
    matrix: list[list[int]],
) -> tuple[list[int], list[TraceEvent]]:
    return _trace_k_way(matrix, guarded=True)


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_k_way_merge() -> list[int]:
    result = k_way_merge([[1, 4, 5], [1, 3, 4], [2, 6]])
    assert result == [1, 1, 2, 3, 4, 4, 5, 6]
    assert k_way_merge([[], [1], []]) == [1]
    assert k_way_merge([]) == []
    assert k_way_merge([[1, 2, 3]]) == [1, 2, 3]
    return result


def demo_k_way_merge_guarded() -> list[int]:
    assert k_way_merge_guarded([[], [], []]) == []
    assert k_way_merge_guarded([]) == []
    result = k_way_merge_guarded([[], [1, 3], [], [2], []])
    assert result == [1, 2, 3]
    assert k_way_merge_guarded([[5], [], [1, 1, 4]]) == [1, 1, 4, 5]
    return result


def demo_merge_with_same_list_push() -> list[int]:
    result = merge_with_same_list_push([[1, 3, 5], [2, 4, 6]])
    assert result == [1, 2, 3, 4, 5, 6]
    assert merge_with_same_list_push([[0, 0], [0]]) == [0, 0, 0]
    assert merge_with_same_list_push([[10], [1, 2, 3], [4]]) == [1, 2, 3, 4, 10]
    return result


def demo_two_pointer_merge_lists() -> list[int]:
    pairs = [
        ([1, 3, 5], [2, 4, 6]),
        ([], [1, 2]),
        ([1, 2], []),
        ([1, 1, 1], [1, 1]),
        ([0, 5, 9], [1, 2, 3, 10]),
    ]
    for a, b in pairs:
        assert k_way_merge([a, b]) == two_pointer_merge(a, b)
        assert two_pointer_merge_lists([a, b]) == two_pointer_merge(a, b)
    result = two_pointer_merge_lists([[1, 3, 5], [2, 4, 6]])
    assert result == [1, 2, 3, 4, 5, 6]
    return result


def demo_merge_matrix_rows() -> list[int]:
    mat = [
        [1, 5, 9],
        [10, 11, 13],
        [12, 13, 15],
    ]
    result = merge_matrix_rows(mat)
    assert result == [1, 5, 9, 10, 11, 12, 13, 13, 15]
    assert merge_matrix_rows([]) == []
    assert merge_matrix_rows([[], [1, 2], []]) == [1, 2]
    assert merge_matrix_rows([[3], [1], [2]]) == [1, 2, 3]
    flat = [x for row in mat for x in row]
    assert merge_matrix_rows(mat) == sorted(flat)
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
        id="cat-madp-b2-handroll-minheap-stream-heads",
        band="B2",
        kind="pattern",
        category_id="k-way-merge",
        meta_ids=list(_META_MOTION_INV),
        title="Handroll minheap stream heads",
        problem=(
            "Merge k sorted ascending lists using a hand-rolled min-heap of "
            "stream heads (value, list_i, idx). Empty streams skipped at seed."
        ),
        steps=[
            "Seed heap with first element of each non-empty list",
            "Pop min head; emit value",
            "If that list has next, push next head",
            "Until heap empty",
        ],
        input_kind="lists",
        demo=demo_k_way_merge,
        trace_fn=trace_k_way_merge,
    ),
    Case(
        id="cat-madp-b2-empty-stream-skip-guard",
        band="B2",
        kind="pattern",
        category_id="k-way-merge",
        meta_ids=list(_META_MOTION_INV),
        title="Empty stream skip guard",
        problem=(
            "Empty streams are skipped at seed; all-empty and mixed-empty inputs "
            "are legal; never pop an empty heap."
        ),
        steps=[
            "if lst: before seed — skip empty stream",
            "while h: before pop — all streams exhausted",
            "k=0 lists → return []",
            "Only push next if index still in range",
        ],
        input_kind="lists",
        demo=demo_k_way_merge_guarded,
        trace_fn=trace_k_way_merge_guarded,
    ),
    Case(
        id="cat-madp-b2-push-next-same-list-after-pop",
        band="B2",
        kind="pattern",
        category_id="k-way-merge",
        meta_ids=list(_META_MOTION_INV),
        title="Push next same-list after pop",
        problem=(
            "After each pop of (val, list_i, idx), push only the next element "
            "from the same list if in range. That single-stream advance is the "
            "k-way progress rule."
        ),
        steps=[
            "Pop min head from heap",
            "Emit val",
            "Same list only: if idx+1 in range, push that head",
            "Never push heads from other lists in this step",
        ],
        input_kind="lists",
        demo=demo_merge_with_same_list_push,
        trace_fn=trace_merge_with_same_list_push,
    ),
    Case(
        id="cat-madp-b2-two-list-merge-as-k-equals-2",
        band="B2",
        kind="pattern",
        category_id="k-way-merge",
        meta_ids=list(_META_MOTION_INV),
        title="Two-list merge as k=2",
        problem=(
            "When k=2, classic two-pointer merge equals hand-rolled k-way merge "
            "on the same pair of sorted lists (CLI: lists of 2 streams)."
        ),
        steps=[
            "i, j on A, B; take min each step",
            "Drain remainder of the longer list",
            "Oracle: equals k_way_merge([A, B])",
        ],
        input_kind="lists",
        demo=demo_two_pointer_merge_lists,
        trace_fn=trace_two_pointer_merge_lists,
    ),
    Case(
        id="cat-madp-b2-matrix-row-heads-as-k-streams",
        band="B2",
        kind="pattern",
        category_id="k-way-merge",
        meta_ids=list(_META_MOTION_INV),
        title="Matrix row heads as k streams",
        problem=(
            "An m×n matrix with each row sorted ascending is k=m sorted streams. "
            "Merge via hand-rolled min-heap of row heads."
        ),
        steps=[
            "Treat matrix[r] as list r",
            "Seed heap with (matrix[r][0], r, 0) for non-empty rows",
            "Pop/push within row (column index advances)",
            "Emit full sorted sequence of all cells",
        ],
        input_kind="matrix",
        demo=demo_merge_matrix_rows,
        trace_fn=trace_merge_matrix_rows,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-k-way-merge",
    band="B2",
    category_id="k-way-merge",
    title="K Way Merge",
    case_ids=[c.id for c in CASES],
    summary=(
        "Heap of stream heads, same-list push after pop, empty-stream guards, "
        "k=2 two-pointer reduction, matrix rows as streams. Hand-roll heaps only."
    ),
)
