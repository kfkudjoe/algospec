"""Reduction B4: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b4/reduction/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _edge_pairs(streams: list[list[int]]) -> list[tuple[int, int]]:
    """Normalize lists input to (u, v) pairs; each stream is one edge."""
    out: list[tuple[int, int]] = []
    for s in streams:
        if len(s) < 2:
            continue
        out.append((s[0], s[1]))
    return out


def _n_from_edges(edges: list[tuple[int, int]]) -> int:
    """Dense universe 0..max inclusive; empty → 0."""
    if not edges:
        return 0
    m = 0
    for u, v in edges:
        if u > m:
            m = u
        if v > m:
            m = v
    return m + 1


# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def encode_pair_sum(nums: list[int], t: int) -> tuple[list[int], int]:
    """A → B: sort is the poly-time instance map (copy; pure)."""
    return sorted(nums), t


def solver_sorted_pair_sum(sorted_nums: list[int], t: int) -> bool:
    """B-solver: two pointers on nondecreasing array. No library search helpers."""
    lo, hi = 0, len(sorted_nums) - 1
    while lo < hi:
        s = sorted_nums[lo] + sorted_nums[hi]
        if s == t:
            return True
        if s < t:
            lo += 1
        else:
            hi -= 1
    return False


def decode_bool(b_answer: bool) -> bool:
    """B → A answer map (identity for decision)."""
    return b_answer


def pair_sum_via_reduction(nums: list[int], t: int) -> bool:
    """Solve unsorted pair-sum by encode → sorted two-pointer → decode."""
    b_inst = encode_pair_sum(nums, t)
    b_ans = solver_sorted_pair_sum(*b_inst)
    return decode_bool(b_ans)


def component_id_oracle(n: int, edges: list[tuple[int, int]]) -> list[int]:
    """BLACK BOX from the client's view: returns label[i] component id.

    Implementation is a simple DFS — callers must not rely on internals.
    """
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    labels = [-1] * n
    lab = 0
    for s in range(n):
        if labels[s] != -1:
            continue
        stack = [s]
        labels[s] = lab
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if labels[w] == -1:
                    labels[w] = lab
                    stack.append(w)
        lab += 1
    return labels


def connected_via_oracle(
    n: int,
    edges: list[tuple[int, int]],
    u: int,
    v: int,
    oracle=component_id_oracle,
) -> bool:
    """Reduce connectivity query to label equality — oracle is opaque."""
    labels = oracle(n, edges)
    return labels[u] == labels[v]


def connected_via_oracle_lists(streams: list[list[int]]) -> bool:
    """CLI primary: edge streams; query connected(0, 2) on dense 0..max.

    Ensures nodes 0 and 2 exist (pad n to at least 3 when edges empty/small).
    """
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n < 3:
        n = 3
    return connected_via_oracle(n, edges, 0, 2)


def transform_signature(s: str) -> tuple:
    """Phase 1: A-string → B-signature (count tuple over a-z for demo)."""
    cnt = [0] * 27
    for ch in s:
        o = ord(ch.lower()) - ord("a")
        if 0 <= o < 26:
            cnt[o] += 1
        else:
            cnt[26] += 1
    return tuple(cnt)


def invoke_sig_equal(sig_a: tuple, sig_b: tuple) -> bool:
    """Phase 2: B-solver is equality of signatures."""
    return sig_a == sig_b


def map_back_decision(b_ans: bool) -> bool:
    """Phase 3: B-bool → A-bool (anagram?)."""
    return b_ans


def is_anagram_via_wrapper(s: str, t: str) -> bool:
    """Transform → invoke → map-back shell."""
    sa = transform_signature(s)
    sb = transform_signature(t)
    b_ans = invoke_sig_equal(sa, sb)
    return map_back_decision(b_ans)


def is_anagram_via_wrapper_tokens(tokens: list[str]) -> bool:
    """CLI primary: string_list tokens → (s1, s2)."""
    s1 = tokens[0] if tokens else ""
    s2 = tokens[1] if len(tokens) > 1 else ""
    return is_anagram_via_wrapper(s1, s2)


def parse_csv_row(row: str) -> list[int]:
    """A → B: string row to int list. Empty → []."""
    row = row.strip()
    if not row:
        return []
    out: list[int] = []
    for part in row.split(","):
        part = part.strip()
        if part:
            out.append(int(part))
    return out


def normalize_multiset(xs: list[int]) -> tuple:
    """B → C: sorted tuple is canonical multiset key."""
    return tuple(sorted(xs))


def equal_as_multisets(row_a: str, row_b: str) -> bool:
    """Compose parse then normalize; compare C-instances."""
    ca = normalize_multiset(parse_csv_row(row_a))
    cb = normalize_multiset(parse_csv_row(row_b))
    return ca == cb


def equal_as_multisets_tokens(tokens: list[str]) -> bool:
    """CLI primary: two CSV tokens → multiset equality."""
    a = tokens[0] if tokens else ""
    b = tokens[1] if len(tokens) > 1 else ""
    return equal_as_multisets(a, b)


def element_max(xs: list[int]) -> int:
    """Easy B-solver: max element. Raises on empty."""
    if not xs:
        raise ValueError("empty")
    m = xs[0]
    for x in xs[1:]:
        if x > m:
            m = x
    return m


def max_subarray_correct(xs: list[int]) -> int:
    """True A-solver (Kadane) for oracle checks / CLI primary.

    Pre:  non-empty xs (empty raises).
    Post: maximum contiguous subarray sum.
    """
    if not xs:
        raise ValueError("empty")
    best = cur = xs[0]
    for x in xs[1:]:
        cur = x if cur + x < x else cur + x
        if cur > best:
            best = cur
    return best


def try_reduce_max_subarray_to_element_max(xs: list[int]) -> dict:
    """Attempt wrong reduction A=max-subarray via B=element-max.

    Returns diagnostic dict; valid_reduction False when B-answer
    cannot decode to A-answer on this instance (strength failure).
    """
    b_ans = element_max(xs)
    decoded_as_a = b_ans
    true_a = max_subarray_correct(xs)
    ok = decoded_as_a == true_a
    return {
        "b_answer": b_ans,
        "decoded_a": decoded_as_a,
        "true_a": true_a,
        "valid_reduction": ok,
        "reason": None
        if ok
        else "B=element-max answer space too weak for A=max-subarray",
    }


# ---------------------------------------------------------------------------
# Trace steppers (result must match CLI primary solvers)
# ---------------------------------------------------------------------------


def trace_pair_sum_via_reduction(
    nums: list[int], t: int
) -> tuple[bool, list[TraceEvent]]:
    """Step encode → two-pointer B-solver → decode bool."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step, {"nums": list(nums), "t": t}, "A-instance (unsorted, t)"
        )
    )
    sorted_nums, t2 = encode_pair_sum(nums, t)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"sorted": list(sorted_nums), "t": t2},
            "encode: sort copy",
        )
    )
    lo, hi = 0, len(sorted_nums) - 1
    found = False
    while lo < hi:
        s = sorted_nums[lo] + sorted_nums[hi]
        step += 1
        if s == t2:
            events.append(
                TraceEvent(
                    step,
                    {
                        "lo": lo,
                        "hi": hi,
                        "s": s,
                        "pair": [sorted_nums[lo], sorted_nums[hi]],
                    },
                    "B-solver hit",
                )
            )
            found = True
            break
        if s < t2:
            events.append(
                TraceEvent(
                    step,
                    {"lo": lo, "hi": hi, "s": s},
                    "s < t → lo++",
                )
            )
            lo += 1
        else:
            events.append(
                TraceEvent(
                    step,
                    {"lo": lo, "hi": hi, "s": s},
                    "s > t → hi--",
                )
            )
            hi -= 1
    result = decode_bool(found)
    step += 1
    events.append(
        TraceEvent(
            step, {"b_ans": found, "a_ans": result}, "decode bool identity"
        )
    )
    return result, events


def trace_connected_via_oracle(
    streams: list[list[int]],
) -> tuple[bool, list[TraceEvent]]:
    """Step edge streams → opaque labels → connected(0,2)."""
    events: list[TraceEvent] = []
    edges = _edge_pairs(streams)
    n = _n_from_edges(edges)
    if n < 3:
        n = 3
    step = 0
    events.append(
        TraceEvent(
            step,
            {"n": n, "edges": [list(e) for e in edges], "u": 0, "v": 2},
            "A-query connected(0,2)",
        )
    )
    labels = component_id_oracle(n, edges)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"labels": list(labels)},
            "oracle: component labels (black box I/O)",
        )
    )
    result = labels[0] == labels[2]
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "label_0": labels[0],
                "label_2": labels[2],
                "connected": result,
            },
            "decode: labels[0]==labels[2]",
        )
    )
    return result, events


def trace_is_anagram_via_wrapper(
    tokens: list[str],
) -> tuple[bool, list[TraceEvent]]:
    """Step transform → invoke → map-back for two string tokens."""
    events: list[TraceEvent] = []
    s = tokens[0] if tokens else ""
    t = tokens[1] if len(tokens) > 1 else ""
    step = 0
    events.append(
        TraceEvent(step, {"s": s, "t": t}, "A-instance pair of strings")
    )
    sa = transform_signature(s)
    sb = transform_signature(t)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"sig_s": list(sa), "sig_t": list(sb)},
            "phase1 transform signatures",
        )
    )
    b_ans = invoke_sig_equal(sa, sb)
    step += 1
    events.append(
        TraceEvent(step, {"b_ans": b_ans}, "phase2 invoke equality")
    )
    result = map_back_decision(b_ans)
    step += 1
    events.append(
        TraceEvent(
            step, {"a_ans": result}, "phase3 map-back decision"
        )
    )
    return result, events


def trace_equal_as_multisets(
    tokens: list[str],
) -> tuple[bool, list[TraceEvent]]:
    """Step poly pipeline: parse CSV → normalize multiset → compare."""
    events: list[TraceEvent] = []
    row_a = tokens[0] if tokens else ""
    row_b = tokens[1] if len(tokens) > 1 else ""
    step = 0
    events.append(
        TraceEvent(
            step, {"row_a": row_a, "row_b": row_b}, "A-rows (CSV strings)"
        )
    )
    la = parse_csv_row(row_a)
    lb = parse_csv_row(row_b)
    step += 1
    events.append(
        TraceEvent(
            step, {"list_a": list(la), "list_b": list(lb)}, "parse poly"
        )
    )
    ca = normalize_multiset(la)
    cb = normalize_multiset(lb)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"key_a": list(ca), "key_b": list(cb)},
            "normalize multiset keys",
        )
    )
    result = ca == cb
    step += 1
    events.append(
        TraceEvent(step, {"equal": result}, "compare C-instances")
    )
    return result, events


def trace_max_subarray_correct(
    xs: list[int],
) -> tuple[int, list[TraceEvent]]:
    """Step Kadane true answer; also emit wrong-reduction diagnostic."""
    events: list[TraceEvent] = []
    step = 0
    if not xs:
        events.append(
            TraceEvent(step, {"xs": []}, "empty → raise contract")
        )
        raise ValueError("empty")
    events.append(
        TraceEvent(step, {"xs": list(xs)}, "A=max-subarray instance")
    )
    # wrong reduction probe (pedagogy)
    diag = try_reduce_max_subarray_to_element_max(xs)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "b_answer": diag["b_answer"],
                "decoded_a": diag["decoded_a"],
                "true_a": diag["true_a"],
                "valid_reduction": diag["valid_reduction"],
            },
            "wrong B=element-max probe"
            if not diag["valid_reduction"]
            else "B=element-max accidentally matches",
        )
    )
    # true Kadane
    best = cur = xs[0]
    step += 1
    events.append(
        TraceEvent(
            step,
            {"i": 0, "x": xs[0], "cur": cur, "best": best},
            "Kadane seed",
        )
    )
    for i in range(1, len(xs)):
        x = xs[i]
        cur = x if cur + x < x else cur + x
        if cur > best:
            best = cur
        step += 1
        events.append(
            TraceEvent(
                step,
                {"i": i, "x": x, "cur": cur, "best": best},
                f"Kadane step i={i}",
            )
        )
    return best, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke) — full KB asserts
# ---------------------------------------------------------------------------


def demo_pair_sum_via_reduction() -> bool:
    assert pair_sum_via_reduction([3, 1, 4, 1, 5], 9) is True
    assert pair_sum_via_reduction([3, 1, 4], 100) is False
    assert pair_sum_via_reduction([], 0) is False
    assert pair_sum_via_reduction([5], 10) is False
    assert pair_sum_via_reduction([5, 5], 10) is True
    result = pair_sum_via_reduction([3, 1, 4, 1, 5], 9)
    assert result is True
    tr, ev = trace_pair_sum_via_reduction([3, 1, 4, 1, 5], 9)
    assert tr is True and ev
    return result


def demo_connected_via_oracle() -> bool:
    e = [(0, 1), (1, 2), (3, 4)]
    assert connected_via_oracle(5, e, 0, 2) is True
    assert connected_via_oracle(5, e, 0, 3) is False
    assert connected_via_oracle(5, e, 3, 4) is True
    assert connected_via_oracle(1, [], 0, 0) is True
    streams = [[0, 1], [1, 2], [3, 4]]
    result = connected_via_oracle_lists(streams)
    assert result is True
    tr, ev = trace_connected_via_oracle(streams)
    assert tr is True and ev
    # disconnected for (0,2)
    assert connected_via_oracle_lists([[0, 1], [3, 4]]) is False
    return result


def demo_is_anagram_via_wrapper() -> bool:
    assert is_anagram_via_wrapper("listen", "silent") is True
    assert is_anagram_via_wrapper("abc", "ab") is False
    assert is_anagram_via_wrapper("", "") is True
    assert is_anagram_via_wrapper("aacc", "ccac") is False
    assert is_anagram_via_wrapper("Aa", "aA") is True
    result = is_anagram_via_wrapper_tokens(["listen", "silent"])
    assert result is True
    tr, ev = trace_is_anagram_via_wrapper(["listen", "silent"])
    assert tr is True and ev
    return result


def demo_equal_as_multisets() -> bool:
    assert equal_as_multisets("1,3,2", "2,1,3") is True
    assert equal_as_multisets("1,1,2", "1,2") is False
    assert equal_as_multisets("", "") is True
    assert equal_as_multisets("5", "5,") is True
    assert parse_csv_row(" 4, 5 ,6 ") == [4, 5, 6]
    assert normalize_multiset([3, 1, 2]) == (1, 2, 3)
    result = equal_as_multisets_tokens(["1,3,2", "2,1,3"])
    assert result is True
    tr, ev = trace_equal_as_multisets(["1,3,2", "2,1,3"])
    assert tr is True and ev
    return result


def demo_max_subarray_correct() -> int:
    d1 = try_reduce_max_subarray_to_element_max([1, 2, 3])
    assert d1["true_a"] == 6
    d2 = try_reduce_max_subarray_to_element_max(
        [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    )
    assert d2["true_a"] == 6
    assert d2["decoded_a"] == 4
    assert d2["valid_reduction"] is False
    assert d2["reason"] is not None
    suite = [[1, 2, 3], [-1, -2], [-2, 1, -3, 4, -1, 2, 1, -5, 4]]
    claimed_ok = all(
        try_reduce_max_subarray_to_element_max(s)["valid_reduction"]
        for s in suite
    )
    assert claimed_ok is False
    xs = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    result = max_subarray_correct(xs)
    assert result == 6
    tr, ev = trace_max_subarray_correct(xs)
    assert tr == 6 and ev
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_OPT_ST = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-select-and-trace",
]
_META_OPT_PC = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-problem-contract",
]
_META_OPT_PM = [
    "note-madp-meta-optimization-meta",
    "note-madp-meta-process-machine",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b4-instance-encode-decode-pair",
        band="B4",
        kind="pattern",
        category_id="reduction",
        meta_ids=list(_META_OPT_ST),
        title="Instance encode decode pair",
        problem=(
            "Decide if array has pair sum = t by encoding to a sorted "
            "two-pointer instance (B) then decoding bool. "
            "CLI: pair_sum_via_reduction(a, t)."
        ),
        steps=[
            "A-instance = (nums, t) unsorted pair-sum decision",
            "encode → sorted copy (B-instance)",
            "B-solver two-pointer on sorted",
            "decode → same bool is A-answer",
        ],
        input_kind="pair_sum",
        demo=demo_pair_sum_via_reduction,
        trace_fn=trace_pair_sum_via_reduction,
    ),
    Case(
        id="cat-madp-b4-known-solver-as-black-box-oracle",
        band="B4",
        kind="pattern",
        category_id="reduction",
        meta_ids=list(_META_OPT_PC),
        title="Known solver as black box oracle",
        problem=(
            "Treat component-id oracle as black box: only I/O contract used. "
            "CLI lists edges; return bool connected(0, 2)."
        ),
        steps=[
            "oracle API: labels[i] = component id of node i",
            "connected(u,v) ⇔ labels[u]==labels[v]",
            "client never inspects how labels were built",
            "CLI: edge streams → connected(0,2)",
        ],
        input_kind="lists",
        demo=demo_connected_via_oracle,
        trace_fn=trace_connected_via_oracle,
    ),
    Case(
        id="cat-madp-b4-wrapper-transform-then-invoke",
        band="B4",
        kind="pattern",
        category_id="reduction",
        meta_ids=list(_META_OPT_PM),
        title="Wrapper transform then invoke",
        problem=(
            "Three-phase process machine: transform A→B, invoke B solver, "
            "map answer B→A. Anagram decision via signature equality. "
            "CLI: string_list tokens (s1, s2)."
        ),
        steps=[
            "transform: char-count signature of each string",
            "invoke: equality of signatures",
            "map-back: bool is A-answer",
            "CLI tokens → is_anagram",
        ],
        input_kind="string_list",
        demo=demo_is_anagram_via_wrapper,
        trace_fn=trace_is_anagram_via_wrapper,
    ),
    Case(
        id="cat-madp-b4-poly-time-compose-pipeline",
        band="B4",
        kind="pattern",
        category_id="reduction",
        meta_ids=list(_META_OPT_ST),
        title="Poly time compose pipeline",
        problem=(
            "Compose two poly maps: raw CSV row → int list → sorted multiset "
            "key → set-equality decision. CLI: two CSV tokens."
        ),
        steps=[
            'parse: "1,3,2,3" → [1,3,2,3]',
            "normalize: sort multiset as tuple",
            "compare normalized forms for equality",
            "CLI string_list two tokens → bool",
        ],
        input_kind="string_list",
        demo=demo_equal_as_multisets,
        trace_fn=trace_equal_as_multisets,
    ),
    Case(
        id="cat-madp-b4-wrong-reduction-direction-detect",
        band="B4",
        kind="pattern",
        category_id="reduction",
        meta_ids=list(_META_OPT_ST),
        title="Wrong reduction direction detect",
        problem=(
            "Pedagogical detector for wrong reduction strength/direction: "
            "element-max cannot express max-subarray. CLI primary returns "
            "true Kadane answer (array_only → int); demo shows invalid probe."
        ),
        steps=[
            "required: A ≤ B to use B-solver for A",
            "probe: can every A-answer recover from some B-answer?",
            "element-max too weak for max-subarray in general",
            "CLI: return true max_subarray_correct(xs)",
        ],
        input_kind="array_only",
        demo=demo_max_subarray_correct,
        trace_fn=trace_max_subarray_correct,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b4-reduction",
    band="B4",
    category_id="reduction",
    title="Reduction",
    case_ids=[c.id for c in CASES],
    summary=(
        "Solve A via encode→oracle B→decode: pair-sum, connectivity oracle, "
        "anagram wrapper, poly multiset pipeline, wrong-direction detect."
    ),
)
