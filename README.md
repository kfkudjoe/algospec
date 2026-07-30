# algospec

Formal process ontology + catalog patterns → CLIs for **trace** (traceviz) and **drill** (drilldeck).

| Field | Value |
|-------|--------|
| Thesis | Formal process ontology + catalog patterns → CLIs for trace + drill |
| MVP | **MVP7** — full B4 core catalog 5×25 multi-band curriculum floor (B0–B4) |
| Version | **0.7.0** |
| Pin | `OK: algospec-mvp7` |
| Catalog | Python package reimplementation (apps depend on it) · **45 cats · 225 cases** (B0 5×25 + B1 11×55 + B2 13×65 + B3 11×55 + B4 5×25) · **walls skipped** |
| CLI primary | **traceviz** (`list` · `show` · `demo` · **`trace`**) · **drilldeck** (`list` · **`assert`**) |
| Stack | Python ≥3.11 · catalog package dependency · offline · public https://github.com/kfkudjoe/algospec |
| Dual-write | product → private teaching sources **FORBIDDEN** · never ship third-party book PDFs |

## Layout

```
050-product-algospec/
  src/algospec/
    catalog/          # Case/Category registry + B0–B4 multi-band + cli_kinds
      b0/             # 5 meta categories × 5 cases
      b1/             # 11 structure categories × 5 cases
      b2/             # 13 pattern categories × 5 cases
      b3/             # 11 recurse/search categories × 5 cases
      b4/             # 5 core opt categories × 5 cases (walls skipped)
    util/             # listnode · parse · heap helpers (not catalog.util)
    traceviz/         # list | show | demo | trace
    drilldeck/        # list | assert (compare oracle vs -e)
  scripts/smoke.sh
  tests/
```

## Non-goals (MVP7)

- Dual-write product into private teaching corpora
- Shipping third-party book PDFs
- Interactive drill gameplay / scoring loops (assert-only)
- B4 wall categories (`wall-*`) — **skipped** (not registered)
- Private KB dual-write · book PDFs in tree (E7b live · public product only)

## Smoke

```bash
make smoke           # → OK: algospec-mvp7
# or
./scripts/smoke.sh
```

## Quick use

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"

traceviz list
traceviz show cat-madp-b2-width-height-advance-cheaper-side
traceviz demo cat-madp-b2-opposite-ends-predicate-meet

# two-pointers (MVP1/MVP2 keep green)
traceviz trace cat-madp-b2-opposite-ends-predicate-meet -a 1,2,4,7,11 -t 9
drilldeck assert cat-madp-b2-opposite-ends-predicate-meet -a 1,2,4,7,11 -t 9 -e true

# MVP7 B4 core samples (one per B4 category)
traceviz trace cat-madp-b4-earliest-finish-leaves-max-room --intervals '1,4;3,5;0,6;5,7;3,9;5,9;6,10;8,11;8,12;2,14;12,16'
drilldeck assert cat-madp-b4-earliest-finish-leaves-max-room --intervals '1,4;3,5;0,6;5,7;3,9;5,9;6,10;8,11;8,12;2,14;12,16' -e 4
traceviz trace cat-madp-b4-memo-top-down-dict-key -n 3 -k 2
drilldeck assert cat-madp-b4-memo-top-down-dict-key -n 3 -k 2 -e 3
traceviz trace cat-madp-b4-mst-kruskal-sort-union-by-size --lists '0,1,1|1,2,2|0,2,3|0,3,4|2,3,5'
drilldeck assert cat-madp-b4-mst-kruskal-sort-union-by-size --lists '0,1,1|1,2,2|0,2,3|0,3,4|2,3,5' -e 7
traceviz trace cat-madp-b4-bare-bt-to-memoized-return -n 10
drilldeck assert cat-madp-b4-bare-bt-to-memoized-return -n 10 -e 55
traceviz trace cat-madp-b4-instance-encode-decode-pair -a 3,1,4,1,5 -t 9
drilldeck assert cat-madp-b4-instance-encode-decode-pair -a 3,1,4,1,5 -t 9 -e true

# MVP6 B3 samples (one per B3 category — still green)
traceviz trace cat-madp-b3-base-case-before-recurse-guard -n 5
drilldeck assert cat-madp-b3-base-case-before-recurse-guard -n 5 -e 120
traceviz trace cat-madp-b3-inorder-bst-sorted-emit -a 5,3,7,2,4
drilldeck assert cat-madp-b3-inorder-bst-sorted-emit -a 5,3,7,2,4 -e '[2, 3, 4, 5, 7]'
traceviz trace cat-madp-b3-level-order-list-queue-head -a 5,3,7,2,4
drilldeck assert cat-madp-b3-level-order-list-queue-head -a 5,3,7,2,4 -e '[5, 3, 7, 2, 4]'
traceviz trace cat-madp-b3-adj-dfs-visited-mark-enter --lists '0,1|1,2'
drilldeck assert cat-madp-b3-adj-dfs-visited-mark-enter --lists '0,1|1,2' -e '[0, 1, 2]'
traceviz trace cat-madp-b3-choose-explore-unchoose-template -a 1,2
drilldeck assert cat-madp-b3-choose-explore-unchoose-template -a 1,2 -e 2
traceviz trace cat-madp-b3-kahn-indegree-zero-queue --lists '0,1|1,2'
drilldeck assert cat-madp-b3-kahn-indegree-zero-queue --lists '0,1|1,2' -e '[0, 1, 2]'
traceviz trace cat-madp-b3-split-mid-conquer-merge-shell -a 3,1,2
drilldeck assert cat-madp-b3-split-mid-conquer-merge-shell -a 3,1,2 -e '[1, 2, 3]'
traceviz trace cat-madp-b3-swap-fix-perms-backtrack -a 1,2
drilldeck assert cat-madp-b3-swap-fix-perms-backtrack -a 1,2 -e 2
traceviz trace cat-madp-b3-start-index-choose-k-recurse -a 1,2,3 -k 2
drilldeck assert cat-madp-b3-start-index-choose-k-recurse -a 1,2,3 -k 2 -e 3
traceviz trace cat-madp-b3-include-exclude-power-set-dfs -a 1,2
drilldeck assert cat-madp-b3-include-exclude-power-set-dfs -a 1,2 -e '[[1, 2], [1], [2], []]'
traceviz trace cat-madp-b3-partition-count-only-no-list -n 4
drilldeck assert cat-madp-b3-partition-count-only-no-list -n 4 -e 5

# MVP5 B1 samples (one per B1 category — still green)
traceviz trace cat-madp-b1-index-scan-empty-unit -a 3,1,4,1,5,9,2,6,5,3,5,8
drilldeck assert cat-madp-b1-index-scan-empty-unit -a 3,1,4,1,5,9,2,6,5,3,5,8 -e 9
traceviz trace cat-madp-b1-reverse-singly-three-ptr -a 1,2,3,4
drilldeck assert cat-madp-b1-reverse-singly-three-ptr -a 1,2,3,4 -e '[4, 3, 2, 1]'
traceviz trace cat-madp-b1-lifo-fifo-order-oracle -a 1,2,3,4
drilldeck assert cat-madp-b1-lifo-fifo-order-oracle -a 1,2,3,4 -e '[4, 3, 2, 1]'
traceviz trace cat-madp-b1-set-as-map-true -a 1,2,1,3
drilldeck assert cat-madp-b1-set-as-map-true -a 1,2,1,3 -e 3
traceviz trace cat-madp-b1-bst-search-insert-shape -a 5,3,7,2,4
drilldeck assert cat-madp-b1-bst-search-insert-shape -a 5,3,7,2,4 -e '[2, 3, 4, 5, 7]'
traceviz trace cat-madp-b1-sift-down-extract-min -a 3,1,2
drilldeck assert cat-madp-b1-sift-down-extract-min -a 3,1,2 -e '[1, 2, 3]'
traceviz trace cat-madp-b1-adj-list-undirected-add-edge --lists '0,1|1,2'
drilldeck assert cat-madp-b1-adj-list-undirected-add-edge --lists '0,1|1,2' -e 2
traceviz trace cat-madp-b1-insert-path-end-flag --tokens apple,app
drilldeck assert cat-madp-b1-insert-path-end-flag --tokens apple,app -e 2
traceviz trace cat-madp-b1-make-set-find-naive -n 5
drilldeck assert cat-madp-b1-make-set-find-naive -n 5 -e 4
traceviz trace cat-madp-b1-row-major-flat-index -m '1,2,3;4,5,6'
drilldeck assert cat-madp-b1-row-major-flat-index -m '1,2,3;4,5,6' -e '[1, 2, 3, 4, 5, 6]'
traceviz trace cat-madp-b1-dual-write-mutator-template -a 3,5,2,7
drilldeck assert cat-madp-b1-dual-write-mutator-template -a 3,5,2,7 -e 2

# MVP4 B0 samples (one per B0 category — still green)
traceviz trace cat-madp-b0-empty-domain-refuse -a 3,1,4,1,5
drilldeck assert cat-madp-b0-empty-domain-refuse -a 3,1,4,1,5 -e 5
traceviz trace cat-madp-b0-phase-shell-linear-scan -a 1,2,3,4
drilldeck assert cat-madp-b0-phase-shell-linear-scan -a 1,2,3,4 -e 10
traceviz trace cat-madp-b0-prefix-max-invariant -a 2,5,1,8,4
drilldeck assert cat-madp-b0-prefix-max-invariant -a 2,5,1,8,4 -e '[2, 5, 5, 8, 8]'
traceviz trace cat-madp-b0-worst-case-honesty -n 5
drilldeck assert cat-madp-b0-worst-case-honesty -n 5 -e 5
traceviz trace cat-madp-b0-wrong-family-detect -a 1,3,2
drilldeck assert cat-madp-b0-wrong-family-detect -a 1,3,2 -e linear-scan

# MVP3 B2 samples (one per B2 category — still green)
traceviz trace cat-madp-b2-at-most-k-kind-freq-shrink -a 1,2,1,2,3 -k 2
drilldeck assert cat-madp-b2-at-most-k-kind-freq-shrink -a 1,2,1,2,3 -k 2 -e 4
traceviz trace cat-madp-b2-cycle-detect-meet-or-null -a 1,2,3 --cycle-at -1
drilldeck assert cat-madp-b2-cycle-detect-meet-or-null -a 1,2,3 --cycle-at -1 -e false
traceviz trace cat-madp-b2-half-open-lo-hi-invariant-pin -a 1,3,5,7,9 -t 7
drilldeck assert cat-madp-b2-half-open-lo-hi-invariant-pin -a 1,3,5,7,9 -t 7 -e 3
traceviz trace cat-madp-b2-reverse-singly-three-ptr-segment -a 1,2,3,4,5 --left 2 --right 4
drilldeck assert cat-madp-b2-reverse-singly-three-ptr-segment -a 1,2,3,4,5 --left 2 --right 4 -e '[1, 4, 3, 2, 5]'
traceviz trace cat-madp-b2-sort-key-then-linear-overlap-merge --intervals '1,3;2,6;8,10'
drilldeck assert cat-madp-b2-sort-key-then-linear-overlap-merge --intervals '1,3;2,6;8,10' -e '[[1, 6], [8, 10]]'
traceviz trace cat-madp-b2-handroll-minheap-stream-heads --lists '1,4,5|1,3,4|2,6'
drilldeck assert cat-madp-b2-handroll-minheap-stream-heads --lists '1,4,5|1,3,4|2,6' -e '[1, 1, 2, 3, 4, 4, 5, 6]'
traceviz trace cat-madp-b2-swap-until-index-equals-value -a 3,1,5,4,2
drilldeck assert cat-madp-b2-swap-until-index-equals-value -a 3,1,5,4,2 -e '[1, 2, 3, 4, 5]'
traceviz trace cat-madp-b2-first-last-seen-index-map -a 1,2,1,2,3 -x 1
drilldeck assert cat-madp-b2-first-last-seen-index-map -a 1,2,1,2,3 -x 1 -e 3
traceviz trace cat-madp-b2-xor-cancel-pair-scan -a 2,3,2,4,4
drilldeck assert cat-madp-b2-xor-cancel-pair-scan -a 2,3,2,4,4 -e 3
traceviz trace cat-madp-b2-handroll-minheap-bounded-k -a 3,1,5,12,2,11 -k 3
drilldeck assert cat-madp-b2-handroll-minheap-bounded-k -a 3,1,5,12,2,11 -k 3 -e '[5, 11, 12]'
traceviz trace cat-madp-b2-maxheap-minheap-median-pair -a 1,2,3
drilldeck assert cat-madp-b2-maxheap-minheap-median-pair -a 1,2,3 -e 2
traceviz trace cat-madp-b2-spiral-layer-bounds-contract -m '1,2,3;4,5,6;7,8,9'
drilldeck assert cat-madp-b2-spiral-layer-bounds-contract -m '1,2,3;4,5,6;7,8,9' -e '[1, 2, 3, 6, 9, 8, 7, 4, 5]'
```

Trace stdout always includes markers `TRACE case=…`, `result …`, and `TRACE end`.

Assert stdout always includes markers `ASSERT case=…`, `expected …`, `actual …`, and `ASSERT PASS` or `ASSERT FAIL` (exit 0 / 1).

## Catalog contract

Apps import `algospec.catalog` only:

- `list_categories()` / `get_category(category_id)`
- `list_cases(category_id=None)` / `get_case(case_id)`
- Cases expose `trace_fn` → `(result, list[TraceEvent])` and `input_kind` for CLI wire
- Multi-band registry loads **B0 then B1 then B2 then B3 then B4** via importlib (soft-skip missing modules)

**B0 categories (5):** `problem-contract` · `process-machine` · `invariant-progress` · `resource-model` · `select-and-trace`.

**B1 categories (11):** `array-string-adt` · `linked-list` · `stack-queue` · `hashmap-set` · `tree-struct` · `heap-pq` · `graph-struct` · `trie-struct` · `union-find-struct` · `matrix-as-grid` · `custom-ds`.

**B2 categories (13):** `two-pointers` · `sliding-window` · `fast-slow` · `modified-binary-search` · `inplace-ll` · `merge-intervals` · `k-way-merge` · `cyclic-sort` · `knowing-what-to-track` · `bitwise` · `top-k` · `two-heaps` · `matrix`.

**B3 categories (11):** `recursion-fundamentals` · `tree-dfs` · `tree-bfs` · `graph-dfs-bfs` · `backtracking` · `topological-sort` · `divide-conquer-recurse` · `combinatorics-perms` · `combinatorics-combs` · `combinatorics-subsets` · `combinatorics-partitions`.

**B4 core categories (5):** `greedy` · `dp` · `graph-opt` · `backtrack-to-dp` · `reduction`. **Walls skipped** (not registered).

List solvers take **value lists** (and ints); modules wire `Node` heads internally. CLI `list_*` kinds pass Python lists, not nodes.

B0/B1 add CLI kinds `string_only` (`-s`) and `string_list` (`--tokens`). Bare string tokens (e.g. `linear-scan`) are valid assert expected values.
