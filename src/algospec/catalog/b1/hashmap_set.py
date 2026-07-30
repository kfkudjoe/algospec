"""Hashmap-set B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/hashmap-set/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
Pure dict/list chaining and open-address tables only.
"""

from __future__ import annotations

from typing import Any, Callable

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# ADT helpers (chaining / open-address / set-as-map / rehash)
# ---------------------------------------------------------------------------


class ChainMap:
    """Hash map with separate chaining (list buckets)."""

    def __init__(self, m: int = 8) -> None:
        if m <= 0:
            raise ValueError("bucket count must be positive")
        self._m = m
        self._buckets: list[list[tuple[Any, Any]]] = [[] for _ in range(m)]
        self._size = 0

    def _idx(self, key: Any) -> int:
        return hash(key) % self._m

    def put(self, key: Any, value: Any) -> None:
        i = self._idx(key)
        chain = self._buckets[i]
        for j, (k, _) in enumerate(chain):
            if k == key:
                chain[j] = (key, value)
                return
        chain.append((key, value))
        self._size += 1

    def get(self, key: Any) -> Any:
        i = self._idx(key)
        for k, v in self._buckets[i]:
            if k == key:
                return v
        raise KeyError(key)

    def size(self) -> int:
        return self._size


class LinearProbeMap:
    """Open-address hash map with linear probing (no delete)."""

    def __init__(self, m: int = 8) -> None:
        if m <= 0:
            raise ValueError("table size must be positive")
        self._m = m
        self._slots: list[tuple[Any, Any] | None] = [None] * m
        self._size = 0

    def _probe_start(self, key: Any) -> int:
        return hash(key) % self._m

    def put(self, key: Any, value: Any) -> None:
        start = self._probe_start(key)
        first_empty: int | None = None
        for t in range(self._m):
            j = (start + t) % self._m
            slot = self._slots[j]
            if slot is None:
                if first_empty is None:
                    first_empty = j
                break
            k, _ = slot
            if k == key:
                self._slots[j] = (key, value)
                return
        if first_empty is None:
            raise OverflowError("table full")
        self._slots[first_empty] = (key, value)
        self._size += 1

    def get(self, key: Any) -> Any:
        start = self._probe_start(key)
        for t in range(self._m):
            j = (start + t) % self._m
            slot = self._slots[j]
            if slot is None:
                raise KeyError(key)
            k, v = slot
            if k == key:
                return v
        raise KeyError(key)

    def size(self) -> int:
        return self._size


class HashSet:
    """Set ADT as map element → True."""

    def __init__(self) -> None:
        self._m: dict[Any, bool] = {}

    def add(self, x: Any) -> None:
        if x not in self._m:
            self._m[x] = True

    def contains(self, x: Any) -> bool:
        return x in self._m

    def remove(self, x: Any) -> None:
        if x in self._m:
            del self._m[x]

    def size(self) -> int:
        return len(self._m)


class TraceChainMap:
    """Tiny chaining map with explicit hash and put traces."""

    def __init__(self, m: int, hash_fn: Callable[[Any], int]) -> None:
        self._m = m
        self._hash = hash_fn
        self._buckets: list[list[tuple[Any, Any]]] = [[] for _ in range(m)]
        self.trace: list[dict[str, Any]] = []

    def put(self, key: Any, value: Any) -> None:
        i = self._hash(key) % self._m
        chain = self._buckets[i]
        updated = False
        for j, (k, _) in enumerate(chain):
            if k == key:
                chain[j] = (key, value)
                updated = True
                break
        if not updated:
            chain.append((key, value))
        self.trace.append(
            {
                "op": "put",
                "key": key,
                "bucket": i,
                "chain_keys": [k for k, _ in chain],
                "chain_len": len(chain),
            }
        )

    def max_chain_len(self) -> int:
        return max((len(c) for c in self._buckets), default=0)

    def get_steps(self, key: Any) -> tuple[Any, int]:
        i = self._hash(key) % self._m
        steps = 0
        for k, v in self._buckets[i]:
            steps += 1
            if k == key:
                return v, steps
        raise KeyError(key)


class GrowingChainMap:
    """Chaining map that rehashes when load factor exceeds max."""

    def __init__(self, m: int = 2, load_max: float = 0.75) -> None:
        self._m = m
        self._load_max = load_max
        self._buckets: list[list[tuple[Any, Any]]] = [[] for _ in range(m)]
        self._size = 0
        self.grow_count = 0

    def _idx(self, key: Any) -> int:
        return hash(key) % self._m

    def _rehash(self, new_m: int) -> None:
        old = self._buckets
        self._m = new_m
        self._buckets = [[] for _ in range(new_m)]
        self._size = 0
        self.grow_count += 1
        for chain in old:
            for k, v in chain:
                self._put_no_grow(k, v)

    def _put_no_grow(self, key: Any, value: Any) -> None:
        i = self._idx(key)
        chain = self._buckets[i]
        for j, (k, _) in enumerate(chain):
            if k == key:
                chain[j] = (key, value)
                return
        chain.append((key, value))
        self._size += 1

    def put(self, key: Any, value: Any) -> None:
        i = self._idx(key)
        exists = any(k == key for k, _ in self._buckets[i])
        if not exists and self._m > 0:
            load_after = (self._size + 1) / self._m
            if load_after > self._load_max:
                self._rehash(self._m * 2)
        self._put_no_grow(key, value)

    def get(self, key: Any) -> Any:
        for k, v in self._buckets[self._idx(key)]:
            if k == key:
                return v
        raise KeyError(key)

    def size(self) -> int:
        return self._size


# ---------------------------------------------------------------------------
# Pure solvers (CLI-friendly primaries)
# ---------------------------------------------------------------------------


def set_as_map_true(a: list[int]) -> int:
    """Insert all of a into a set-as-map; return unique size."""
    s = HashSet()
    for x in a:
        s.add(x)
    return s.size()


def chaining_bucket_put_get(a: list[int]) -> int:
    """Put each key as (k, k); return get(last key). Empty → 0."""
    if not a:
        return 0
    m = ChainMap(max(4, len(a)))
    for k in a:
        m.put(k, k)
    return int(m.get(a[-1]))


def open_address_linear_probe(a: list[int]) -> int:
    """Put each key as (k, k) into open-address table; return size."""
    # capacity: need empty slots for linear probe termination
    m = max(8, 2 * len(a) + 1)
    lp = LinearProbeMap(m)
    for k in a:
        lp.put(k, k)
    return lp.size()


def collision_chain_trace(a: list[int]) -> int:
    """Force collisions with m=2 and identity hash; return max chain length."""
    tm = TraceChainMap(2, hash_fn=lambda k: int(k))
    for k in a:
        tm.put(k, k * 10 if isinstance(k, int) else k)
    return tm.max_chain_len()


def rehash_load_factor_grow(a: list[int]) -> int:
    """Put all keys into growing chain map; return final size."""
    g = GrowingChainMap(m=2, load_max=0.75)
    for i, k in enumerate(a):
        g.put(k, k if isinstance(k, int) else i)
    return g.size()


# ---------------------------------------------------------------------------
# Trace steppers (result must match solvers)
# ---------------------------------------------------------------------------


def trace_set_as_map_true(a: list[int]) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    s = HashSet()
    step = 0
    events.append(TraceEvent(step, {"x": None, "size": 0}, "init"))
    for x in a:
        before = s.size()
        s.add(x)
        step += 1
        note = "add new" if s.size() > before else "dup no-op"
        events.append(
            TraceEvent(
                step,
                {"x": x, "size": s.size(), "contains": s.contains(x)},
                note,
            )
        )
    return s.size(), events


def trace_chaining_bucket_put_get(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    if not a:
        events.append(TraceEvent(0, {"key": None, "size": 0, "got": 0}, "empty"))
        return 0, events
    m = ChainMap(max(4, len(a)))
    step = 0
    events.append(TraceEvent(step, {"key": None, "size": 0, "got": None}, "init"))
    for k in a:
        m.put(k, k)
        step += 1
        events.append(
            TraceEvent(
                step,
                {"key": k, "size": m.size(), "bucket": hash(k) % m._m},
                "put (k,k)",
            )
        )
    got = int(m.get(a[-1]))
    step += 1
    events.append(
        TraceEvent(
            step,
            {"key": a[-1], "size": m.size(), "got": got},
            "get last",
        )
    )
    return got, events


def trace_open_address_linear_probe(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    cap = max(8, 2 * len(a) + 1)
    lp = LinearProbeMap(cap)
    step = 0
    events.append(
        TraceEvent(step, {"key": None, "size": 0, "m": cap}, "init")
    )
    for k in a:
        before = lp.size()
        lp.put(k, k)
        step += 1
        note = "insert" if lp.size() > before else "update"
        events.append(
            TraceEvent(
                step,
                {
                    "key": k,
                    "size": lp.size(),
                    "start": hash(k) % cap,
                },
                note,
            )
        )
    return lp.size(), events


def trace_collision_chain_trace(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    tm = TraceChainMap(2, hash_fn=lambda k: int(k))
    step = 0
    events.append(
        TraceEvent(step, {"key": None, "max_chain": 0, "bucket": None}, "init")
    )
    for k in a:
        tm.put(k, k * 10 if isinstance(k, int) else k)
        row = tm.trace[-1]
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "key": k,
                    "bucket": row["bucket"],
                    "chain_keys": list(row["chain_keys"]),
                    "chain_len": row["chain_len"],
                    "max_chain": tm.max_chain_len(),
                },
                "put · chain trace",
            )
        )
    return tm.max_chain_len(), events


def trace_rehash_load_factor_grow(
    a: list[int],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    g = GrowingChainMap(m=2, load_max=0.75)
    step = 0
    events.append(
        TraceEvent(
            step,
            {"key": None, "size": 0, "m": g._m, "grows": 0},
            "init",
        )
    )
    for i, k in enumerate(a):
        before_grows = g.grow_count
        g.put(k, k if isinstance(k, int) else i)
        step += 1
        note = "put"
        if g.grow_count > before_grows:
            note = "rehash+put"
        events.append(
            TraceEvent(
                step,
                {
                    "key": k,
                    "size": g.size(),
                    "m": g._m,
                    "grows": g.grow_count,
                },
                note,
            )
        )
    return g.size(), events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_set_as_map_true() -> int:
    result = set_as_map_true([1, 2, 1])
    assert result == 2
    s = HashSet()
    s.add(1)
    s.add(2)
    s.add(1)
    assert s.size() == 2
    assert s.contains(1) and s.contains(2) and not s.contains(3)
    s.remove(1)
    assert not s.contains(1) and s.size() == 1
    s.remove(9)
    assert s.size() == 1
    assert set_as_map_true([1, 1, 1]) == 1
    assert set_as_map_true([]) == 0
    return result


def demo_chaining_bucket_put_get() -> int:
    result = chaining_bucket_put_get([3, 1, 4, 1])
    assert result == 1  # last key 1 → value 1
    m = ChainMap(4)
    m.put("a", 1)
    m.put("b", 2)
    assert m.get("a") == 1 and m.get("b") == 2
    m.put("a", 9)
    assert m.get("a") == 9 and m.size() == 2
    try:
        m.get("missing")
        assert False
    except KeyError:
        pass
    assert chaining_bucket_put_get([5, 6, 7]) == 7
    assert chaining_bucket_put_get([]) == 0
    return result


def demo_open_address_linear_probe() -> int:
    result = open_address_linear_probe([1, 6, 1])
    assert result == 2  # unique keys
    lp = LinearProbeMap(5)
    lp.put(1, "one")
    lp.put(6, "six")
    assert lp.get(1) == "one"
    assert lp.get(6) == "six"
    lp.put(1, "ONE")
    assert lp.get(1) == "ONE"
    try:
        lp.get(99)
        assert False
    except KeyError:
        pass
    assert open_address_linear_probe([10, 20, 30]) == 3
    return result


def demo_collision_chain_trace() -> int:
    # even keys → bucket 0 when hash is identity and m=2
    result = collision_chain_trace([0, 2, 4, 1])
    assert result == 3
    tm = TraceChainMap(2, hash_fn=lambda k: k)
    for k in [0, 2, 4, 1]:
        tm.put(k, k * 10)
    assert tm.trace[-1]["bucket"] == 1
    assert tm.trace[2]["chain_keys"] == [0, 2, 4]
    assert tm.trace[2]["chain_len"] == 3
    v, steps = tm.get_steps(4)
    assert v == 40 and steps == 3
    v1, s1 = tm.get_steps(0)
    assert v1 == 0 and s1 == 1
    assert collision_chain_trace([1, 3, 5]) == 3
    return result


def demo_rehash_load_factor_grow() -> int:
    result = rehash_load_factor_grow(list(range(10)))
    assert result == 10
    g = GrowingChainMap(m=2, load_max=0.75)
    for i in range(10):
        g.put(i, i * i)
    assert g.size() == 10
    assert g.grow_count >= 1
    for i in range(10):
        assert g.get(i) == i * i
    g.put(0, 999)
    assert g.get(0) == 999 and g.size() == 10
    assert rehash_load_factor_grow([1, 1, 2]) == 2
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_ADT_CONTRACT = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
]
_META_ADT_CONTRACT_RES = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
    "note-madp-meta-resource-model",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-set-as-map-true",
        band="B1",
        kind="pattern",
        category_id="hashmap-set",
        meta_ids=list(_META_ADT_CONTRACT),
        title="Set as map of True",
        problem=(
            "A set is a map element → unit (True). add/contains/remove; size "
            "counts unique keys. Second add is a membership no-op for size."
        ),
        steps=[
            "Back set with dict value=True",
            "add: put key True; size only if new",
            "contains: key in map",
            "remove: delete if present (absent is no-op)",
            "Return unique size after inserting array",
        ],
        input_kind="array_only",
        demo=demo_set_as_map_true,
        trace_fn=trace_set_as_map_true,
    ),
    Case(
        id="cat-madp-b1-chaining-bucket-put-get",
        band="B1",
        kind="pattern",
        category_id="hashmap-set",
        meta_ids=list(_META_ADT_CONTRACT),
        title="Chaining bucket put/get",
        problem=(
            "Hash map with separate chaining — each bucket is a list of "
            "(key, value) pairs. put inserts or updates; get returns value "
            "or raises on miss."
        ),
        steps=[
            "buckets: list of lists; index = hash(k) % m",
            "put: scan chain for equal key → update else append",
            "get: scan chain; miss → KeyError",
            "CLI: put each a[i] as (k,k); return get(last)",
        ],
        input_kind="array_only",
        demo=demo_chaining_bucket_put_get,
        trace_fn=trace_chaining_bucket_put_get,
    ),
    Case(
        id="cat-madp-b1-open-address-linear-probe",
        band="B1",
        kind="pattern",
        category_id="hashmap-set",
        meta_ids=list(_META_ADT_CONTRACT),
        title="Open-address linear probe",
        problem=(
            "Open addressing with linear probing on a fixed table of slots "
            "(empty | (key, value)). put probes until empty or equal key; "
            "get probes until empty (miss) or equal key. No delete."
        ),
        steps=[
            "slots list length m; empty marker None",
            "start = hash(k)%m; probe j = (start+t)%m",
            "put: update on equal key; place on first empty",
            "get: miss when empty seen before key",
            "CLI: put all keys; return unique size",
        ],
        input_kind="array_only",
        demo=demo_open_address_linear_probe,
        trace_fn=trace_open_address_linear_probe,
    ),
    Case(
        id="cat-madp-b1-collision-chain-trace",
        band="B1",
        kind="pattern",
        category_id="hashmap-set",
        meta_ids=list(_META_ADT_CONTRACT),
        title="Collision chain trace",
        problem=(
            "Force collisions with a tiny table and controllable hash; "
            "emit chain lengths and bucket membership after each put. "
            "Primary result: max chain length."
        ),
        steps=[
            "m=2 buckets; identity hash",
            "After each put, record bucket index and chain keys",
            "get walks chain; count steps as probe measure",
            "Return longest chain length after all puts",
        ],
        input_kind="array_only",
        demo=demo_collision_chain_trace,
        trace_fn=trace_collision_chain_trace,
    ),
    Case(
        id="cat-madp-b1-rehash-load-factor-grow",
        band="B1",
        kind="pattern",
        category_id="hashmap-set",
        meta_ids=list(_META_ADT_CONTRACT_RES),
        title="Rehash load-factor grow",
        problem=(
            "Chaining map grows when size/m > load_max: allocate larger "
            "bucket array, reinsert all entries (rehash). Return final size."
        ),
        steps=[
            "Track size and m; load = size/m",
            "On put that exceeds load_max, grow m' = 2m",
            "Re-put every pair into new buckets",
            "Assert all keys reachable; return size",
        ],
        input_kind="array_only",
        demo=demo_rehash_load_factor_grow,
        trace_fn=trace_rehash_load_factor_grow,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-hashmap-set",
    band="B1",
    category_id="hashmap-set",
    title="Hashmap set",
    case_ids=[c.id for c in CASES],
    summary=(
        "Map/set ADTs: chaining put/get, open-address linear probe, set as "
        "map of True, collision chain trace, load-factor rehash grow."
    ),
)
