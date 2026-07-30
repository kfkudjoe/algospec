"""Combinatorics · Permutations B3: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b3/combinatorics-perms/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
CLI primary prefers count (int) for large enumerations; demos keep full KB asserts.
next_permutation CLI: apply once on a copy, return the list after next.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers (hand-rolled permutation process)
# ---------------------------------------------------------------------------


def perms_swap_fix_all(a: list) -> list[list]:
    """All permutations via swap-fix + undo. Manual BT only."""
    n = len(a)
    out: list[list] = []
    path = list(a)

    def dfs(start: int) -> None:
        if start == n:
            out.append(path.copy())
            return
        for i in range(start, n):
            path[start], path[i] = path[i], path[start]
            dfs(start + 1)
            path[start], path[i] = path[i], path[start]

    dfs(0)
    return out


def perms_swap_fix(a: list) -> int:
    """CLI primary: count of swap-fix permutations (n!)."""
    n = len(a)
    path = list(a)
    count = [0]

    def dfs(start: int) -> None:
        if start == n:
            count[0] += 1
            return
        for i in range(start, n):
            path[start], path[i] = path[i], path[start]
            dfs(start + 1)
            path[start], path[i] = path[i], path[start]

    dfs(0)
    return count[0]


def perms_used_mask_all(a: list) -> list[list]:
    """Build perm buffer with used[] flags. Full enumerate."""
    n = len(a)
    out: list[list] = []
    used = [False] * n
    buf: list = []

    def dfs() -> None:
        if len(buf) == n:
            out.append(buf.copy())
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            buf.append(a[i])
            dfs()
            buf.pop()
            used[i] = False

    dfs()
    return out


def perms_used_mask(a: list) -> int:
    """CLI primary: count via used-mask buffer."""
    n = len(a)
    used = [False] * n
    count = [0]

    def dfs(depth: int) -> None:
        if depth == n:
            count[0] += 1
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            dfs(depth + 1)
            used[i] = False

    dfs(0)
    return count[0]


def perms_dedupe_sorted_all(a: list) -> list[list]:
    """Unique perms of multiset. Caller must pass nondecreasing a."""
    n = len(a)
    out: list[list] = []
    used = [False] * n
    buf: list = []

    def dfs() -> None:
        if len(buf) == n:
            out.append(buf.copy())
            return
        for i in range(n):
            if used[i]:
                continue
            if i > 0 and a[i] == a[i - 1] and not used[i - 1]:
                continue
            used[i] = True
            buf.append(a[i])
            dfs()
            buf.pop()
            used[i] = False

    dfs()
    return out


def perms_dedupe_sorted(a: list) -> int:
    """CLI primary: unique multiset perm count (caller-sorted)."""
    n = len(a)
    used = [False] * n
    count = [0]

    def dfs(depth: int) -> None:
        if depth == n:
            count[0] += 1
            return
        for i in range(n):
            if used[i]:
                continue
            if i > 0 and a[i] == a[i - 1] and not used[i - 1]:
                continue
            used[i] = True
            dfs(depth + 1)
            used[i] = False

    dfs(0)
    return count[0]


def partial_perms_all(a: list, k: int) -> list[list]:
    """All length-k ordered selections without replacement. Manual BT."""
    n = len(a)
    if k < 0 or k > n:
        return []
    out: list[list] = []
    used = [False] * n
    buf: list = []

    def dfs() -> None:
        if len(buf) == k:
            out.append(buf.copy())
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            buf.append(a[i])
            dfs()
            buf.pop()
            used[i] = False

    dfs()
    return out


def partial_perms(a: list, k: int) -> int:
    """CLI primary: P(n,k) count."""
    n = len(a)
    if k < 0 or k > n:
        return 0
    used = [False] * n
    count = [0]

    def dfs(depth: int) -> None:
        if depth == k:
            count[0] += 1
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            dfs(depth + 1)
            used[i] = False

    dfs(0)
    return count[0]


def next_permutation(a: list) -> bool:
    """Mutate a to next lex permutation. False if already last (then reverse to first)."""
    n = len(a)
    i = n - 2
    while i >= 0 and a[i] >= a[i + 1]:
        i -= 1
    if i < 0:
        lo, hi = 0, n - 1
        while lo < hi:
            a[lo], a[hi] = a[hi], a[lo]
            lo += 1
            hi -= 1
        return False
    j = n - 1
    while a[j] <= a[i]:
        j -= 1
    a[i], a[j] = a[j], a[i]
    lo, hi = i + 1, n - 1
    while lo < hi:
        a[lo], a[hi] = a[hi], a[lo]
        lo += 1
        hi -= 1
    return True


def next_permutation_once(a: list[int]) -> list[int]:
    """CLI primary: copy a, apply next once, return list after (always a list)."""
    b = list(a)
    next_permutation(b)
    return b


def all_via_next(a0: list) -> list[list]:
    """Enumerate all distinct multiset perms via repeated next_permutation."""
    a = list(a0)
    n = len(a)
    for i in range(n):
        for j in range(0, n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    out = [list(a)]
    while next_permutation(a):
        out.append(list(a))
    return out


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_perms_swap_fix(a: list) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    path = list(a)
    count = [0]
    step = 0
    events.append(
        TraceEvent(step, {"n": n, "path": list(path), "count": 0}, "init copy")
    )

    def dfs(start: int) -> None:
        nonlocal step
        if start == n:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"start": start, "path": list(path), "count": count[0]},
                    "leaf +1",
                )
            )
            return
        for i in range(start, n):
            path[start], path[i] = path[i], path[start]
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "start": start,
                        "i": i,
                        "path": list(path),
                        "count": count[0],
                    },
                    f"swap({start},{i})",
                )
            )
            dfs(start + 1)
            path[start], path[i] = path[i], path[start]
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"start": start, "path": list(path), "count": count[0]},
                    "unswap",
                )
            )

    dfs(0)
    return count[0], events


def trace_perms_used_mask(a: list) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    used = [False] * n
    buf: list = []
    count = [0]
    step = 0
    events.append(TraceEvent(step, {"n": n, "buf": [], "count": 0}, "init"))

    def dfs() -> None:
        nonlocal step
        if len(buf) == n:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "leaf +1",
                )
            )
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "count": count[0]},
                    f"mark+append a[{i}]",
                )
            )
            dfs()
            buf.pop()
            used[i] = False
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "pop+unmark",
                )
            )

    dfs()
    return count[0], events


def trace_perms_dedupe_sorted(a: list) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    used = [False] * n
    buf: list = []
    count = [0]
    step = 0
    events.append(
        TraceEvent(step, {"a": list(a), "buf": [], "count": 0}, "init sorted")
    )

    def dfs() -> None:
        nonlocal step
        if len(buf) == n:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "unique leaf +1",
                )
            )
            return
        for i in range(n):
            if used[i]:
                continue
            if i > 0 and a[i] == a[i - 1] and not used[i - 1]:
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"i": i, "skip": a[i], "count": count[0]},
                        "skip identical twin",
                    )
                )
                continue
            used[i] = True
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "count": count[0]},
                    f"take a[{i}]={a[i]}",
                )
            )
            dfs()
            buf.pop()
            used[i] = False
            step += 1
            events.append(
                TraceEvent(step, {"buf": list(buf), "count": count[0]}, "undo")
            )

    dfs()
    return count[0], events


def trace_partial_perms(a: list, k: int) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    n = len(a)
    step = 0
    if k < 0 or k > n:
        events.append(
            TraceEvent(step, {"n": n, "k": k, "count": 0}, "k out of range → 0")
        )
        return 0, events
    used = [False] * n
    buf: list = []
    count = [0]
    events.append(
        TraceEvent(step, {"n": n, "k": k, "buf": [], "count": 0}, "init")
    )

    def dfs() -> None:
        nonlocal step
        if len(buf) == k:
            count[0] += 1
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"buf": list(buf), "count": count[0]},
                    "partial leaf +1",
                )
            )
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            buf.append(a[i])
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "buf": list(buf), "count": count[0]},
                    f"choose a[{i}]",
                )
            )
            dfs()
            buf.pop()
            used[i] = False
            step += 1
            events.append(
                TraceEvent(step, {"buf": list(buf), "count": count[0]}, "unchoose")
            )

    dfs()
    return count[0], events


def trace_next_permutation_once(
    a: list[int],
) -> tuple[list[int], list[TraceEvent]]:
    events: list[TraceEvent] = []
    b = list(a)
    n = len(b)
    step = 0
    events.append(
        TraceEvent(step, {"a": list(b), "n": n}, "copy input")
    )
    i = n - 2
    while i >= 0 and b[i] >= b[i + 1]:
        i -= 1
    step += 1
    events.append(
        TraceEvent(step, {"pivot_i": i, "a": list(b)}, "find rightmost ascent")
    )
    if i < 0:
        lo, hi = 0, n - 1
        while lo < hi:
            b[lo], b[hi] = b[hi], b[lo]
            lo += 1
            hi -= 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"a": list(b), "advanced": False},
                "no ascent → reverse to first",
            )
        )
        return b, events
    j = n - 1
    while b[j] <= b[i]:
        j -= 1
    step += 1
    events.append(
        TraceEvent(step, {"i": i, "j": j, "a": list(b)}, "find successor j")
    )
    b[i], b[j] = b[j], b[i]
    step += 1
    events.append(
        TraceEvent(step, {"a": list(b)}, f"swap pivot {i} with {j}")
    )
    lo, hi = i + 1, n - 1
    while lo < hi:
        b[lo], b[hi] = b[hi], b[lo]
        lo += 1
        hi -= 1
    step += 1
    events.append(
        TraceEvent(step, {"a": list(b), "advanced": True}, "reverse suffix")
    )
    return b, events


# ---------------------------------------------------------------------------
# Fixture demos — full KB asserts
# ---------------------------------------------------------------------------


def demo_perms_swap_fix() -> int:
    p = perms_swap_fix_all([1, 2, 3])
    assert len(p) == 6
    assert [1, 2, 3] in p and [3, 2, 1] in p
    assert perms_swap_fix_all([]) == [[]]
    assert perms_swap_fix_all([7]) == [[7]]
    assert len(perms_swap_fix_all([1, 2])) == 2
    result = perms_swap_fix([1, 2, 3])
    assert result == 6
    assert perms_swap_fix([]) == 1
    return result


def demo_perms_used_mask() -> int:
    p = perms_used_mask_all([1, 2, 3])
    assert len(p) == 6
    assert [2, 1, 3] in p
    assert perms_used_mask_all([]) == [[]]
    assert len(perms_used_mask_all(["a", "b"])) == 2
    result = perms_used_mask([1, 2, 3])
    assert result == 6
    assert perms_used_mask([]) == 1
    return result


def demo_perms_dedupe_sorted() -> int:
    p = perms_dedupe_sorted_all([1, 1, 2])
    assert len(p) == 3
    assert [1, 1, 2] in p and [1, 2, 1] in p and [2, 1, 1] in p
    assert perms_dedupe_sorted_all([1, 1, 1]) == [[1, 1, 1]]
    assert len(perms_dedupe_sorted_all([1, 2, 3])) == 6
    result = perms_dedupe_sorted([1, 1, 2])
    assert result == 3
    assert perms_dedupe_sorted([1, 1, 1]) == 1
    return result


def demo_partial_perms() -> int:
    p = partial_perms_all([1, 2, 3], 2)
    assert len(p) == 6
    assert [1, 2] in p and [2, 1] in p
    assert partial_perms_all([1, 2, 3], 0) == [[]]
    full = partial_perms_all([1, 2, 3], 3)
    assert len(full) == 6
    assert partial_perms_all([1, 2], 5) == []
    result = partial_perms([1, 2, 3], 2)
    assert result == 6
    assert partial_perms([1, 2, 3], 0) == 1
    assert partial_perms([1, 2], 5) == 0
    return result


def demo_next_permutation_once() -> list[int]:
    a = [1, 2, 3]
    assert next_permutation(a) is True and a == [1, 3, 2]
    assert next_permutation(a) is True and a == [2, 1, 3]
    z = [3, 2, 1]
    assert next_permutation(z) is False and z == [1, 2, 3]
    assert len(all_via_next([1, 2, 3])) == 6
    ms = all_via_next([1, 1, 2])
    assert len(ms) == 3
    result = next_permutation_once([1, 2, 3])
    assert result == [1, 3, 2]
    # original not mutated by once
    src = [1, 3, 2]
    after = next_permutation_once(src)
    assert src == [1, 3, 2] and after == [2, 1, 3]
    last = next_permutation_once([3, 2, 1])
    assert last == [1, 2, 3]
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_RC = ["note-madp-meta-recursive-combinatorics"]
_META_RC_PM = [
    "note-madp-meta-recursive-combinatorics",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b3-swap-fix-perms-backtrack",
        band="B3",
        kind="pattern",
        category_id="combinatorics-perms",
        meta_ids=list(_META_RC_PM),
        title="Swap fix perms backtrack",
        problem=(
            "All n! permutations via swap-fix + undo; in-place on path array. "
            "CLI primary returns count."
        ),
        steps=[
            "path = a.copy()",
            "dfs(start): if start==n count++ (CLI) or emit path.copy()",
            "for i in start..n-1: swap(start,i); dfs(start+1); swap undo",
            "Always restore after recurse",
        ],
        input_kind="array_only",
        demo=demo_perms_swap_fix,
        trace_fn=trace_perms_swap_fix,
    ),
    Case(
        id="cat-madp-b3-used-mask-build-perm-buffer",
        band="B3",
        kind="pattern",
        category_id="combinatorics-perms",
        meta_ids=list(_META_RC),
        title="Used mask build perm buffer",
        problem=(
            "Build perm buffer with bool used[i]; emit when len(buf)==n. "
            "CLI primary returns count."
        ),
        steps=[
            "used = [False]*n; buf=[]",
            "dfs: if len(buf)==n count++",
            "for i if not used: mark, append, dfs, pop, unmark",
            "No index reuse",
        ],
        input_kind="array_only",
        demo=demo_perms_used_mask,
        trace_fn=trace_perms_used_mask,
    ),
    Case(
        id="cat-madp-b3-dedupe-sorted-skip-identical",
        band="B3",
        kind="pattern",
        category_id="combinatorics-perms",
        meta_ids=list(_META_RC_PM),
        title="Dedupe sorted skip identical",
        problem=(
            "Multiset perms: caller-sorted input; skip identical neighbor when "
            "prior twin still free. CLI primary returns unique count."
        ),
        steps=[
            "assume a sorted ascending",
            "used[] + buffer",
            "if i>0 and a[i]==a[i-1] and not used[i-1]: continue",
            "emit unique perms only (count for CLI)",
        ],
        input_kind="array_only",
        demo=demo_perms_dedupe_sorted,
        trace_fn=trace_perms_dedupe_sorted,
    ),
    Case(
        id="cat-madp-b3-k-length-partial-perm-stop",
        band="B3",
        kind="pattern",
        category_id="combinatorics-perms",
        meta_ids=list(_META_RC_PM),
        title="K length partial perm stop",
        problem=(
            "Emit length-k partial perms P(n,k); stop when len(buf)==k. "
            "CLI primary returns count; k=0 → 1; k>n → 0."
        ),
        steps=[
            "used[] + buf",
            "if len(buf)==k: count++ return",
            "else try unused elems",
            "k=0 → one empty (count 1)",
        ],
        input_kind="array_k",
        demo=demo_partial_perms,
        trace_fn=trace_partial_perms,
    ),
    Case(
        id="cat-madp-b3-next-perm-lex-successor-step",
        band="B3",
        kind="pattern",
        category_id="combinatorics-perms",
        meta_ids=list(_META_RC),
        title="Next perm lex successor step",
        problem=(
            "In-place next permutation in lex order. CLI primary: copy input, "
            "apply once, return the list after (last → reverse to first)."
        ),
        steps=[
            "find rightmost i with a[i]<a[i+1]",
            "if none reverse all → first (was last)",
            "find rightmost j>i with a[j]>a[i]; swap",
            "reverse a[i+1..]",
            "CLI returns mutated copy as list",
        ],
        input_kind="array_only",
        demo=demo_next_permutation_once,
        trace_fn=trace_next_permutation_once,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b3-combinatorics-perms",
    band="B3",
    category_id="combinatorics-perms",
    title="Combinatorics · Permutations",
    case_ids=[c.id for c in CASES],
    summary=(
        "Ordered arrangements: swap-fix n!, used-mask buffer, multiset dedupe, "
        "k-partial P(n,k), in-place lex next. Count-first CLI; full demos."
    ),
)
