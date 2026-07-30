# algospec

Formal process ontology + catalog patterns → CLIs for **trace** (traceviz) and **drill** (drilldeck).

| Field | Value |
|-------|--------|
| Thesis | Formal process ontology + catalog patterns → CLIs for trace + drill |
| MVP | **MVP4** — full B0 catalog 5×5 multi-band with B2 regression |
| Version | **0.4.0** |
| Pin | `OK: algospec-mvp4` |
| Catalog | Python package reimplementation (apps depend on it) · **18 cats · 90 cases** (B0 5×25 + B2 13×65) |
| CLI primary | **traceviz** (`list` · `show` · `demo` · **`trace`**) · **drilldeck** (`list` · **`assert`**) |
| Stack | Python ≥3.11 · catalog package dependency · offline · local git only |
| Dual-write | product → KB **FORBIDDEN** · never ship REF PDFs |

## Layout

```
050-product-algospec/
  src/algospec/
    catalog/          # Case/Category registry + B0 + B2 multi-band + cli_kinds
      b0/             # 5 meta categories × 5 cases
      b2/             # 13 pattern categories × 5 cases
    util/             # listnode · parse · heap helpers (not catalog.util)
    traceviz/         # list | show | demo | trace
    drilldeck/        # list | assert (compare oracle vs -e)
  scripts/smoke.sh
  tests/
```

## Non-goals (MVP4)

- Dual-write product → madp KB
- Shipping REF PDFs
- Interactive drill gameplay / scoring loops (assert-only)
- B1 / B3 / B4 bands (later MVPs)

## Smoke

```bash
make smoke           # → OK: algospec-mvp4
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

# MVP4 B0 samples (one per B0 category)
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
- Multi-band registry loads **B0 then B2** via importlib (soft-skip missing modules)

**B0 categories (5):** `problem-contract` · `process-machine` · `invariant-progress` · `resource-model` · `select-and-trace`.

**B2 categories (13):** `two-pointers` · `sliding-window` · `fast-slow` · `modified-binary-search` · `inplace-ll` · `merge-intervals` · `k-way-merge` · `cyclic-sort` · `knowing-what-to-track` · `bitwise` · `top-k` · `two-heaps` · `matrix`.

List solvers take **value lists** (and ints); modules wire `Node` heads internally. CLI `list_*` kinds pass Python lists, not nodes.

B0 adds CLI kinds `string_only` (`-s`) and `string_list` (`--tokens`). Bare string tokens (e.g. `linear-scan`) are valid assert expected values.
