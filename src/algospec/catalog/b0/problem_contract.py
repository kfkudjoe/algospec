"""Problem-contract B0: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b0/problem-contract/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (contract surfaces: pre/post, edges, accept)
# ---------------------------------------------------------------------------


def max_of(a: list[int]) -> int:
    """Greatest element of a non-empty list of ints.

    Pre:  a is non-empty.
    Post: result ∈ a and result ≥ every element of a.
    """
    if not a:
        raise ValueError("precondition: xs must be non-empty")

    m = a[0]
    for i in range(1, len(a)):
        if a[i] > m:
            m = a[i]
    assert m in a
    assert all(m >= x for x in a)
    return m


def ok_find(a: list[int], x: int, out: int | None) -> bool:
    """Acceptance oracle: out encodes first-class presence of x in a.

    Post rules:
      - if out is None: x is not in a
      - if out is int: 0 <= out < len(a) and a[out] == x
    """
    if out is None:
        return x not in a
    if not isinstance(out, int):
        return False
    if out < 0 or out >= len(a):
        return False
    return a[out] == x


def find_first(a: list[int], x: int) -> int | None:
    """Return lowest index of x, or None if absent.

    Pre:  a is a finite list (may be empty).
    Post: ok_find(a, x, result).
    """
    for i in range(len(a)):
        if a[i] == x:
            result: int | None = i
            assert ok_find(a, x, result)
            return result
    result = None
    assert ok_find(a, x, result)
    return result


def reverse_inplace(a: list[int]) -> None:
    """Reverse a in place.

    Pre:  a is a mutable list.
    Post: a is the reverse of the original sequence; same object identity.
    Space: O(1) auxiliary (no second full buffer).
    """
    lo, hi = 0, len(a) - 1
    while lo < hi:
        a[lo], a[hi] = a[hi], a[lo]
        lo += 1
        hi -= 1


def reversed_copy(a: list[int]) -> list[int]:
    """Return a new list that is the reverse of a; leave a unchanged.

    Pre:  a is a finite sequence.
    Post: result == reverse(original a); a content and identity stable.
    Space: Θ(n) for the result buffer (declared, not hidden).
    """
    n = len(a)
    out: list[int] = []
    for i in range(n - 1, -1, -1):
        out.append(a[i])
    return out


MISS = None  # sole miss encoding for index_of_label (not -1)


def index_of_label(a: list[int], x: int) -> int | None:
    """Lowest index where a[i] == x, or MISS if absent.

    Pre:  a is a finite list; x is an int.
    Post: hit  => 0 <= i < n and a[i] == x
          miss => result is MISS (None), never -1
    """
    for i in range(len(a)):
        if a[i] == x:
            return i
    return MISS


def decode_or_default(a: list[int], x: int, default: int) -> int:
    """Caller-side: map MISS to an explicit default without inventing -1."""
    idx = index_of_label(a, x)
    if idx is MISS:
        return default
    return idx


def ok_pairs(a: list[int], t: int, out: list[list[int]]) -> bool:
    """Oracle for canonical pair list (nested lists for CLI)."""
    n = len(a)
    for pair in out:
        if not (isinstance(pair, list) and len(pair) == 2):
            return False
        i, j = pair[0], pair[1]
        if not (0 <= i < j < n):
            return False
        if a[i] + a[j] != t:
            return False
    for k in range(1, len(out)):
        if out[k] <= out[k - 1]:
            return False
    expected: list[list[int]] = []
    for i in range(n):
        for j in range(i + 1, n):
            if a[i] + a[j] == t:
                expected.append([i, j])
    return out == expected


def pair_indices_sum_to(a: list[int], t: int) -> list[list[int]]:
    """All index pairs [i, j] with i < j and a[i]+a[j]==t, canonical order.

    Pre:  a finite list of ints.
    Post: ok_pairs(a, t, result). Nested lists for drilldeck assertability.
    """
    raw: list[list[int]] = []
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            if a[i] + a[j] == t:
                raw.append([i, j])
    raw.sort()
    assert ok_pairs(a, t, raw)
    return raw


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_max_of(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through running-max scan; refuse empty domain."""
    events: list[TraceEvent] = []
    if not a:
        events.append(
            TraceEvent(0, {"i": None, "m": None, "n": 0}, "empty → refuse")
        )
        raise ValueError("precondition: xs must be non-empty")
    m = a[0]
    step = 0
    events.append(
        TraceEvent(step, {"i": 0, "m": m, "cand": a[0]}, "init m = a[0]")
    )
    for i in range(1, len(a)):
        if a[i] > m:
            m = a[i]
            note = "cand > m → update"
        else:
            note = "cand ≤ m → keep"
        step += 1
        events.append(
            TraceEvent(step, {"i": i, "m": m, "cand": a[i]}, note)
        )
    step += 1
    events.append(
        TraceEvent(step, {"i": None, "m": m, "cand": None}, "post: max")
    )
    return m, events


def trace_find_first(a: list[int], x: int) -> tuple[int | None, list[TraceEvent]]:
    """Step through left-to-right first-hit scan with oracle post."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step, {"i": None, "x": x, "a_i": None, "result": None}, "init scan"
        )
    )
    for i in range(len(a)):
        step += 1
        if a[i] == x:
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "x": x, "a_i": a[i], "result": i},
                    "hit → first index",
                )
            )
            assert ok_find(a, x, i)
            return i, events
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "a_i": a[i], "result": None},
                "miss cell · continue",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": None, "x": x, "a_i": None, "result": None},
            "exhausted → None",
        )
    )
    assert ok_find(a, x, None)
    return None, events


def trace_reversed_copy(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through reverse-index copy; input frozen."""
    events: list[TraceEvent] = []
    n = len(a)
    out: list[int] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "n": n, "out": list(out), "src": list(a)},
            "init empty out",
        )
    )
    for i in range(n - 1, -1, -1):
        out.append(a[i])
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "n": n, "out": list(out), "src": list(a)},
                f"append a[{i}]",
            )
        )
    return out, events


def trace_index_of_label(
    a: list[int], x: int
) -> tuple[int | None, list[TraceEvent]]:
    """Step through linear label scan; miss encodes as None only."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step, {"i": None, "x": x, "a_i": None, "result": None}, "init"
        )
    )
    for i in range(len(a)):
        step += 1
        if a[i] == x:
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "x": x, "a_i": a[i], "result": i},
                    "hit → index (not sentinel)",
                )
            )
            return i, events
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "a_i": a[i], "result": None},
                "no match · continue",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": None, "x": x, "a_i": None, "result": MISS},
            "miss → None (not -1)",
        )
    )
    return MISS, events


def trace_pair_indices_sum_to(
    a: list[int], t: int
) -> tuple[list[list[int]], list[TraceEvent]]:
    """Step through nested scan then canonicalize emit."""
    events: list[TraceEvent] = []
    raw: list[list[int]] = []
    n = len(a)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"i": None, "j": None, "raw": [list(p) for p in raw], "t": t},
            "init collect",
        )
    )
    for i in range(n):
        for j in range(i + 1, n):
            s = a[i] + a[j]
            step += 1
            if s == t:
                raw.append([i, j])
                note = "pair hits t · append"
            else:
                note = "pair miss"
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "j": j,
                        "sum": s,
                        "raw": [list(p) for p in raw],
                        "t": t,
                    },
                    note,
                )
            )
    raw.sort()
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "i": None,
                "j": None,
                "raw": [list(p) for p in raw],
                "t": t,
            },
            "terminate · sort emit",
        )
    )
    assert ok_pairs(a, t, raw)
    return raw, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_max_of() -> int:
    result = max_of([3, 1, 4, 1, 5])
    assert result == 5
    assert max_of([-2, -9, -1]) == -1
    try:
        max_of([])
        assert False, "empty domain must refuse"
    except ValueError:
        pass
    return result


def demo_find_first() -> int | None:
    result = find_first([9, 4, 4, 7], 4)
    assert result == 1
    assert find_first([9, 4, 4, 7], 8) is None
    assert find_first([], 1) is None
    assert ok_find([1, 2], 2, 1)
    assert not ok_find([1, 2], 2, 0)
    assert not ok_find([1, 2], 3, 0)
    return result


def demo_reversed_copy() -> list[int]:
    # in-place surface (contract sibling)
    buf = [1, 2, 3, 4]
    id_before = id(buf)
    reverse_inplace(buf)
    assert buf == [4, 3, 2, 1]
    assert id(buf) == id_before
    # copy surface (preferred CLI solver)
    src = [1, 2, 3, 4]
    snap = list(src)
    got = reversed_copy(src)
    assert got == [4, 3, 2, 1]
    assert src == snap
    assert got is not src
    return got


def demo_index_of_label() -> int | None:
    result = index_of_label([10, 20, 30], 20)
    assert result == 1
    assert index_of_label([10, 20, 30], 99) is None
    assert index_of_label([], 0) is None
    assert index_of_label([7], 8) is not -1
    assert decode_or_default([7], 8, default=-1) == -1
    assert decode_or_default([7], 7, default=-1) == 0
    return result


def demo_pair_indices_sum_to() -> list[list[int]]:
    result = pair_indices_sum_to([1, 2, 3, 4], 5)
    assert result == [[0, 3], [1, 2]]
    assert pair_indices_sum_to([5, 5], 10) == [[0, 1]]
    assert pair_indices_sum_to([1], 2) == []
    assert pair_indices_sum_to([], 0) == []
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_CONTRACT = ["note-madp-meta-problem-contract"]
_META_CONTRACT_SELECT = [
    "note-madp-meta-problem-contract",
    "note-madp-meta-select-and-trace",
]
_META_CONTRACT_RESOURCE = [
    "note-madp-meta-problem-contract",
    "note-madp-meta-resource-model",
]
_META_CONTRACT_PROCESS = [
    "note-madp-meta-problem-contract",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b0-empty-domain-refuse",
        band="B0",
        kind="pattern",
        category_id="problem-contract",
        meta_ids=list(_META_CONTRACT),
        title="Empty domain refuse",
        problem=(
            "For a total order over a non-empty finite list, return the greatest "
            "element. Empty domain is out of pre — refuse before any scan."
        ),
        steps=[
            "State pre: xs non-empty list of comparable values",
            "Gate empty before xs[0]",
            "Scan with invariant m is max of prefix seen",
            "Post-check: result is an element of xs and dominates all",
            "Refusal is part of the interface, not an afterthought",
        ],
        input_kind="array_only",
        demo=demo_max_of,
        trace_fn=trace_max_of,
    ),
    Case(
        id="cat-madp-b0-postcondition-oracle",
        band="B0",
        kind="pattern",
        category_id="problem-contract",
        meta_ids=list(_META_CONTRACT_SELECT),
        title="Postcondition oracle",
        problem=(
            "Given integers xs and target x, return any index i with xs[i] == x, "
            "or None if absent. Acceptance is a callable oracle, not a golden "
            "list of samples."
        ),
        steps=[
            "Write ok(xs, x, out) before the finder body",
            "Implement a linear scan that preserves the oracle",
            "After return, assert ok(...)",
            "Keep samples as illustrations only — oracle is SoT",
            "Emit first index or None",
        ],
        input_kind="array_x",
        demo=demo_find_first,
        trace_fn=trace_find_first,
    ),
    Case(
        id="cat-madp-b0-inplace-vs-copy-contract",
        band="B0",
        kind="pattern",
        category_id="problem-contract",
        meta_ids=list(_META_CONTRACT_RESOURCE),
        title="In-place vs copy contract",
        problem=(
            "Two APIs for reverse — in-place (None return, mutates) vs copy "
            "(returns new list, input unchanged). Postcondition must name side "
            "effects and identity of the result buffer. CLI prefers reversed_copy."
        ),
        steps=[
            "Split surfaces: reverse_inplace vs reversed_copy",
            "In-place: same object, values reversed; O(1) aux",
            "Copy: new list equals reverse; input frozen; Θ(n) buffer",
            "Assert both with before/after snapshots",
            "Emit reversed copy for CLI",
        ],
        input_kind="array_only",
        demo=demo_reversed_copy,
        trace_fn=trace_reversed_copy,
    ),
    Case(
        id="cat-madp-b0-not-found-encoding",
        band="B0",
        kind="pattern",
        category_id="problem-contract",
        meta_ids=list(_META_CONTRACT),
        title="Not-found encoding",
        problem=(
            "Search for key x in a list of labels. Miss encoding is fixed as None "
            "(not −1), because −1 is a legal sentinel trap in other APIs."
        ),
        steps=[
            "State Outputs: int index on hit · None on miss · never −1",
            "Implement scan; on miss return None only",
            "Document why −1 is rejected as miss",
            "Assert hit bounds and miss is exactly None",
            "Caller maps MISS to defaults explicitly",
        ],
        input_kind="array_x",
        demo=demo_index_of_label,
        trace_fn=trace_index_of_label,
    ),
    Case(
        id="cat-madp-b0-multi-answer-canonicalize",
        band="B0",
        kind="pattern",
        category_id="problem-contract",
        meta_ids=list(_META_CONTRACT_PROCESS),
        title="Multi-answer canonicalize",
        problem=(
            "Find all unordered pairs of distinct indices (i, j) with i < j and "
            "xs[i] + xs[j] == t. Emit a canonical nested list sorted by (i, j), "
            "no duplicates."
        ),
        steps=[
            "Separate membership from presentation order",
            "Collect raw pairs during progress (any order OK)",
            "Terminate collection; then sort/dedup as emit",
            "Oracle: every pair sums to t, i < j, list strictly sorted",
            "Emit [[i, j], ...] for CLI",
        ],
        input_kind="pair_sum",
        demo=demo_pair_indices_sum_to,
        trace_fn=trace_pair_indices_sum_to,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b0-problem-contract",
    band="B0",
    category_id="problem-contract",
    title="Problem contract",
    case_ids=[c.id for c in CASES],
    summary=(
        "Name the promise before any loop: I/O, pre/post, edges, accept "
        "predicates, mutation policy, not-found encoding, multi-answer "
        "canonicalize. Pure-Python process demos only."
    ),
)
