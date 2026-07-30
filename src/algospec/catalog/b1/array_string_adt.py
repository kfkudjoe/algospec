"""Array/string ADT B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/array-string-adt/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers (CLI-friendly primary results)
# ---------------------------------------------------------------------------


def reverse_window_inplace(a: list[int], lo: int, hi: int) -> None:
    """Reverse a[lo:hi) in place.

    Pre:  0 <= lo <= hi <= len(a); a mutable.
    Post: window reversed; outside frozen; same id(a). O(1) aux.
    """
    if hi - lo <= 1:
        return
    i, j = lo, hi - 1
    while i < j:
        a[i], a[j] = a[j], a[i]
        i += 1
        j -= 1


def reverse_window_copy(a: list[int], lo: int, hi: int) -> list[int]:
    """Return a copy of a with a[lo:hi) reversed; leave a unchanged.

    Pre:  0 <= lo <= hi <= len(a).
    CLI primary for reverse-inplace-window (list_lr → left=lo, right=hi).
    """
    n = len(a)
    if not (0 <= lo <= hi <= n):
        raise ValueError(f"illegal window lo={lo} hi={hi} n={n}")
    out = list(a)
    reverse_window_inplace(out, lo, hi)
    return out


def rotate_left(a: list[int], k: int) -> list[int]:
    """Left-rotate a by k via triple reverse; return new list (a unchanged).

    Post: result[i] == original[(i+k) % n] for n>0; empty → [].
    """
    n = len(a)
    if n <= 1:
        return list(a)
    k = k % n
    if k == 0:
        return list(a)
    out = list(a)
    reverse_window_inplace(out, 0, n)
    reverse_window_inplace(out, 0, n - k)
    reverse_window_inplace(out, n - k, n)
    return out


def slice_sum(a: list[int], lo: int, hi: int) -> int:
    """Sum of a[lo:hi) under half-open bounds.

    Pre:  0 <= lo <= hi <= len(a).
    Raises ValueError on illegal bounds (not silent empty).
    """
    n = len(a)
    if not (0 <= lo <= hi <= n):
        raise ValueError(f"illegal slice bounds lo={lo} hi={hi} n={n}")
    total = 0
    for i in range(lo, hi):
        total += a[i]
    return total


def reverse_char_buffer(buf: list[str]) -> None:
    """Reverse a mutable char buffer in place. O(1) aux; same object."""
    lo, hi = 0, len(buf) - 1
    while lo < hi:
        buf[lo], buf[hi] = buf[hi], buf[lo]
        lo += 1
        hi -= 1


def reverse_string(s: str) -> str:
    """Return a new string that is the reverse of s; leave s unchanged.

    Space: Θ(n) for the result buffer (declared).
    """
    n = len(s)
    chars: list[str] = []
    for i in range(n - 1, -1, -1):
        chars.append(s[i])
    return "".join(chars)


def max_scan(a: list[int]) -> int:
    """Return max of a via index scan.

    Pre:  a non-empty.
    Raises ValueError on empty domain.
    """
    n = len(a)
    if n == 0:
        raise ValueError("max_scan on empty sequence")
    best = a[0]
    for i in range(1, n):
        if a[i] > best:
            best = a[i]
    return best


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_reverse_window_copy(
    a: list[int], lo: int, hi: int
) -> tuple[list[int], list[TraceEvent]]:
    """Step two-pointer reverse of a[lo:hi) on a working copy."""
    n = len(a)
    events: list[TraceEvent] = []
    step = 0
    if not (0 <= lo <= hi <= n):
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "n": n, "a": list(a)},
                "illegal bounds → refuse",
            )
        )
        raise ValueError(f"illegal window lo={lo} hi={hi} n={n}")
    out = list(a)
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "i": None, "j": None, "a": list(out)},
            "init copy",
        )
    )
    if hi - lo <= 1:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "i": None, "j": None, "a": list(out)},
                "empty/unit window identity",
            )
        )
        return out, events
    i, j = lo, hi - 1
    while i < j:
        out[i], out[j] = out[j], out[i]
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "i": i, "j": j, "a": list(out)},
                "swap ends",
            )
        )
        i += 1
        j -= 1
    step += 1
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "i": i, "j": j, "a": list(out)},
            "done",
        )
    )
    return out, events


def trace_rotate_left(a: list[int], k: int) -> tuple[list[int], list[TraceEvent]]:
    """Step triple-reverse left rotate; emit after each reverse phase."""
    events: list[TraceEvent] = []
    step = 0
    n = len(a)
    out = list(a)
    events.append(
        TraceEvent(
            step,
            {"k": k, "k_mod": None, "phase": "init", "a": list(out)},
            "init",
        )
    )
    if n <= 1:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"k": k, "k_mod": 0, "phase": "identity", "a": list(out)},
                "n<=1 identity",
            )
        )
        return out, events
    k_mod = k % n
    if k_mod == 0:
        step += 1
        events.append(
            TraceEvent(
                step,
                {"k": k, "k_mod": 0, "phase": "identity", "a": list(out)},
                "k % n == 0 identity",
            )
        )
        return out, events
    reverse_window_inplace(out, 0, n)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"k": k, "k_mod": k_mod, "phase": "rev_all", "a": list(out)},
            "reverse whole",
        )
    )
    reverse_window_inplace(out, 0, n - k_mod)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"k": k, "k_mod": k_mod, "phase": "rev_prefix", "a": list(out)},
            "reverse prefix n-k",
        )
    )
    reverse_window_inplace(out, n - k_mod, n)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"k": k, "k_mod": k_mod, "phase": "rev_suffix", "a": list(out)},
            "reverse suffix k",
        )
    )
    return out, events


def trace_slice_sum(
    a: list[int], lo: int, hi: int
) -> tuple[int, list[TraceEvent]]:
    """Step half-open sum over a[lo:hi)."""
    events: list[TraceEvent] = []
    step = 0
    n = len(a)
    if not (0 <= lo <= hi <= n):
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "n": n, "total": None, "i": None},
                "illegal bounds → refuse",
            )
        )
        raise ValueError(f"illegal slice bounds lo={lo} hi={hi} n={n}")
    total = 0
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "n": n, "total": 0, "i": None},
            "init half-open",
        )
    )
    for i in range(lo, hi):
        total += a[i]
        step += 1
        events.append(
            TraceEvent(
                step,
                {"lo": lo, "hi": hi, "n": n, "total": total, "i": i},
                "add a[i]",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"lo": lo, "hi": hi, "n": n, "total": total, "i": None},
            "done",
        )
    )
    return total, events


def trace_reverse_string(s: str) -> tuple[str, list[TraceEvent]]:
    """Step reverse of immutable string via char buffer build."""
    events: list[TraceEvent] = []
    step = 0
    n = len(s)
    chars: list[str] = []
    events.append(
        TraceEvent(
            step,
            {"i": None, "chars": "", "n": n},
            "init (immutable source)",
        )
    )
    for i in range(n - 1, -1, -1):
        chars.append(s[i])
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "chars": "".join(chars), "n": n},
                "append s[i]",
            )
        )
    result = "".join(chars)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": None, "chars": result, "n": n},
            "join",
        )
    )
    return result, events


def trace_max_scan(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step index scan for maximum; refuse empty."""
    events: list[TraceEvent] = []
    step = 0
    n = len(a)
    if n == 0:
        events.append(
            TraceEvent(step, {"i": None, "best": None, "n": 0}, "empty → refuse")
        )
        raise ValueError("max_scan on empty sequence")
    best = a[0]
    events.append(
        TraceEvent(
            step, {"i": 0, "best": best, "cand": a[0], "n": n}, "seed a[0]"
        )
    )
    for i in range(1, n):
        if a[i] > best:
            best = a[i]
            note = "cand > best → update"
        else:
            note = "cand ≤ best → keep"
        step += 1
        events.append(
            TraceEvent(
                step, {"i": i, "best": best, "cand": a[i], "n": n}, note
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step, {"i": None, "best": best, "cand": None, "n": n}, "post: max"
        )
    )
    return best, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_reverse_window_copy() -> list[int]:
    src = [0, 1, 2, 3, 4, 5]
    result = reverse_window_copy(src, 1, 5)
    assert result == [0, 4, 3, 2, 1, 5]
    assert src == [0, 1, 2, 3, 4, 5]
    # in-place surface identity
    buf = [0, 1, 2, 3, 4, 5]
    id0 = id(buf)
    reverse_window_inplace(buf, 1, 5)
    assert buf == [0, 4, 3, 2, 1, 5]
    assert id(buf) == id0
    xs = [9, 8]
    reverse_window_inplace(xs, 0, 0)
    assert xs == [9, 8]
    reverse_window_inplace(xs, 0, 2)
    assert xs == [8, 9]
    one = [7]
    reverse_window_inplace(one, 0, 1)
    assert one == [7]
    assert reverse_window_copy([1, 2, 3], 0, 3) == [3, 2, 1]
    return result


def demo_rotate_left() -> list[int]:
    def oracle_left(orig: list[int], k: int) -> list[int]:
        n = len(orig)
        if n == 0:
            return []
        k = k % n
        return [orig[(i + k) % n] for i in range(n)]

    for src, k in [
        ([1, 2, 3, 4, 5], 2),
        ([1, 2, 3], 0),
        ([1], 5),
        ([], 3),
        ([0, 1, 2, 3], -1),
    ]:
        got = rotate_left(src, k)
        assert got == oracle_left(src, k)
        assert src == list(src)  # original frozen
    result = rotate_left([1, 2, 3, 4, 5], 2)
    assert result == [3, 4, 5, 1, 2]
    return result


def demo_slice_sum() -> int:
    a = [10, 20, 30, 40, 50]
    result = slice_sum(a, 1, 4)
    assert result == 20 + 30 + 40
    assert slice_sum(a, 0, 0) == 0
    assert slice_sum(a, 2, 2) == 0
    assert slice_sum(a, 0, 5) == sum(a)
    assert a == [10, 20, 30, 40, 50]
    for bad in [(-1, 2), (0, 6), (3, 2), (5, 4)]:
        try:
            slice_sum(a, bad[0], bad[1])
            assert False, "expected ValueError"
        except ValueError:
            pass
    return result


def demo_reverse_string() -> str:
    buf = list("abcd")
    id_b = id(buf)
    reverse_char_buffer(buf)
    assert buf == ["d", "c", "b", "a"]
    assert id(buf) == id_b
    src = "abcd"
    snap = src
    result = reverse_string(src)
    assert result == "dcba"
    assert src == snap
    assert reverse_string("") == ""
    assert reverse_string("x") == "x"
    return result


def demo_max_scan() -> int:
    result = max_scan([2, 5, 1, 8, 4])
    assert result == 8
    assert max_scan([3]) == 3
    assert max_scan([-3, -1, -7]) == -1
    src = [1, 2]
    assert max_scan(src) == 2 and src == [1, 2]
    try:
        max_scan([])
        assert False, "expected ValueError"
    except ValueError:
        pass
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
        id="cat-madp-b1-reverse-inplace-window",
        band="B1",
        kind="pattern",
        category_id="array-string-adt",
        meta_ids=list(_META_ADT_INV),
        title="Reverse in-place window",
        problem=(
            "Reverse a half-open window a[lo:hi) in place (O(1) aux, same object). "
            "CLI primary reverse_window_copy returns a list with that window reversed."
        ),
        steps=[
            "Fix bounds 0 ≤ lo ≤ hi ≤ n; work indices lo..hi-1",
            "Two pointers i,j at window ends; swap while i < j",
            "Invariant: outer fixed zones grow; middle shrinks",
            "Outside window frozen; identity preserved on in-place surface",
            "Emit copy with window reversed for CLI",
        ],
        input_kind="list_lr",
        demo=demo_reverse_window_copy,
        trace_fn=trace_reverse_window_copy,
    ),
    Case(
        id="cat-madp-b1-rotate-k-triple-reverse",
        band="B1",
        kind="pattern",
        category_id="array-string-adt",
        meta_ids=list(_META_ADT_INV),
        title="Rotate k triple reverse",
        problem=(
            "Left-rotate array by k positions via three reverses: whole, then "
            "prefix n-k, then suffix k. k any int (normalize mod n)."
        ),
        steps=[
            "n≤1 or k%n==0 → identity",
            "reverse a[0:n)",
            "reverse a[0:n-k)",
            "reverse a[n-k:n)",
            "Emit rotated list (CLI non-mutating)",
        ],
        input_kind="array_k",
        demo=demo_rotate_left,
        trace_fn=trace_rotate_left,
    ),
    Case(
        id="cat-madp-b1-half-open-slice-bounds",
        band="B1",
        kind="pattern",
        category_id="array-string-adt",
        meta_ids=list(_META_ADT),
        title="Half-open slice bounds",
        problem=(
            "Sum a[lo:hi) under half-open contract: length hi-lo; legal iff "
            "0 ≤ lo ≤ hi ≤ n. Illegal bounds raise — not silent empty."
        ),
        steps=[
            "Pin half-open in Spec before any loop",
            "Guard: refuse lo/hi outside [0,n] or lo > hi",
            "Iterate i in range(lo, hi) — hi exclusive",
            "Assert length and content against list-slice oracle",
            "Emit integer sum",
        ],
        input_kind="list_lr",
        demo=demo_slice_sum,
        trace_fn=trace_slice_sum,
    ),
    Case(
        id="cat-madp-b1-char-buffer-vs-immutable-string",
        band="B1",
        kind="pattern",
        category_id="array-string-adt",
        meta_ids=list(_META_ADT),
        title="Char buffer vs immutable string",
        problem=(
            "Two reverse surfaces: mutable char buffer (in-place swaps) vs "
            "immutable str (return new string). CLI primary is reverse_string."
        ),
        steps=[
            "Split APIs by representation: buffer mutate vs str rebuild",
            "Buffer: swap ends on list of chars; same object",
            "String: walk reverse indices into new buffer; original frozen",
            "Assert identity / content policies separately",
            "Emit reversed string",
        ],
        input_kind="string_only",
        demo=demo_reverse_string,
        trace_fn=trace_reverse_string,
    ),
    Case(
        id="cat-madp-b1-index-scan-empty-unit",
        band="B1",
        kind="pattern",
        category_id="array-string-adt",
        meta_ids=list(_META_ADT),
        title="Index scan empty and unit",
        problem=(
            "Linear index scan for maximum with explicit empty refuse and unit "
            "seed. n=0 raises; n=1 returns the only element; n≥2 scans from 1."
        ),
        steps=[
            "Enumerate sizes 0, 1, ≥2 before coding the loop",
            "Empty → raise (not sentinel-by-accident)",
            "Unit → seed = a[0], no loop",
            "n≥2 → seed a[0], scan [1, n)",
            "Emit integer max",
        ],
        input_kind="array_only",
        demo=demo_max_scan,
        trace_fn=trace_max_scan,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-array-string-adt",
    band="B1",
    category_id="array-string-adt",
    title="Array string adt",
    case_ids=[c.id for c in CASES],
    summary=(
        "Contiguous sequence ADT: in-place window reverse, triple-reverse "
        "rotate, half-open slice sum, char-buffer vs str reverse, max scan "
        "with empty refuse. Pure-Python process demos only."
    ),
)
