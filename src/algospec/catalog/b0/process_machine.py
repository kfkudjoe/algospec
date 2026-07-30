"""Process-machine B0: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b0/process-machine/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Pure-Python demos (phase shell process)
# ---------------------------------------------------------------------------


def sum_phase_shell(a: list[int]) -> int:
    """Sum of a via named process phases (parse → state → progress → emit).

    Pre:  a is a finite list of ints (may be empty).
    Post: result == mathematical sum of elements (0 if empty).
    """
    # --- parse ---
    n = len(a)

    # --- state ---
    total = 0
    i = 0
    # invariant at loop head: total == sum(a[0:i]) and 0 <= i <= n

    # --- progress / terminate ---
    # guard: i < n; measure μ = n - i shrinks by 1 each step
    while i < n:
        total = total + a[i]
        i = i + 1

    # --- emit (only after terminate) ---
    return total


def normalize_token(s: str) -> str:
    """Parse rule: strip outer space, fold case."""
    return s.strip().lower()


def count_distinct_tokens(tokens: list[str]) -> int:
    """Count distinct tokens under normalize_token equality.

    Pre:  tokens is a finite list of strings.
    Post: result == number of unique normalize_token values in tokens.
    """
    # --- parse (once) ---
    view: list[str] = []
    for s in tokens:
        view.append(normalize_token(s))

    # --- state ---
    seen: list[str] = []  # small teaching set via list membership

    # --- progress ---
    for tok in view:
        if tok not in seen:
            seen.append(tok)

    # --- terminate + emit ---
    return len(seen)


def prefix_maxima(a: list[int]) -> list[int]:
    """out[i] == max(a[0..i]) for each i; empty in → empty out.

    Pre:  a finite list of ints.
    Post: len(out)==len(a) and all(out[i]==max(a[:i+1]) for i in range(n)).
    Emit only after the scan terminates (buffer is state until then).
    """
    if not a:
        return []

    out: list[int] = []
    m = a[0]
    i = 0
    n = len(a)

    while i < n:
        if a[i] > m:
            m = a[i]
        out.append(m)
        i = i + 1

    return out


class ThresholdTally:
    """Named process state for counting values >= threshold.

    Fields (one role each):
      threshold — immutable cutoff (parse/config)
      seen      — how many values observed
      hits      — how many observed values were >= threshold
    """

    def __init__(self, threshold: int) -> None:
        self.threshold = threshold
        self.seen = 0
        self.hits = 0

    def observe(self, val: int) -> None:
        """One progress step: fold a single observation."""
        self.seen += 1
        if val >= self.threshold:
            self.hits += 1

    def ratio(self) -> float:
        """Emit only when caller knows process may terminate (seen may be 0)."""
        if self.seen == 0:
            return 0.0
        return self.hits / self.seen


def hit_ratio(a: list[int], x: int) -> float:
    """Fraction of a that are >= threshold x.

    Pre:  a finite; x int threshold.
    Post: result == (# of v in a with v>=x) / len(a), or 0.0 if empty.
    """
    st = ThresholdTally(x)
    for val in a:
        st.observe(val)
    return st.ratio()


def contains(a: list[int], x: int) -> bool:
    """True iff some element equals x.

    Pre:  a finite list.
    Post: result is True  <=>  exists i with a[i] == x.
    Early return is terminate+emit, not a hope break.
    """
    for i in range(len(a)):
        if a[i] == x:
            return True
    return False


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_sum_phase_shell(a: list[int]) -> tuple[int, list[TraceEvent]]:
    """Step through named phase-shell sum."""
    events: list[TraceEvent] = []
    n = len(a)
    total = 0
    i = 0
    step = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "i": i, "total": total, "n": n},
            "parse+state: total=0 i=0",
        )
    )
    while i < n:
        total = total + a[i]
        i = i + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "progress", "i": i, "total": total, "n": n, "val": a[i - 1]},
                f"absorb a[{i - 1}]={a[i - 1]}",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "i": i, "total": total, "n": n},
            "terminate i==n → emit total",
        )
    )
    return total, events


def trace_count_distinct_tokens(tokens: list[str]) -> tuple[int, list[TraceEvent]]:
    """Step through parse-once normalize view then distinct count."""
    events: list[TraceEvent] = []
    step = 0
    view: list[str] = []
    events.append(
        TraceEvent(
            step,
            {"phase": "parse", "view": list(view), "seen": []},
            "parse begin",
        )
    )
    for s in tokens:
        tok = normalize_token(s)
        view.append(tok)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"phase": "parse", "raw": s, "tok": tok, "view": list(view)},
                "normalize",
            )
        )
    seen: list[str] = []
    for tok in view:
        if tok not in seen:
            seen.append(tok)
            note = "first sighting"
        else:
            note = "duplicate skip"
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "tok": tok,
                    "seen": list(seen),
                    "count": len(seen),
                },
                note,
            )
        )
    result = len(seen)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "count": result, "seen": list(seen)},
            "terminate → emit |seen|",
        )
    )
    return result, events


def trace_prefix_maxima(a: list[int]) -> tuple[list[int], list[TraceEvent]]:
    """Step through prefix maxima; emit only after full scan."""
    events: list[TraceEvent] = []
    step = 0
    if not a:
        events.append(
            TraceEvent(
                step,
                {"phase": "emit", "i": 0, "m": None, "out": []},
                "empty → emit []",
            )
        )
        return [], events

    out: list[int] = []
    m = a[0]
    i = 0
    n = len(a)
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "i": i, "m": m, "out": list(out), "n": n},
            "state: m=a[0], out=[]",
        )
    )
    while i < n:
        if a[i] > m:
            m = a[i]
            note = f"extend m → {m}"
        else:
            note = f"keep m={m}"
        out.append(m)
        i = i + 1
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "i": i,
                    "m": m,
                    "out": list(out),
                    "n": n,
                    "val": a[i - 1],
                },
                note + " · append (state, not emit)",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "i": i, "m": m, "out": list(out), "n": n},
            "terminate i==n → emit out",
        )
    )
    return out, events


def trace_hit_ratio(a: list[int], x: int) -> tuple[float, list[TraceEvent]]:
    """Step through named-field ThresholdTally observations."""
    events: list[TraceEvent] = []
    st = ThresholdTally(x)
    step = 0
    events.append(
        TraceEvent(
            step,
            {
                "phase": "state",
                "threshold": st.threshold,
                "seen": st.seen,
                "hits": st.hits,
            },
            "ThresholdTally init",
        )
    )
    for i, val in enumerate(a):
        st.observe(val)
        note = "hit" if val >= x else "miss"
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "i": i,
                    "val": val,
                    "threshold": st.threshold,
                    "seen": st.seen,
                    "hits": st.hits,
                },
                note,
            )
        )
    result = st.ratio()
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "emit",
                "threshold": st.threshold,
                "seen": st.seen,
                "hits": st.hits,
                "ratio": result,
            },
            "terminate → emit ratio from fields",
        )
    )
    return result, events


def trace_contains(a: list[int], x: int) -> tuple[bool, list[TraceEvent]]:
    """Step through existence scan; early hit is terminate+emit."""
    events: list[TraceEvent] = []
    step = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "i": None, "val": None, "x": x, "found": False},
            "init search",
        )
    )
    for i in range(len(a)):
        val = a[i]
        if val == x:
            step += 1
            events.append(
                TraceEvent(
                    step,
                    {
                        "phase": "terminate",
                        "i": i,
                        "val": val,
                        "x": x,
                        "found": True,
                    },
                    "hit → early terminate+emit True",
                )
            )
            return True, events
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "i": i,
                    "val": val,
                    "x": x,
                    "found": False,
                },
                "no match · continue",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "i": len(a), "val": None, "x": x, "found": False},
            "exhausted → emit False",
        )
    )
    return False, events


# ---------------------------------------------------------------------------
# Fixture demos (no-arg callables for CLI / smoke)
# ---------------------------------------------------------------------------


def demo_sum_phase_shell() -> int:
    result = sum_phase_shell([1, 2, 3, 4])
    assert result == 10
    assert sum_phase_shell([]) == 0
    assert sum_phase_shell([-5, 5]) == 0
    return result


def demo_count_distinct_tokens() -> int:
    result = count_distinct_tokens(["  Hi", "hi", "HI ", "bye"])
    assert result == 2
    assert count_distinct_tokens([]) == 0
    assert count_distinct_tokens(["A", "b", "A"]) == 2
    return result


def demo_prefix_maxima() -> list[int]:
    result = prefix_maxima([2, 1, 4, 3])
    assert result == [2, 2, 4, 4]
    assert prefix_maxima([7]) == [7]
    assert prefix_maxima([]) == []
    return result


def demo_hit_ratio() -> float:
    result = hit_ratio([1, 5, 3, 7], 4)
    assert result == 0.5
    assert hit_ratio([], 10) == 0.0
    assert hit_ratio([0, 0], 1) == 0.0
    return result


def demo_contains() -> bool:
    result = contains([3, 1, 4, 1, 5], 4)
    assert result is True
    assert contains([3, 1, 4], 2) is False
    assert contains([], 0) is False
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_PM = ["note-madp-meta-process-machine"]
_META_PM_CONTRACT = [
    "note-madp-meta-process-machine",
    "note-madp-meta-problem-contract",
]
_META_PM_INV = [
    "note-madp-meta-process-machine",
    "note-madp-meta-invariant-progress",
]
_META_PM_SELECT = [
    "note-madp-meta-process-machine",
    "note-madp-meta-select-and-trace",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b0-phase-shell-linear-scan",
        band="B0",
        kind="pattern",
        category_id="process-machine",
        meta_ids=list(_META_PM),
        title="Phase shell linear scan",
        problem=(
            "Compute the sum of a finite list of ints using an explicit "
            "phase shell (parse → state → progress → terminate → emit), "
            "not as an opaque one-liner. Empty list sums to 0."
        ),
        steps=[
            "Parse: accept list; record n = len(a)",
            "State: total=0, cursor i=0",
            "Progress: total += a[i]; i += 1 while i < n",
            "Terminate: i == n; measure μ = n − i shrinks each step",
            "Emit: return total under post equals mathematical sum",
        ],
        input_kind="array_only",
        demo=demo_sum_phase_shell,
        trace_fn=trace_sum_phase_shell,
    ),
    Case(
        id="cat-madp-b0-parse-normalize-view",
        band="B0",
        kind="pattern",
        category_id="process-machine",
        meta_ids=list(_META_PM_CONTRACT),
        title="Parse normalize view",
        problem=(
            "Count distinct tokens where equality is case-insensitive and "
            "outer whitespace ignored. Parse once into a normalized view; "
            "progress only over that view."
        ),
        steps=[
            "Contract: token equality after strip().lower()",
            "Parse once: view[i] = normalize(raw[i])",
            "State: seen list of unique normalized tokens",
            "Progress: membership scan over view only (no re-normalize)",
            "Emit: |seen| as distinct count",
        ],
        input_kind="string_list",
        demo=demo_count_distinct_tokens,
        trace_fn=trace_count_distinct_tokens,
    ),
    Case(
        id="cat-madp-b0-terminate-before-emit",
        band="B0",
        kind="pattern",
        category_id="process-machine",
        meta_ids=list(_META_PM_INV),
        title="Terminate before emit",
        problem=(
            "Build prefix maxima out[i] = max(a[0..i]). Emit the full out "
            "only after the scan terminates; never return a growing buffer "
            "mid-loop as the API result (internal append is state, not emit)."
        ),
        steps=[
            "State: running max m, buffer out",
            "Progress: update m, append to out; measure remaining",
            "Invariant: out[k] == max(a[0..k]) for all written k",
            "Terminate: index exhausted (i == n)",
            "Emit: return out only at terminal cut where I holds",
        ],
        input_kind="array_only",
        demo=demo_prefix_maxima,
        trace_fn=trace_prefix_maxima,
    ),
    Case(
        id="cat-madp-b0-state-object-named-fields",
        band="B0",
        kind="pattern",
        category_id="process-machine",
        meta_ids=list(_META_PM),
        title="State object named fields",
        problem=(
            "Fraction of stream values >= threshold x. Bundle state as a "
            "small object with one role per field (threshold, seen, hits); "
            "emit ratio only from named fields at terminate."
        ),
        steps=[
            "Name fields: threshold (immutable), seen, hits",
            "Progress only via observe (or explicit field updates)",
            "Invariant: 0 ≤ hits ≤ seen; threshold unchanged",
            "Terminate after full domain scan",
            "Emit hits/seen (0.0 if seen==0) from fields",
        ],
        input_kind="array_x",
        demo=demo_hit_ratio,
        trace_fn=trace_hit_ratio,
    ),
    Case(
        id="cat-madp-b0-early-exit-as-terminate",
        band="B0",
        kind="pattern",
        category_id="process-machine",
        meta_ids=list(_META_PM_SELECT),
        title="Early exit as terminate",
        problem=(
            "Decide whether any element equals target x. On first hit, "
            "early return is terminate+emit, not a sloppy break: the guard "
            "'found' is a legitimate terminal dual to 'exhausted'."
        ),
        steps=[
            "Two terminal guards: hit ⇒ True; exhausted ⇒ False",
            "Early exit must preserve post: result ⇔ ∃i a[i]==x",
            "Measure still well-founded on the non-early path",
            "On hit: stop; remaining suffix irrelevant",
            "Prefer early terminate when only a boolean is required",
        ],
        input_kind="array_x",
        demo=demo_contains,
        trace_fn=trace_contains,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b0-process-machine",
    band="B0",
    category_id="process-machine",
    title="Process machine",
    case_ids=[c.id for c in CASES],
    summary=(
        "Parse → state → progress → terminate → emit: named phase shell, "
        "parse-once view, emit gated on terminal, state objects, early exit "
        "as terminate. Pure-Python process demos only."
    ),
)
