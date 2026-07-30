# algospec

Formal process ontology + catalog patterns → CLIs for **trace** (traceviz) and **drill** (drilldeck).

| Field | Value |
|-------|--------|
| Thesis | Formal process ontology + catalog patterns → CLIs for trace + drill |
| MVP | **MVP2** — drilldeck assert for two-pointers pilot |
| Version | **0.2.0** |
| Pin | `OK: algospec-mvp2` |
| Catalog | Python package reimplementation (apps depend on it) · pilot **two-pointers** only |
| CLI primary | **traceviz** (`list` · `show` · `demo` · **`trace`**) · **drilldeck** (`list` · **`assert`**) |
| Stack | Python ≥3.11 · catalog package dependency · offline · local git only |
| Dual-write | product → KB **FORBIDDEN** · never ship REF PDFs |

## Layout

```
050-product-algospec/
  src/algospec/
    catalog/          # Case/Category registry + pilot two-pointers (+ trace_fn)
    traceviz/         # list | show | demo | trace
    drilldeck/        # list | assert (compare oracle vs -e)
  scripts/smoke.sh
  tests/
```

## Non-goals (MVP2)

- Dual-write product → madp KB
- Shipping REF PDFs
- Full 225-case catalog at birth (pilot: 5 two-pointers cases)
- Interactive drill gameplay / scoring loops (assert-only this pin)

## Smoke

```bash
make smoke           # → OK: algospec-mvp2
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

# MVP1: run steppers and print fixed TRACE blocks
traceviz trace cat-madp-b2-opposite-ends-predicate-meet -a 1,2,4,7,11 -t 9
traceviz trace -a 1,2,4,7,11 -t 9   # default case_id = opposite-ends
traceviz trace cat-madp-b2-width-height-advance-cheaper-side -H 1,8,6,2,5,4,8,3,7
traceviz trace cat-madp-b2-same-direction-read-write-cursors -a 1,2,3,4,5,6 --keep even
traceviz trace cat-madp-b2-partition-swap-two-boundary -a 3,1,4,1,5,9,2,6 --pred even
traceviz trace cat-madp-b2-sorted-pair-sum-shrink-bounds -a 1,2,4,7,11 -t 10

# MVP2: drilldeck list + assert against oracle (-e expected)
drilldeck list
drilldeck assert cat-madp-b2-opposite-ends-predicate-meet -a 1,2,4,7,11 -t 9 -e true
drilldeck assert cat-madp-b2-sorted-pair-sum-shrink-bounds -a 1,2,4,7,11 -t 10 -e 9
drilldeck assert cat-madp-b2-same-direction-read-write-cursors -a 1,2,3,4,5,6 --keep even -e 3
drilldeck assert cat-madp-b2-partition-swap-two-boundary -a 3,1,4,1,5,9,2,6 --pred even -e 3
drilldeck assert cat-madp-b2-width-height-advance-cheaper-side -H 1,8,6,2,5,4,8,3,7 -e 49
```

Trace stdout always includes markers `TRACE case=…`, `result …`, and `TRACE end`.

Assert stdout always includes markers `ASSERT case=…`, `expected …`, `actual …`, and `ASSERT PASS` or `ASSERT FAIL` (exit 0 / 1).

## Catalog contract

Apps import `algospec.catalog` only:

- `list_categories()` / `get_category(category_id)`
- `list_cases(category_id=None)` / `get_case(case_id)`
- Pilot cases expose `trace_fn` → `(result, list[TraceEvent])`

Pilot category: `two-pointers` · package id `cat-index-madp-b2-two-pointers`.
