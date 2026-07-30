# algospec

Formal process ontology + catalog patterns → CLIs for **trace** (traceviz) and **drill** (drilldeck).

| Field | Value |
|-------|--------|
| Thesis | Formal process ontology + catalog patterns → CLIs for trace + drill |
| MVP | **MVP0** scaffold |
| Pin | `OK: algospec-mvp0` |
| Catalog | Python package reimplementation (apps depend on it) · pilot **two-pointers** only |
| CLI primary | **traceviz** first; drilldeck stub |
| Stack | Python ≥3.11 · catalog package dependency · offline · local git only |
| Dual-write | product → KB **FORBIDDEN** · never ship REF PDFs |

## Layout

```
050-product-algospec/
  src/algospec/
    catalog/          # Case/Category registry + pilot two-pointers
    traceviz/         # list | show | demo
    drilldeck/        # MVP0 stub
  scripts/smoke.sh
  tests/
```

## Non-goals (MVP0)

- Dual-write product → madp KB
- Shipping REF PDFs
- Full 225-case catalog at birth (pilot: 5 two-pointers cases)
- drilldeck gameplay (arrives MVP2)

## Smoke

```bash
make smoke           # → OK: algospec-mvp0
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
drilldeck --help
```

## Catalog contract

Apps import `algospec.catalog` only:

- `list_categories()` / `get_category(category_id)`
- `list_cases(category_id=None)` / `get_case(case_id)`

Pilot category: `two-pointers` · package id `cat-index-madp-b2-two-pointers`.
