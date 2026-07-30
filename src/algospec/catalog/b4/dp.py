"""DP B4: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b4/dp/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _pack_cap_vw(
    streams: list[list[int]],
) -> tuple[int, list[int], list[int]]:
    """lists kind: stream0=[cap], rest=[v, w] pairs → (cap, values, weights)."""
    if not streams:
        return 0, [], []
    head = streams[0]
    cap = int(head[0]) if head else 0
    values: list[int] = []
    weights: list[int] = []
    for s in streams[1:]:
        if len(s) >= 2:
            values.append(int(s[0]))
            weights.append(int(s[1]))
    return cap, values, weights


# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def house_robber(nums: list[int]) -> int:
    """Max non-adjacent sum on a line (state = suffix index).

    Pre:  nums[i] typically >= 0 (negatives OK if same rec).
    Post: maximum sum with no two chosen indices adjacent.
    State pin: best[i] = opt on nums[i:].
    """
    n = len(nums)
    best = [0] * (n + 1)
    best[n] = 0
    if n == 0:
        return 0
    best[n - 1] = nums[n - 1]
    for i in range(n - 2, -1, -1):
        take = nums[i] + best[i + 2]
        skip = best[i + 1]
        best[i] = take if take > skip else skip
    return best[0]


def min_coins(coins: list[int], amount: int) -> int:
    """Min number of coins (unbounded) to make amount; -1 if impossible.

    --- recurrence (write before any table) ---
    Let dp[a] = min coins to make exact total a.
    dp[0] = 0
    dp[a] = min{ 1 + dp[a - c] | c in coins, c <= a }  (empty min → ∞)
    Answer = dp[amount] if finite else -1
    --- end recurrence ---
    """
    if amount < 0:
        return -1
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):
        best = inf
        for c in coins:
            if c <= a and dp[a - c] + 1 < best:
                best = dp[a - c] + 1
        dp[a] = best
    return dp[amount] if dp[amount] < inf else -1


def unique_paths(m: int, n: int) -> int:
    """Number of right/down paths from (0,0) to (m-1,n-1).

    Pre:  m >= 1, n >= 1 (degenerate m/n handled as 0 paths if < 1).
    Post: path count (combinatorial C(m+n-2, m-1) when m,n >= 1).
    Memo: dict keyed by (r, c).
    """
    if m < 1 or n < 1:
        return 0
    memo: dict[tuple[int, int], int] = {}

    def f(r: int, c: int) -> int:
        if r >= m or c >= n:
            return 0
        if r == m - 1 and c == n - 1:
            return 1
        key = (r, c)
        if key in memo:
            return memo[key]
        ways = f(r + 1, c) + f(r, c + 1)
        memo[key] = ways
        return ways

    return f(0, 0)


def lcs_length(a: str, b: str) -> int:
    """Length of longest common subsequence of a and b.

    Pre:  a, b finite strings (may be empty).
    Post: LCS length (not the string itself).
    Fill order: i ascending, j ascending — deps always left/up/diag.
    """
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                up = dp[i - 1][j]
                left = dp[i][j - 1]
                dp[i][j] = up if up > left else left
    return dp[n][m]


def lcs_length_tokens(tokens: list[str]) -> int:
    """CLI (string_list): first two tokens as strings a, b → LCS length."""
    a = tokens[0] if len(tokens) > 0 else ""
    b = tokens[1] if len(tokens) > 1 else ""
    return lcs_length(a, b)


def knapsack_01_rolling(
    values: list[int], weights: list[int], capacity: int
) -> int:
    """0/1 knapsack max value; O(capacity) rolling row.

    Pre:  non-neg values/weights; capacity >= 0; equal lengths.
    Post: max value with each item at most once.
    Space: one array length capacity+1 (not n x capacity).
    """
    if capacity < 0:
        return 0
    dp = [0] * (capacity + 1)
    n = len(values)
    for i in range(n):
        v, w = values[i], weights[i]
        for c in range(capacity, w - 1, -1):
            cand = dp[c - w] + v
            if cand > dp[c]:
                dp[c] = cand
    return dp[capacity]


def knapsack_01_rolling_lists(streams: list[list[int]]) -> int:
    """CLI (lists): stream0=[cap], rest=[v, w] pairs → 0/1 rolling knapsack."""
    cap, values, weights = _pack_cap_vw(streams)
    return knapsack_01_rolling(values, weights, cap)


def knapsack_01_full(
    values: list[int], weights: list[int], capacity: int
) -> int:
    """Reference full table — oracle for rolling equality (demo only)."""
    n = len(values)
    if capacity < 0:
        return 0
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        v, w = values[i - 1], weights[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if w <= c:
                take = dp[i - 1][c - w] + v
                if take > dp[i][c]:
                    dp[i][c] = take
    return dp[n][capacity]


# ---------------------------------------------------------------------------
# Trace steppers (result must match CLI primary solvers)
# ---------------------------------------------------------------------------


def trace_house_robber(nums: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through suffix-state house robber fill (right → left)."""
    events: list[TraceEvent] = []
    step = 0
    n = len(nums)
    events.append(TraceEvent(step, {"n": n, "nums": list(nums)}, "init state pin"))
    best = [0] * (n + 1)
    best[n] = 0
    if n == 0:
        return 0, events
    best[n - 1] = nums[n - 1]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"best_n": 0, "best_n_1": best[n - 1]},
            "bases best[n]=0, best[n-1]=nums[n-1]",
        )
    )
    for i in range(n - 2, -1, -1):
        take = nums[i] + best[i + 2]
        skip = best[i + 1]
        best[i] = take if take > skip else skip
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "i": i,
                    "take": take,
                    "skip": skip,
                    "best_i": best[i],
                },
                f"best[{i}] = max(take, skip)",
            )
        )
    return best[0], events


def trace_min_coins(
    coins: list[int], amount: int
) -> tuple[int, list[TraceEvent]]:
    """Step through recurrence-first unbounded min-coin table fill."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"coins": list(coins), "amount": amount},
            "recurrence fixed; allocate table",
        )
    )
    if amount < 0:
        return -1, events
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):
        best = inf
        chosen = -1
        for c in coins:
            if c <= a and dp[a - c] + 1 < best:
                best = dp[a - c] + 1
                chosen = c
        dp[a] = best
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "a": a,
                    "dp_a": best if best < inf else -1,
                    "via_coin": chosen,
                },
                "fill dp[a]" if best < inf else "unreachable",
            )
        )
    result = dp[amount] if dp[amount] < inf else -1
    return result, events


def trace_unique_paths(m: int, n: int) -> tuple[int, list[TraceEvent]]:
    """Step through top-down memo path count."""
    events: list[TraceEvent] = []
    step = 0
    events.append(TraceEvent(step, {"m": m, "n": n}, "init memo dict"))
    if m < 1 or n < 1:
        return 0, events
    memo: dict[tuple[int, int], int] = {}

    def f(r: int, c: int) -> int:
        nonlocal step
        if r >= m or c >= n:
            step += 1
            events.append(
                TraceEvent(step, {"r": r, "c": c}, "out of grid → 0")
            )
            return 0
        if r == m - 1 and c == n - 1:
            step += 1
            events.append(
                TraceEvent(step, {"r": r, "c": c}, "destination → 1")
            )
            return 1
        key = (r, c)
        if key in memo:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {"r": r, "c": c, "hit": memo[key]},
                    "memo hit",
                )
            )
            return memo[key]
        ways = f(r + 1, c) + f(r, c + 1)
        memo[key] = ways
        step += 1
        events.append(
            TraceEvent(
                step,
                {"r": r, "c": c, "ways": ways, "memo_size": len(memo)},
                "store memo",
            )
        )
        return ways

    return f(0, 0), events


def trace_lcs_length_tokens(
    tokens: list[str],
) -> tuple[int, list[TraceEvent]]:
    """Step through bottom-up LCS fill from string_list tokens."""
    events: list[TraceEvent] = []
    step = 0
    a = tokens[0] if len(tokens) > 0 else ""
    b = tokens[1] if len(tokens) > 1 else ""
    n, m = len(a), len(b)
    events.append(
        TraceEvent(step, {"a": a, "b": b, "n": n, "m": m}, "bases row0/col0 = 0")
    )
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                note = "match diag+1"
            else:
                up = dp[i - 1][j]
                left = dp[i][j - 1]
                dp[i][j] = up if up > left else left
                note = "max(up, left)"
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "i": i,
                        "j": j,
                        "dp_ij": dp[i][j],
                        "chars": (a[i - 1], b[j - 1]),
                    },
                    note,
                )
            )
    return dp[n][m], events


def trace_knapsack_01_rolling_lists(
    streams: list[list[int]],
) -> tuple[int, list[TraceEvent]]:
    """Step through 1D reverse-walk 0/1 knapsack from lists packing."""
    events: list[TraceEvent] = []
    step = 0
    cap, values, weights = _pack_cap_vw(streams)
    events.append(
        TraceEvent(
            step,
            {"cap": cap, "values": list(values), "weights": list(weights)},
            "unpack; alloc dp[0..cap]=0",
        )
    )
    if cap < 0:
        return 0, events
    dp = [0] * (cap + 1)
    n = len(values)
    for i in range(n):
        v, w = values[i], weights[i]
        for c in range(cap, w - 1, -1):
            cand = dp[c - w] + v
            if cand > dp[c]:
                dp[c] = cand
                note = "update take"
            else:
                note = "keep skip"
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "item": i,
                        "v": v,
                        "w": w,
                        "c": c,
                        "dp_c": dp[c],
                    },
                    note,
                )
            )
        step += 1
        events.append(
            TraceEvent(
                step,
                {"after_item": i, "dp_cap": dp[cap]},
                "item committed (0/1)",
            )
        )
    return dp[cap], events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg; full KB asserts)
# ---------------------------------------------------------------------------


def demo_house_robber() -> int:
    assert house_robber([]) == 0
    assert house_robber([3]) == 3
    assert house_robber([1, 2, 3, 1]) == 4
    result = house_robber([2, 7, 9, 3, 1])
    assert result == 12
    assert house_robber([2, 1, 1, 2]) == 4
    return result


def demo_min_coins() -> int:
    result = min_coins([1, 2, 5], 11)
    assert result == 3
    assert min_coins([2], 3) == -1
    assert min_coins([1], 0) == 0
    assert min_coins([2, 5, 10], 0) == 0
    assert min_coins([1, 3, 4], 6) == 2
    return result


def demo_unique_paths() -> int:
    assert unique_paths(1, 1) == 1
    assert unique_paths(3, 2) == 3
    result = unique_paths(3, 7)
    assert result == 28
    assert unique_paths(2, 2) == 2
    assert unique_paths(1, 5) == 1
    return result


def demo_lcs_length() -> int:
    assert lcs_length("", "") == 0
    assert lcs_length("abc", "") == 0
    assert lcs_length("abcde", "ace") == 3
    assert lcs_length("abc", "abc") == 3
    assert lcs_length("abc", "def") == 0
    result = lcs_length("AGGTAB", "GXTXAYB")
    assert result == 4
    assert lcs_length_tokens(["AGGTAB", "GXTXAYB"]) == 4
    assert lcs_length_tokens(["abcde", "ace"]) == 3
    return result


def demo_knapsack_01_rolling() -> int:
    assert knapsack_01_rolling([], [], 10) == 0
    result = knapsack_01_rolling([60, 100, 120], [10, 20, 30], 50)
    assert result == 220
    assert knapsack_01_rolling([1, 2, 3], [4, 5, 6], 3) == 0
    for vals, wts, cap in (
        ([60, 100, 120], [10, 20, 30], 50),
        ([10, 40, 30, 50], [5, 4, 6, 3], 10),
        ([1], [1], 0),
    ):
        assert knapsack_01_rolling(vals, wts, cap) == knapsack_01_full(
            vals, wts, cap
        )
    assert knapsack_01_rolling_lists(
        [[50], [60, 10], [100, 20], [120, 30]]
    ) == 220
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_OPT_RES = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-resource-model",
]
_META_OPT_RC = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-recursive-combinatorics",
]
_META_OPT_PM = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b4-optimal-substructure-state-pin",
        band="B4",
        kind="pattern",
        category_id="dp",
        meta_ids=list(_META_OPT_RES),
        title="Optimal substructure state pin",
        problem=(
            "Pin state for house-robber on a line: best(i) = max money from houses "
            "i..n-1 under no two adjacent. Optimal substructure: "
            "best(i) = max(nums[i] + best(i+2), best(i+1)). Bottom-up from the pin."
        ),
        steps=[
            "Name state: best[i] for suffix starting at i",
            "Base: best[n] = 0; best[n-1] = nums[n-1]",
            "Transition: max(take i → + best[i+2], skip i → best[i+1])",
            "Answer: best[0]",
            "Pin check: every subproblem is same shape as full problem",
        ],
        input_kind="array_only",
        demo=demo_house_robber,
        trace_fn=trace_house_robber,
    ),
    Case(
        id="cat-madp-b4-recurrence-write-before-table",
        band="B4",
        kind="pattern",
        category_id="dp",
        meta_ids=list(_META_OPT_RES),
        title="Recurrence write before table",
        problem=(
            "Unbounded coin change (min coins): write the recurrence in prose "
            "first, then allocate and fill a 1D table. Recurrence is the SoT; "
            "table is the machine. Return -1 if impossible. CLI: array_x "
            "(coins, amount)."
        ),
        steps=[
            "Write: dp[a] = min coins to make amount a",
            "Base: dp[0] = 0; unreachable = +∞",
            "Rec: dp[a] = min_c (1 + dp[a-c]) for coins c ≤ a",
            "Only then allocate dp[0..amount]",
            "Fill a = 1..amount; return dp[amount] or −1",
        ],
        input_kind="array_x",
        demo=demo_min_coins,
        trace_fn=trace_min_coins,
    ),
    Case(
        id="cat-madp-b4-memo-top-down-dict-key",
        band="B4",
        kind="pattern",
        category_id="dp",
        meta_ids=list(_META_OPT_RC),
        title="Memo top-down dict key",
        problem=(
            "Grid path count (only right/down) via top-down recursion with a dict "
            "memo keyed by (r, c). Same recurrence as bottom-up; evaluation order "
            "is demand-driven. CLI: scalar_nk as (m, n)."
        ),
        steps=[
            "State key: (r, c) cell as path-start to bottom-right",
            "Base: (m-1, n-1) → 1; out of grid → 0",
            "Rec: f(r,c) = f(r+1,c) + f(r,c+1)",
            "Before compute: if key in memo return; after: store",
            "Answer f(0,0)",
        ],
        input_kind="scalar_nk",
        demo=demo_unique_paths,
        trace_fn=trace_unique_paths,
    ),
    Case(
        id="cat-madp-b4-bottom-up-fill-dependency-order",
        band="B4",
        kind="pattern",
        category_id="dp",
        meta_ids=list(_META_OPT_PM),
        title="Bottom-up fill dependency order",
        problem=(
            "LCS length on two strings — fill dp[i][j] for prefixes a[:i], b[:j] "
            "in increasing i, then j so dependencies dp[i-1][j-1], dp[i-1][j], "
            "dp[i][j-1] are already final. CLI: string_list two tokens."
        ),
        steps=[
            "dp[i][j] = LCS length of a[:i], b[:j]",
            "Base: dp[0][*] = dp[*][0] = 0",
            "If a[i-1]==b[j-1]: dp[i][j] = dp[i-1][j-1] + 1",
            "Else: max(up, left)",
            "Loop i=1..n outer; j=1..m inner; answer dp[n][m]",
        ],
        input_kind="string_list",
        demo=demo_lcs_length,
        trace_fn=trace_lcs_length_tokens,
    ),
    Case(
        id="cat-madp-b4-rolling-row-space-compress",
        band="B4",
        kind="pattern",
        category_id="dp",
        meta_ids=list(_META_OPT_RES),
        title="Rolling row space compress",
        problem=(
            "0/1 knapsack optimum with rolling 1D array dp[0..W]: after item i, "
            "dp[c] is opt with capacity c using items 0..i. Space Θ(W) not Θ(nW). "
            "Update capacity descending so dp[c-w] is still old row. CLI lists: "
            "stream0=[cap], rest=[v,w]."
        ),
        steps=[
            "Full state would be dp[i][c]; only i-1 row needed",
            "Collapse to 1D; update capacity descending",
            "For each item: for c from W down to w: dp[c] = max(dp[c], dp[c-w]+v)",
            "Answer dp[W]",
            "Resource pin: aux space O(W); time still Θ(nW)",
        ],
        input_kind="lists",
        demo=demo_knapsack_01_rolling,
        trace_fn=trace_knapsack_01_rolling_lists,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b4-dp",
    band="B4",
    category_id="dp",
    title="DP",
    case_ids=[c.id for c in CASES],
    summary=(
        "State pin (house robber), recurrence-first min coins, memo unique paths, "
        "bottom-up LCS, rolling-row 0/1 knapsack."
    ),
)
