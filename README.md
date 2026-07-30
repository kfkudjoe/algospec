# algospec

Formal process ontology + catalog patterns → CLIs for **trace** (traceviz) and **drill** (drilldeck).

| Field | Value |
|-------|--------|
| Thesis | Formal process ontology + catalog patterns → CLIs for trace + drill |
| MVP | **MVP3** — full B2 catalog 13×5 with trace + assert |
| Version | **0.3.0** |
| Pin | `OK: algospec-mvp3` |
| Catalog | Python package reimplementation (apps depend on it) · **13 B2 categories · 65 cases** |
| CLI primary | **traceviz** (`list` · `show` · `demo` · **`trace`**) · **drilldeck** (`list` · **`assert`**) |
| Stack | Python ≥3.11 · catalog package dependency · offline · local git only |
| Dual-write | product → KB **FORBIDDEN** · never ship REF PDFs |

## Layout

```
050-product-algospec/
  src/algospec/
    catalog/          # Case/Category registry + B2 band (13×5) + cli_kinds
    util/             # listnode · parse · heap helpers (not catalog.util)
    traceviz/         # list | show | demo | trace
    drilldeck/        # list | assert (compare oracle vs -e)
  scripts/smoke.sh
  tests/
```

## Non-goals (MVP3)

- Dual-write product → madp KB
- Shipping REF PDFs
- Interactive drill gameplay / scoring loops (assert-only)
- Full multi-band catalog beyond B2

## Smoke

```bash
make smoke           # → OK: algospec-mvp3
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

# MVP3 samples (one per B2 category)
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

B2 categories (13): `two-pointers` · `sliding-window` · `fast-slow` · `modified-binary-search` · `inplace-ll` · `merge-intervals` · `k-way-merge` · `cyclic-sort` · `knowing-what-to-track` · `bitwise` · `top-k` · `two-heaps` · `matrix`.

List solvers take **value lists** (and ints); modules wire `Node` heads internally. CLI `list_*` kinds pass Python lists, not nodes.
