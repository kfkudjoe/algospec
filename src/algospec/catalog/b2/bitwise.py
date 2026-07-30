"""Bitwise B2: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b2/bitwise/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (hand-rolled bit process)
# ---------------------------------------------------------------------------


def xor_cancel_pairs(a: list[int]) -> int:
    """Every value appears twice except one; return the singleton via XOR fold."""
    x = 0
    for v in a:
        x ^= v
    return x


def set_bit(n: int, k: int) -> int:
    """Set bit k (0-based from LSB): n | (1 << k)."""
    return n | (1 << k)


def clear_bit(n: int, k: int) -> int:
    """Clear bit k: n & ~(1 << k)."""
    return n & ~(1 << k)


def test_bit(n: int, k: int) -> int:
    """Test bit k: (n >> k) & 1."""
    return (n >> k) & 1


def toggle_bit(n: int, k: int) -> int:
    """Toggle bit k: n ^ (1 << k)."""
    return n ^ (1 << k)


def popcount(n: int) -> int:
    """Kernighan: clear lowest set bit until zero. Non-negative domain."""
    if n < 0:
        raise ValueError("non-negative only")
    c = 0
    x = n
    while x:
        x &= x - 1
        c += 1
    return c


def is_power_of_two(n: int) -> bool:
    """True iff n has exactly one bit set (n > 0)."""
    return n > 0 and (n & (n - 1)) == 0


def subset_masks(a: list) -> list[list]:
    """Enumerate all subsets via masks 0..2^n-1. Manual bit loops only."""
    n = len(a)
    out: list[list] = []
    total = 1 << n
    for mask in range(total):
        cur: list = []
        for i in range(n):
            if mask & (1 << i):
                cur.append(a[i])
        out.append(cur)
    return out


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_xor_cancel_pairs(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through XOR fold that cancels pairs."""
    events: list[TraceEvent] = []
    x = 0
    step = 0
    events.append(
        TraceEvent(step, {"i": None, "v": None, "x": x}, "init")
    )
    for i, v in enumerate(a):
        x ^= v
        step += 1
        events.append(
            TraceEvent(step, {"i": i, "v": v, "x": x}, f"x ^= {v}")
        )
    return x, events


def trace_set_bit(n: int, k: int) -> tuple[int, list[TraceEvent]]:
    """Step through set_bit(n, k) with mask construction."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "k": k, "mask": None, "result": None}, "init")
    )
    mask = 1 << k
    step += 1
    events.append(
        TraceEvent(
            step,
            {"n": n, "k": k, "mask": mask, "result": None},
            f"mask = 1 << {k}",
        )
    )
    result = n | mask
    step += 1
    events.append(
        TraceEvent(
            step,
            {"n": n, "k": k, "mask": mask, "result": result},
            f"result = n | mask = {result}",
        )
    )
    return result, events


def trace_popcount(n: int) -> tuple[int, list[TraceEvent]]:
    """Step through Kernighan clear-lowest-bit loop."""
    if n < 0:
        raise ValueError("non-negative only")
    events: list[TraceEvent] = []
    step = 0
    x = n
    c = 0
    events.append(
        TraceEvent(step, {"x": x, "c": c}, "init")
    )
    while x:
        x &= x - 1
        c += 1
        step += 1
        events.append(
            TraceEvent(step, {"x": x, "c": c}, "clear lowest 1-bit")
        )
    if step == 0:
        events.append(
            TraceEvent(1, {"x": 0, "c": 0}, "zero → popcount 0")
        )
    return c, events


def trace_is_power_of_two(n: int) -> tuple[bool, list[TraceEvent]]:
    """Step through single-bit power-of-two check."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "result": None}, "init")
    )
    if n <= 0:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"n": n, "result": False},
                "n<=0 → False",
            )
        )
        return False, events
    cleared = n & (n - 1)
    result = cleared == 0
    step += 1
    events.append(
        TraceEvent(
            step,
            {"n": n, "n_and_n_minus_1": cleared, "result": result},
            f"(n & (n-1))==0 → {result}",
        )
    )
    return result, events


def trace_subset_masks(a: list) -> tuple[list[list], list[TraceEvent]]:
    """Step through mask enumeration of all subsets."""
    events: list[TraceEvent] = []
    n = len(a)
    total = 1 << n
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "total": total, "mask": None, "subset": None},
            "init",
        )
    )
    out: list[list] = []
    for mask in range(total):
        cur: list = []
        for i in range(n):
            if mask & (1 << i):
                cur.append(a[i])
        out.append(list(cur))
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "n": n,
                    "total": total,
                    "mask": mask,
                    "subset": list(cur),
                },
                f"mask={mask}",
            )
        )
    return out, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_xor_cancel_pairs() -> int:
    result = xor_cancel_pairs([2, 3, 2, 4, 4])
    assert result == 3
    assert xor_cancel_pairs([1]) == 1
    assert xor_cancel_pairs([5, 5, 7, 7, 9]) == 9
    assert xor_cancel_pairs([0, 0, 0]) == 0
    return result


def demo_set_clear_test() -> int:
    """Chain set/clear/test (and toggle); return final value after chain."""
    x = 0b0000
    x = set_bit(x, 1)
    x = set_bit(x, 3)
    assert x == 0b1010
    assert test_bit(x, 1) == 1
    assert test_bit(x, 2) == 0
    x = clear_bit(x, 1)
    assert x == 0b1000
    x = toggle_bit(x, 0)
    assert x == 0b1001
    x = toggle_bit(x, 0)
    assert x == 0b1000
    # primary solver smoke: set_bit(n, k)
    assert set_bit(0, 1) == 2
    assert set_bit(0b1000, 0) == 0b1001
    return x


def demo_popcount() -> int:
    result = popcount(0b1011)
    assert result == 3
    assert popcount(0) == 0
    assert popcount(0b1000) == 1
    assert popcount(0b1111) == 4
    for v in range(0, 64):
        assert popcount(v) == bin(v).count("1")
    return result


def demo_is_power_of_two() -> bool:
    result = is_power_of_two(8)
    assert result is True
    assert is_power_of_two(1)
    assert is_power_of_two(2)
    assert is_power_of_two(1024)
    assert not is_power_of_two(0)
    assert not is_power_of_two(3)
    assert not is_power_of_two(6)
    assert not is_power_of_two(-8)
    for k in range(0, 12):
        assert is_power_of_two(1 << k)
    return result


def demo_subset_masks() -> list[list]:
    result = subset_masks([1, 2])
    assert result == [[], [1], [2], [1, 2]]
    assert len(subset_masks([1, 2, 3])) == 8
    assert subset_masks([]) == [[]]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_MOTION_INV = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-invariant-progress",
]
_META_MOTION_ADT = [
    "note-madp-meta-iterative-motion",
    "note-madp-meta-adt-structure",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b2-xor-cancel-pair-scan",
        band="B2",
        kind="pattern",
        category_id="bitwise",
        meta_ids=list(_META_MOTION_INV),
        title="XOR cancel pair scan",
        problem=(
            "All values appear twice except one singleton. Fold with XOR: "
            "pairs cancel (v^v=0) and the lonely value remains."
        ),
        steps=[
            "x = 0",
            "For each v: x ^= v",
            "Return x (the unpaired value)",
            "Identity: x^0=x, v^v=0, associative",
            "Pin pair multiplicity — triples leave a residue",
        ],
        input_kind="array_only",
        demo=demo_xor_cancel_pairs,
        trace_fn=trace_xor_cancel_pairs,
    ),
    Case(
        id="cat-madp-b2-set-clear-test-shift-mask",
        band="B2",
        kind="pattern",
        category_id="bitwise",
        meta_ids=list(_META_MOTION_INV),
        title="Set clear test shift mask",
        problem=(
            "Bit mask primitives on integer n at 0-based bit index k: "
            "set = n|(1<<k), clear = n&~(1<<k), test = (n>>k)&1. "
            "Primary solver is set_bit(n, k)."
        ),
        steps=[
            "mask = 1 << k",
            "set: n | mask",
            "clear: n & ~mask",
            "test: (n >> k) & 1",
            "toggle: n ^ mask (demo chain)",
        ],
        input_kind="scalar_nk",
        demo=demo_set_clear_test,
        trace_fn=trace_set_bit,
    ),
    Case(
        id="cat-madp-b2-popcount-kernel-loop",
        band="B2",
        kind="pattern",
        category_id="bitwise",
        meta_ids=list(_META_MOTION_INV),
        title="Popcount kernel loop",
        problem=(
            "Count set bits via Brian Kernighan loop: repeatedly clear the "
            "lowest 1-bit with x &= x-1 until zero. Non-negative domain."
        ),
        steps=[
            "Reject n < 0",
            "c = 0; x = n",
            "While x: x &= x-1; c += 1",
            "Return c",
            "Each iteration removes exactly one set bit",
        ],
        input_kind="scalar_n",
        demo=demo_popcount,
        trace_fn=trace_popcount,
    ),
    Case(
        id="cat-madp-b2-power-of-two-single-bit-check",
        band="B2",
        kind="pattern",
        category_id="bitwise",
        meta_ids=list(_META_MOTION_INV),
        title="Power of two single bit check",
        problem=(
            "True iff n is a positive power of two (exactly one bit set): "
            "n > 0 and (n & (n-1)) == 0. Guard n<=0 (0 is not a power of two)."
        ),
        steps=[
            "If n <= 0 → False",
            "Compute n & (n-1)",
            "Return equality to 0",
            "Family 1<<k all True",
            "Reject multi-bit and non-positive",
        ],
        input_kind="scalar_n",
        demo=demo_is_power_of_two,
        trace_fn=trace_is_power_of_two,
    ),
    Case(
        id="cat-madp-b2-subset-masks-manual-enumerate",
        band="B2",
        kind="pattern",
        category_id="bitwise",
        meta_ids=list(_META_MOTION_ADT),
        title="Subset masks manual enumerate",
        problem=(
            "Enumerate all 2^n subsets of array a by hand-rolled mask loop "
            "0..2^n-1; bit i includes a[i]. No itertools."
        ),
        steps=[
            "n = len(a); total = 1 << n",
            "For mask in 0..total-1",
            "Collect a[i] where mask & (1<<i)",
            "Append subset (empty elems → [[]])",
            "Return list of lists in mask order",
        ],
        input_kind="array_only",
        demo=demo_subset_masks,
        trace_fn=trace_subset_masks,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b2-bitwise",
    band="B2",
    category_id="bitwise",
    title="Bitwise",
    case_ids=[c.id for c in CASES],
    summary=(
        "Bit vectors: XOR pair-cancel, set/clear/test masks, Kernighan popcount, "
        "power-of-two single-bit check, manual subset masks. Pure-Python process demos only."
    ),
)
