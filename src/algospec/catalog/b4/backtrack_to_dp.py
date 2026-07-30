"""Backtrack→DP B4: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b4/backtrack-to-dp/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def fib_bare(n: int, calls: list | None = None) -> int:
    """Bare recursive fib — exponential BT-shaped tree. No memo."""
    if calls is not None:
        calls[0] += 1
    if n <= 1:
        return n
    return fib_bare(n - 1, calls) + fib_bare(n - 2, calls)


def fib_memo(
    n: int, memo: dict | None = None, calls: list | None = None
) -> int:
    """Same recurrence with return-value memo dict.

    Pre:  n >= 0.
    Post: F(n); each k in 0..n solved at most once for compute.
    """
    if memo is None:
        memo = {}
    if calls is not None:
        calls[0] += 1
    if n in memo:
        return memo[n]
    if n <= 1:
        memo[n] = n
        return n
    memo[n] = fib_memo(n - 1, memo, calls) + fib_memo(n - 2, memo, calls)
    return memo[n]


def knapsack_td(weights: list[int], values: list[int], cap: int) -> int:
    """0/1 knapsack top-down; memo key = (i, rem) tuple.

    Pre:  len(weights)==len(values); weights[i] > 0 when used; cap >= 0.
    Post: max total value with weight sum <= cap.
    """
    n = len(weights)
    memo: dict[tuple[int, int], int] = {}

    def dp(i: int, rem: int) -> int:
        if i == n:
            return 0
        key = (i, rem)
        if key in memo:
            return memo[key]
        best = dp(i + 1, rem)
        if weights[i] <= rem:
            t = values[i] + dp(i + 1, rem - weights[i])
            if t > best:
                best = t
        memo[key] = best
        return best

    return dp(0, cap)


def knapsack_td_lists(streams: list[list[int]]) -> int:
    """CLI primary: lists kind = weights | values | [cap]."""
    weights = list(streams[0]) if streams else []
    values = list(streams[1]) if len(streams) > 1 else []
    cap = 0
    if len(streams) > 2 and streams[2]:
        cap = streams[2][0]
    # align lengths if streams uneven — use shorter
    m = len(weights) if len(weights) <= len(values) else len(values)
    return knapsack_td(weights[:m], values[:m], cap)


def grid_path_count(m: int, n: int) -> int:
    """Number of right/down paths from (0,0) to (m-1,n-1). Memo count only.

    Pre:  m >= 1, n >= 1 (degenerate 0-row/col → 0).
    Post: binomial C(m+n-2, m-1); no path lists allocated.
    """
    if m < 1 or n < 1:
        return 0
    memo: dict[tuple[int, int], int] = {}

    def ways(r: int, c: int) -> int:
        if r >= m or c >= n:
            return 0
        if r == m - 1 and c == n - 1:
            return 1
        key = (r, c)
        if key in memo:
            return memo[key]
        memo[key] = ways(r + 1, c) + ways(r, c + 1)
        return memo[key]

    return ways(0, 0)


def coin_change_td(coins: list[int], amount: int) -> int:
    """Min coins top-down. -1 if impossible."""
    memo: dict[int, int] = {0: 0}

    def dp(x: int) -> int:
        if x < 0:
            return -1
        if x in memo:
            return memo[x]
        best = -1
        for c in coins:
            sub = dp(x - c)
            if sub < 0:
                continue
            cand = sub + 1
            if best < 0 or cand < best:
                best = cand
        memo[x] = best
        return best

    return dp(amount)


def coin_change_bu(coins: list[int], amount: int) -> int:
    """Same recurrence bottom-up. -1 if impossible.

    Pre:  coins non-negative ints; amount >= 0.
    Post: min number of coins summing to amount, or -1.
    """
    if amount < 0:
        return -1
    INF = amount + 1
    dp = [INF] * (amount + 1)
    dp[0] = 0
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
    return -1 if dp[amount] > amount else dp[amount]


def subset_sum_overlap(a: list[int], target: int):
    """Bare reachability; return (reachable, overlap_hits, entry_counts).

    overlap_hits = number of state keys entered more than once.
    """
    counts: dict[tuple[int, int], int] = {}

    def dfs(i: int, rem: int) -> bool:
        key = (i, rem)
        counts[key] = counts.get(key, 0) + 1
        if rem == 0:
            return True
        if i == len(a) or rem < 0:
            return False
        return dfs(i + 1, rem) or dfs(i + 1, rem - a[i])

    ok = dfs(0, target)
    overlap = sum(1 for c in counts.values() if c > 1)
    return ok, overlap, counts


def subset_sum_memo(a: list[int], target: int) -> bool:
    """Subset-sum reachability with memo on (i, rem).

    Pre:  a ints; target int.
    Post: True iff some subset sums to target.
    """
    memo: dict[tuple[int, int], bool] = {}

    def dfs(i: int, rem: int) -> bool:
        if rem == 0:
            return True
        if i == len(a) or rem < 0:
            return False
        key = (i, rem)
        if key in memo:
            return memo[key]
        memo[key] = dfs(i + 1, rem) or dfs(i + 1, rem - a[i])
        return memo[key]

    return dfs(0, target)


# ---------------------------------------------------------------------------
# Trace steppers (result must match CLI primary solvers)
# ---------------------------------------------------------------------------


def trace_fib_memo(n: int) -> tuple[int, list[TraceEvent]]:
    """Step through memoized fib; emit hit/miss and write-backs."""
    events: list[TraceEvent] = []
    memo: dict[int, int] = {}
    step = 0
    events.append(TraceEvent(step, {"n": n, "memo": {}}, "init"))

    def dp(k: int) -> int:
        nonlocal step
        if k in memo:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"k": k, "hit": memo[k], "memo": dict(memo)},
                    f"hit memo[{k}]={memo[k]}",
                )
            )
            return memo[k]
        if k <= 1:
            memo[k] = k
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"k": k, "val": k, "memo": dict(memo)},
                    f"base F({k})={k}",
                )
            )
            return k
        step += 1
        events.append(
            TraceEvent(
                step,
                {"k": k, "memo": dict(memo)},
                f"miss compute F({k})",
            )
        )
        left = dp(k - 1)
        right = dp(k - 2)
        memo[k] = left + right
        step += 1
        events.append(
            TraceEvent(
                step,
                {"k": k, "val": memo[k], "memo": dict(memo)},
                f"write memo[{k}]={memo[k]}",
            )
        )
        return memo[k]

    result = dp(n)
    return result, events


def trace_knapsack_td(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    """Step through 0/1 knapsack; lists = weights | values | [cap]."""
    events: list[TraceEvent] = []
    weights = list(streams[0]) if streams else []
    values = list(streams[1]) if len(streams) > 1 else []
    cap = 0
    if len(streams) > 2 and streams[2]:
        cap = streams[2][0]
    m = len(weights) if len(weights) <= len(values) else len(values)
    weights = weights[:m]
    values = values[:m]
    n = len(weights)
    memo: dict[tuple[int, int], int] = {}
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "weights": list(weights),
                "values": list(values),
                "cap": cap,
                "memo": {},
            },
            "init state=(i,rem)",
        )
    )

    def dp(i: int, rem: int) -> int:
        nonlocal step
        if i == n:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "rem": rem, "val": 0},
                    "base no items → 0",
                )
            )
            return 0
        key = (i, rem)
        if key in memo:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "rem": rem, "hit": memo[key]},
                    f"hit memo{key}={memo[key]}",
                )
            )
            return memo[key]
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "rem": rem, "w": weights[i], "v": values[i]},
                f"miss (i={i},rem={rem}) skip/take",
            )
        )
        best = dp(i + 1, rem)
        if weights[i] <= rem:
            t = values[i] + dp(i + 1, rem - weights[i])
            if t > best:
                best = t
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"i": i, "rem": rem, "take": best},
                        f"take item {i} best={best}",
                    )
                )
        memo[key] = best
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "rem": rem, "best": best, "memo_len": len(memo)},
                f"write memo{key}={best}",
            )
        )
        return best

    result = dp(0, cap)
    return result, events


def trace_grid_path_count(m: int, n: int) -> tuple[int, list[TraceEvent]]:
    """Step through grid path counts; memo on cell, never path lists."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(step, {"m": m, "n": n, "memo": {}}, "init count-only")
    )
    if m < 1 or n < 1:
        events.append(
            TraceEvent(1, {"m": m, "n": n, "val": 0}, "empty grid → 0")
        )
        return 0, events
    memo: dict[tuple[int, int], int] = {}

    def ways(r: int, c: int) -> int:
        nonlocal step
        if r >= m or c >= n:
            step += 1
            events.append(
                TraceEvent(step, {"r": r, "c": c, "val": 0}, "OOB → 0")
            )
            return 0
        if r == m - 1 and c == n - 1:
            step += 1
            events.append(
                TraceEvent(
                    step, {"r": r, "c": c, "val": 1}, "end cell → 1"
                )
            )
            return 1
        key = (r, c)
        if key in memo:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"r": r, "c": c, "hit": memo[key]},
                    f"hit memo{key}={memo[key]}",
                )
            )
            return memo[key]
        step += 1
        events.append(
            TraceEvent(
                step,
                {"r": r, "c": c},
                f"miss sum down+right at ({r},{c})",
            )
        )
        memo[key] = ways(r + 1, c) + ways(r, c + 1)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"r": r, "c": c, "val": memo[key], "memo_len": len(memo)},
                f"write memo{key}={memo[key]}",
            )
        )
        return memo[key]

    result = ways(0, 0)
    return result, events


def trace_coin_change_bu(
    coins: list[int], amount: int
) -> tuple[int, list[TraceEvent]]:
    """Step through bottom-up coin change fill (TD→BU bridge)."""
    events: list[TraceEvent] = []
    step = 0
    if amount < 0:
        events.append(
            TraceEvent(step, {"amount": amount, "val": -1}, "amount<0 → -1")
        )
        return -1, events
    INF = amount + 1
    dp = [INF] * (amount + 1)
    dp[0] = 0
    events.append(
        TraceEvent(
            step,
            {"coins": list(coins), "amount": amount, "dp0": 0},
            "init dp[0]=0 INF=amount+1",
        )
    )
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and dp[x - c] + 1 < dp[x]:
                dp[x] = dp[x - c] + 1
                step += 1
                events.append(
                    TraceEvent(
                        step,
                        {"x": x, "c": c, "dp_x": dp[x]},
                        f"relax dp[{x}] via coin {c} → {dp[x]}",
                    )
                )
        if dp[x] >= INF:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"x": x, "dp_x": INF},
                    f"dp[{x}] remains INF",
                )
            )
    result = -1 if dp[amount] > amount else dp[amount]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"amount": amount, "val": result, "dp": list(dp)},
            f"answer={result}",
        )
    )
    return result, events


def trace_subset_sum_memo(
    a: list[int], target: int
) -> tuple[bool, list[TraceEvent]]:
    """Step through memoized subset-sum; note re-entries as hits."""
    events: list[TraceEvent] = []
    memo: dict[tuple[int, int], bool] = {}
    step = 0
    events.append(
        TraceEvent(
            step,
            {"a": list(a), "target": target, "memo": {}},
            "init (i,rem) keys",
        )
    )

    def dfs(i: int, rem: int) -> bool:
        nonlocal step
        if rem == 0:
            step += 1
            events.append(
                TraceEvent(
                    step, {"i": i, "rem": rem, "ok": True}, "rem==0 → True"
                )
            )
            return True
        if i == len(a) or rem < 0:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "rem": rem, "ok": False},
                    "exhausted/negative → False",
                )
            )
            return False
        key = (i, rem)
        if key in memo:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"i": i, "rem": rem, "hit": memo[key]},
                    f"hit memo{key}={memo[key]} (overlap)",
                )
            )
            return memo[key]
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "rem": rem, "ai": a[i]},
                f"miss skip/take a[{i}]={a[i]}",
            )
        )
        ans = dfs(i + 1, rem) or dfs(i + 1, rem - a[i])
        memo[key] = ans
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "rem": rem, "ok": ans, "memo_len": len(memo)},
                f"write memo{key}={ans}",
            )
        )
        return ans

    result = dfs(0, target)
    return result, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke) — full KB asserts
# ---------------------------------------------------------------------------


def demo_fib_memo() -> int:
    assert fib_bare(0) == 0 and fib_bare(1) == 1 and fib_bare(6) == 8
    assert fib_memo(6) == 8 and fib_memo(10) == 55
    c_bare = [0]
    fib_bare(10, c_bare)
    c_memo = [0]
    fib_memo(10, calls=c_memo)
    assert c_bare[0] > 50
    assert c_memo[0] < 30
    assert fib_memo(0) == 0
    result = fib_memo(10)
    assert result == 55
    tr, ev = trace_fib_memo(6)
    assert tr == 8 and ev
    return result


def demo_knapsack_td() -> int:
    assert knapsack_td([2, 3, 4], [3, 4, 5], 5) == 7  # 2+3
    assert knapsack_td([1, 2, 3], [6, 10, 12], 5) == 22  # 2+3
    assert knapsack_td([], [], 10) == 0
    assert knapsack_td([5], [10], 4) == 0
    assert knapsack_td([5], [10], 5) == 10
    streams = [[2, 3, 4], [3, 4, 5], [5]]
    result = knapsack_td_lists(streams)
    assert result == 7
    tr, ev = trace_knapsack_td(streams)
    assert tr == result and ev
    return result


def demo_grid_path_count() -> int:
    assert grid_path_count(1, 1) == 1
    assert grid_path_count(2, 2) == 2
    assert grid_path_count(3, 3) == 6
    assert grid_path_count(3, 7) == 28
    result = grid_path_count(3, 3)
    assert result == 6
    tr, ev = trace_grid_path_count(2, 2)
    assert tr == 2 and ev
    return result


def demo_coin_change_bu() -> int:
    for coins, amt in [
        ([1, 2, 5], 11),
        ([2], 3),
        ([1], 0),
        ([1, 3, 4], 6),
    ]:
        assert coin_change_td(coins, amt) == coin_change_bu(coins, amt)
    assert coin_change_td([1, 2, 5], 11) == 3
    assert coin_change_bu([2], 3) == -1
    assert coin_change_td([1], 0) == 0
    result = coin_change_bu([1, 2, 5], 11)
    assert result == 3
    tr, ev = trace_coin_change_bu([1, 2, 5], 11)
    assert tr == result and ev
    return result


def demo_subset_sum_memo() -> bool:
    a = [3, 5, 3, 2, 4]
    ok, overlap, _counts = subset_sum_overlap(a, 10)
    assert ok is True
    assert overlap >= 1
    assert subset_sum_memo(a, 10) is True
    assert subset_sum_memo(a, 1) is False
    assert subset_sum_memo([], 0) is True
    result = subset_sum_memo(a, 10)
    assert result is True
    tr, ev = trace_subset_sum_memo(a, 10)
    assert tr is True and ev
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_OPT_RC = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-recursive-combinatorics",
]
_META_OPT_RES = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-resource-model",
]
_META_OPT_PC = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-problem-contract",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b4-bare-bt-to-memoized-return",
        band="B4",
        kind="pattern",
        category_id="backtrack-to-dp",
        meta_ids=list(_META_OPT_RC),
        title="Bare bt to memoized return",
        problem=(
            "Classic fib bare recursion is exponential BT-shaped call tree; "
            "wrap with return-value memo dict so each n is solved once. "
            "CLI primary: fib_memo(n)."
        ),
        steps=[
            "bare: f(n)=f(n−1)+f(n−2) with two leaves",
            "add memo[n] after compute; hit before recurse",
            "Assert: memoized call count linear in n",
            "CLI: return F(n) int",
        ],
        input_kind="scalar_n",
        demo=demo_fib_memo,
        trace_fn=trace_fib_memo,
    ),
    Case(
        id="cat-madp-b4-state-tuple-as-memo-key",
        band="B4",
        kind="pattern",
        category_id="backtrack-to-dp",
        meta_ids=list(_META_OPT_RES),
        title="State tuple as memo key",
        problem=(
            "Multi-dimensional state (index + remaining capacity) for 0/1 "
            "knapsack top-down must be keyed as tuple (i, rem). Lists kind: "
            "weights | values | [cap]."
        ),
        steps=[
            "state = (item index, remaining weight)",
            "memo[(i, rem)] = best value",
            "branch take / skip; never put list path into key",
            "CLI lists: weights | values | [cap] → max value",
        ],
        input_kind="lists",
        demo=demo_knapsack_td,
        trace_fn=trace_knapsack_td,
    ),
    Case(
        id="cat-madp-b4-count-paths-memo-not-enumerate",
        band="B4",
        kind="pattern",
        category_id="backtrack-to-dp",
        meta_ids=list(_META_OPT_PC),
        title="Count paths memo not enumerate",
        problem=(
            "Grid path count (right/down only) — return integer counts, not "
            "path lists; memo on cell. CLI: scalar_nk as (m, n)."
        ),
        steps=[
            "f(r,c) = f(r+1,c)+f(r,c+1); base end=1, OOB=0",
            "memo[(r,c)] = count",
            "never append path buffers",
            "CLI: return path count int",
        ],
        input_kind="scalar_nk",
        demo=demo_grid_path_count,
        trace_fn=trace_grid_path_count,
    ),
    Case(
        id="cat-madp-b4-top-down-to-bottom-up-bridge",
        band="B4",
        kind="pattern",
        category_id="backtrack-to-dp",
        meta_ids=list(_META_OPT_RES),
        title="Top down to bottom up bridge",
        problem=(
            "Coin change min coins (unbounded) expressed twice: top-down memo "
            "and bottom-up table; same recurrence ⇒ same answers. "
            "CLI primary: coin_change_bu(coins, amount) via array_x."
        ),
        steps=[
            "f(x)=0 if x==0; min over coin c≤x of 1+f(x−c)",
            "TD: memo dict on remaining",
            "BU: dp[0]=0; for a=1..amount fill from smaller",
            "Assert TD(amount)==BU(amount); CLI returns BU",
        ],
        input_kind="array_x",
        demo=demo_coin_change_bu,
        trace_fn=trace_coin_change_bu,
    ),
    Case(
        id="cat-madp-b4-overlap-detect-when-bt-becomes-dp",
        band="B4",
        kind="pattern",
        category_id="backtrack-to-dp",
        meta_ids=list(_META_OPT_RES),
        title="Overlap detect when bt becomes dp",
        problem=(
            "Instrument bare recursion for subset-sum reachability; re-entry "
            "count on identical (i, rem) proves overlapping subproblems ⇒ "
            "memo/DP justified. CLI primary: subset_sum_memo(a, t) via array_x."
        ),
        steps=[
            "bare dfs(i, rem): take/skip a[i]",
            "counter[(i,rem)] += 1 on every entry",
            "if any counter > 1: overlap detected",
            "memoized version: each key entered once for compute",
            "CLI: return reachable bool",
        ],
        input_kind="array_x",
        demo=demo_subset_sum_memo,
        trace_fn=trace_subset_sum_memo,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b4-backtrack-to-dp",
    band="B4",
    category_id="backtrack-to-dp",
    title="Backtrack→DP",
    case_ids=[c.id for c in CASES],
    summary=(
        "Lift bare BT into DP: memoize return, tuple state keys, count not "
        "enumerate, TD→BU bridge, overlap detect for subset-sum."
    ),
)
