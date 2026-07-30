"""Trie-struct B1: category + 5 pure-Python cases.

Stable ids match the madp KB under catalog/b1/trie-struct/.
Product catalog is Python SoT for apps — never dual-write to KB.
Solvers ban: no heapq / deque / bisect / itertools as solvers.
"""

from __future__ import annotations

from algospec.catalog.models import Case, Category, TraceEvent

# ---------------------------------------------------------------------------
# Map-child Trie (default teaching surface)
# ---------------------------------------------------------------------------


class TrieNode:
    """Map-child node; end marks complete key."""

    def __init__(self) -> None:
        self.child: dict[str, TrieNode] = {}
        self.end: bool = False


class Trie:
    """Prefix tree: insert / search / starts_with / delete; size = key count."""

    def __init__(self) -> None:
        self.root = TrieNode()
        self.size = 0

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            if ch not in node.child:
                node.child[ch] = TrieNode()
            node = node.child[ch]
        if not node.end:
            node.end = True
            self.size += 1
        else:
            node.end = True

    def _walk(self, s: str) -> TrieNode | None:
        node = self.root
        for ch in s:
            if ch not in node.child:
                return None
            node = node.child[ch]
        return node

    def search(self, word: str) -> bool:
        n = self._walk(word)
        return n is not None and n.end

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None

    def delete(self, word: str, prune: bool = True) -> bool:
        """Clear end for word. If prune, drop nodes with no remaining keys."""

        def rec(node: TrieNode, i: int) -> bool:
            """Return True if node still useful after delete attempt."""
            if i == len(word):
                if not node.end:
                    return node.end or bool(node.child)
                node.end = False
                return bool(node.child)
            ch = word[i]
            if ch not in node.child:
                return node.end or bool(node.child)
            child_useful = rec(node.child[ch], i + 1)
            if prune and not child_useful:
                del node.child[ch]
            return node.end or bool(node.child)

        before = self.search(word)
        if before:
            rec(self.root, 0)
            self.size -= 1
        return before

    def count_ends(self) -> int:
        """DFS count of end flags (should equal size)."""

        def walk(node: TrieNode) -> int:
            total = 1 if node.end else 0
            for ch in node.child:
                total += walk(node.child[ch])
            return total

        return walk(self.root)


# ---------------------------------------------------------------------------
# Array-child (fixed a-z alphabet)
# ---------------------------------------------------------------------------


class ArrayNode:
    def __init__(self) -> None:
        self.children: list[ArrayNode | None] = [None] * 26
        self.end = False


def _az_idx(ch: str) -> int:
    o = ord(ch) - ord("a")
    if not (0 <= o < 26):
        raise ValueError("char outside a-z")
    return o


def arr_insert(root: ArrayNode, word: str) -> None:
    node = root
    for ch in word:
        i = _az_idx(ch)
        if node.children[i] is None:
            node.children[i] = ArrayNode()
        nxt = node.children[i]
        assert nxt is not None
        node = nxt
    node.end = True


def arr_search(root: ArrayNode, word: str) -> bool:
    node: ArrayNode | None = root
    for ch in word:
        if node is None:
            return False
        node = node.children[_az_idx(ch)]
    return node is not None and node.end


# ---------------------------------------------------------------------------
# Pure-Python solvers
# ---------------------------------------------------------------------------


def insert_path_end_count(tokens: list[str]) -> int:
    """Insert tokens; return number of keys with end flag (unique size)."""
    t = Trie()
    for w in tokens:
        t.insert(w)
    return t.size


def search_exact_vs_prefix(tokens: list[str]) -> list[bool]:
    """Insert tokens; return [search("app"), starts_with("app")]."""
    t = Trie()
    for w in tokens:
        t.insert(w)
    return [t.search("app"), t.starts_with("app")]


def alphabet_map_find(tokens: list[str]) -> bool:
    """Insert tokens into map-child trie; return search of last token.

    Demo also pins array-child for pure a-z keys.
    Empty tokens → False.
    """
    if not tokens:
        return False
    t = Trie()
    for w in tokens:
        t.insert(w)
    return t.search(tokens[-1])


def empty_key_starts_with(s: str) -> bool:
    """Insert s; return starts_with("") — empty prefix always present at root.

    Empty-key policy: insert "" sets root.end; starts_with("") is always True.
    """
    t = Trie()
    t.insert(s)
    return t.starts_with("")


def clear_end_size(tokens: list[str]) -> int:
    """Insert all tokens, delete last (with prune); return remaining size."""
    t = Trie()
    for w in tokens:
        t.insert(w)
    if tokens:
        t.delete(tokens[-1], prune=True)
    return t.size


# ---------------------------------------------------------------------------
# Trace steppers
# ---------------------------------------------------------------------------


def trace_insert_path_end_count(
    tokens: list[str],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    t = Trie()
    step = 0
    events.append(
        TraceEvent(step, {"phase": "state", "size": 0, "tokens": list(tokens)}, "empty trie")
    )
    for w in tokens:
        node = t.root
        path: list[str] = []
        for ch in w:
            if ch not in node.child:
                node.child[ch] = TrieNode()
            node = node.child[ch]
            path.append(ch)
        was_new = not node.end
        if was_new:
            t.size += 1
        node.end = True
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "word": w,
                    "path": list(path),
                    "new_key": was_new,
                    "size": t.size,
                    "end": True,
                },
                "insert path + end" if was_new else "re-insert same key",
            )
        )
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "size": t.size, "ends": t.count_ends()},
            "emit key count",
        )
    )
    return t.size, events


def trace_search_exact_vs_prefix(
    tokens: list[str],
) -> tuple[list[bool], list[TraceEvent]]:
    events: list[TraceEvent] = []
    t = Trie()
    step = 0
    for w in tokens:
        t.insert(w)
        step += 1
        events.append(
            TraceEvent(step, {"phase": "progress", "insert": w, "size": t.size}, "insert")
        )
    probe = "app"
    node = t.root
    missing = False
    for ch in probe:
        step += 1
        if ch not in node.child:
            missing = True
            events.append(
                TraceEvent(
                    step,
                    {"phase": "walk", "ch": ch, "ok": False},
                    "prefix walk miss",
                )
            )
            break
        node = node.child[ch]
        events.append(
            TraceEvent(
                step,
                {"phase": "walk", "ch": ch, "ok": True, "end_here": node.end},
                "prefix walk step",
            )
        )
    if missing:
        result = [False, False]
    else:
        result = [node.end, True]
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "emit",
                "probe": probe,
                "search": result[0],
                "starts_with": result[1],
            },
            "emit [search, starts_with]",
        )
    )
    return result, events


def trace_alphabet_map_find(
    tokens: list[str],
) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    step = 0
    if not tokens:
        events.append(TraceEvent(step, {"phase": "emit", "found": False}, "empty tokens"))
        return False, events
    t = Trie()
    events.append(
        TraceEvent(step, {"phase": "state", "rep": "map-child"}, "map trie")
    )
    for w in tokens:
        t.insert(w)
        step += 1
        events.append(
            TraceEvent(step, {"phase": "progress", "insert": w}, "map insert")
        )
    target = tokens[-1]
    found = t.search(target)
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "target": target, "found": found},
            "search last token",
        )
    )
    return found, events


def trace_empty_key_starts_with(s: str) -> tuple[bool, list[TraceEvent]]:
    events: list[TraceEvent] = []
    t = Trie()
    step = 0
    events.append(
        TraceEvent(
            step,
            {"phase": "state", "root_end": t.root.end, "s": s},
            "root = empty prefix",
        )
    )
    t.insert(s)
    step += 1
    events.append(
        TraceEvent(
            step,
            {
                "phase": "progress",
                "inserted": s,
                "root_end": t.root.end,
                "search_empty": t.search(""),
            },
            "insert (zero-iter walk if empty)",
        )
    )
    ok = t.starts_with("")
    step += 1
    events.append(
        TraceEvent(
            step,
            {"phase": "emit", "starts_with_empty": ok},
            "starts_with('') always True",
        )
    )
    return ok, events


def trace_clear_end_size(
    tokens: list[str],
) -> tuple[int, list[TraceEvent]]:
    events: list[TraceEvent] = []
    t = Trie()
    step = 0
    for w in tokens:
        t.insert(w)
        step += 1
        events.append(
            TraceEvent(step, {"phase": "progress", "insert": w, "size": t.size}, "insert")
        )
    if tokens:
        victim = tokens[-1]
        before = t.search(victim)
        t.delete(victim, prune=True)
        step += 1
        events.append(
            TraceEvent(
                step,
                {
                    "phase": "progress",
                    "delete": victim,
                    "had_key": before,
                    "size": t.size,
                    "still_search": t.search(victim),
                },
                "clear end + prune",
            )
        )
    step += 1
    events.append(
        TraceEvent(step, {"phase": "emit", "size": t.size}, "emit remaining size")
    )
    return t.size, events


# ---------------------------------------------------------------------------
# Fixture demos
# ---------------------------------------------------------------------------


def demo_insert_path_end_count() -> int:
    result = insert_path_end_count(["app", "apple", "ape"])
    assert result == 3
    assert insert_path_end_count(["hi", "hi", "hi"]) == 1  # unique keys
    assert insert_path_end_count([]) == 0
    t = Trie()
    t.insert("app")
    t.insert("apple")
    assert t._walk("app") is not None and t._walk("app").end
    assert t._walk("ap") is not None and not t._walk("ap").end
    return result


def demo_search_exact_vs_prefix() -> list[bool]:
    # only "apple" → search("app") False, starts_with("app") True
    result = search_exact_vs_prefix(["apple"])
    assert result == [False, True]
    assert search_exact_vs_prefix(["app", "apple"]) == [True, True]
    assert search_exact_vs_prefix(["ape"]) == [False, False]
    t = Trie()
    t.insert("apple")
    assert not t.search("appl") and t.starts_with("appl")
    return result


def demo_alphabet_map_find() -> bool:
    result = alphabet_map_find(["cat", "c@t"])
    assert result is True
    # map allows non a-z; array refuses
    ar, mr = ArrayNode(), Trie()
    arr_insert(ar, "cat")
    mr.insert("cat")
    mr.insert("c@t")
    assert arr_search(ar, "cat") and mr.search("cat") and mr.search("c@t")
    try:
        arr_insert(ar, "c@t")
        assert False, "array trie must refuse non a-z"
    except ValueError:
        pass
    assert alphabet_map_find([]) is False
    return result


def demo_empty_key_starts_with() -> bool:
    result = empty_key_starts_with("")
    assert result is True
    assert empty_key_starts_with("a") is True  # empty prefix always
    t = Trie()
    assert t.starts_with("") and not t.search("")
    t.insert("")
    assert t.search("") and t.root.end
    t.insert("a")
    assert t.search("a") and t.search("")
    return result


def demo_clear_end_size() -> int:
    # insert app, apple, ape; delete apple → size 2
    result = clear_end_size(["app", "apple", "ape"])
    assert result == 2
    t = Trie()
    t.insert("app")
    t.insert("apple")
    t.insert("ape")
    assert t.delete("apple", prune=True)
    assert not t.search("apple")
    assert t.search("app") and t.search("ape")
    # "le" tail pruned
    n_app = t.root.child["a"].child["p"].child["p"]
    assert "l" not in n_app.child
    assert clear_end_size(["hi"]) == 0
    assert clear_end_size([]) == 0
    return result


# ---------------------------------------------------------------------------
# Cases + category
# ---------------------------------------------------------------------------

_META_ADT = [
    "note-madp-meta-adt-structure",
    "note-madp-meta-problem-contract",
]

CASES: list[Case] = [
    Case(
        id="cat-madp-b1-insert-path-end-flag",
        band="B1",
        kind="pattern",
        category_id="trie-struct",
        meta_ids=list(_META_ADT),
        title="Insert path end flag",
        problem=(
            "Insert creates child edges along the key and sets end at the "
            "terminal. Return the number of stored keys (end-flag count)."
        ),
        steps=[
            "Start at root",
            "For each char: create child edge if missing",
            "Set end=True at terminal; size++ if new",
            "Emit size (unique keys with end flag)",
        ],
        input_kind="string_list",
        demo=demo_insert_path_end_count,
        trace_fn=trace_insert_path_end_count,
    ),
    Case(
        id="cat-madp-b1-search-exact-vs-prefix",
        band="B1",
        kind="pattern",
        category_id="trie-struct",
        meta_ids=list(_META_ADT),
        title="Search exact vs prefix",
        problem=(
            "search requires path + end; starts_with requires path only. "
            "After insert, emit [search('app'), starts_with('app')]."
        ),
        steps=[
            "Insert all tokens",
            "Walk probe 'app'",
            "search = walk ok and end",
            "starts_with = walk ok; emit [search, starts_with]",
        ],
        input_kind="string_list",
        demo=demo_search_exact_vs_prefix,
        trace_fn=trace_search_exact_vs_prefix,
    ),
    Case(
        id="cat-madp-b1-alphabet-array-vs-map-child",
        band="B1",
        kind="pattern",
        category_id="trie-struct",
        meta_ids=list(_META_ADT),
        title="Alphabet array vs map child",
        problem=(
            "Fixed Σ may use children[26]; open keys use map children. Same "
            "external insert/search contract. Emit map-search of last token."
        ),
        steps=[
            "Map node: dict children for arbitrary chars",
            "Array node: index = ord(c)-ord('a') for a-z only",
            "Insert all tokens into map trie",
            "Emit search(last token)",
        ],
        input_kind="string_list",
        demo=demo_alphabet_map_find,
        trace_fn=trace_alphabet_map_find,
    ),
    Case(
        id="cat-madp-b1-empty-key-root-end",
        band="B1",
        kind="pattern",
        category_id="trie-struct",
        meta_ids=list(_META_ADT),
        title="Empty key root end",
        problem=(
            "Empty string key is the root. Insert '' sets root.end. "
            "starts_with('') is always True (empty prefix path exists)."
        ),
        steps=[
            "insert: zero-iteration walk lands on root",
            "search('') ⇔ root.end",
            "starts_with('') ⇔ True always",
            "Emit starts_with('') after insert(s)",
        ],
        input_kind="string_only",
        demo=demo_empty_key_starts_with,
        trace_fn=trace_empty_key_starts_with,
    ),
    Case(
        id="cat-madp-b1-clear-end-optional-prune",
        band="B1",
        kind="pattern",
        category_id="trie-struct",
        meta_ids=list(_META_ADT),
        title="Clear end optional prune",
        problem=(
            "Delete clears end at the key node; optional prune drops child "
            "edges with no remaining keys. Insert all, delete last, emit size."
        ),
        steps=[
            "Insert all tokens",
            "Walk path of last token; clear end",
            "Prune leafward empty non-end nodes",
            "Emit remaining key count",
        ],
        input_kind="string_list",
        demo=demo_clear_end_size,
        trace_fn=trace_clear_end_size,
    ),
]

CATEGORY = Category(
    id="cat-index-madp-b1-trie-struct",
    band="B1",
    category_id="trie-struct",
    title="Trie structure",
    case_ids=[c.id for c in CASES],
    summary=(
        "Prefix tree ADT: insert path+end, exact vs prefix, array vs map "
        "children, empty-key root policy, clear-end with optional prune."
    ),
)
