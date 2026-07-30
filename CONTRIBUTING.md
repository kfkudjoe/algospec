# Contributing

## Scope

This monorepo is the **product** SoT for the **algospec** apps (`traceviz`, `drilldeck`) and the
in-tree **catalog package**. Upstream teaching materials (if any) are **one-way**: never write product
source or docs back into private knowledge bases.

## Rules

- Python only
- Catalog demos/solvers: pure Python; no `heapq` / `deque` / `bisect` / `itertools` as solvers
- Stable case ids (`cat-madp-bN-*`) stay stable
- **No third-party book PDFs** in this tree (smoke fails on `*.pdf`)
- Pin stays green: `./scripts/smoke.sh` → `OK: algospec-mvp7` (current)
- List CLI kinds (`list_values` / `list_cycle` / `list_n` / `list_lr` / `list_x`) pass
  **value lists** to solvers; modules own `from_list` / `wire_cycle`

## Git workflow

| Rule | Practice |
|------|----------|
| **main** | Integration-only · releasable · green smoke |
| **Feature branches** | Day-to-day work on `feature/mvpN-short-slug` or `feature/short-name` |
| **Land** | Green smoke on feature → merge to `main` (local ort merge OK while remote absent) |
| **When remote exists** | Private remote by slug · land via **private PR** · **never force-push main** · retain `feature/*` after merge |
| **Commits** | Short imperative subjects |
| **Tags** | After lead re-smoke ACCEPT: `product-mvpN` **and** `v0.N.0` on the merge tip |
| **Remote** | Public origin `https://github.com/kfkudjoe/algospec` · private KB never mirrored |

### Catalog ladder (landed)

| MVP | Branch (feature) | Pin |
|-----|------------------|-----|
| MVP3–MVP7 | `feature/mvp3-b2-catalog` … `feature/mvp7-b4-catalog` | `OK: algospec-mvp3` … `OK: algospec-mvp7` |

## Dev workflow

```bash
git checkout main && git pull  # when remote exists
git checkout -b feature/short-name
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
# … implement …
make smoke   # must print current OK: algospec-mvpN
```

## Layout ownership

| Path | Owns |
|------|------|
| `src/algospec/catalog/` | Case/Category registry + band reimplementations + cli_kinds |
| `src/algospec/util/` | listnode · parse · heap helpers |
| `src/algospec/traceviz/` | Trace / list / show / demo CLI |
| `src/algospec/drilldeck/` | Drill CLI: list · assert (compare vs oracle) |

## Public-release hygiene (E7b PREP)

| Rule |
|------|
| No host absolute paths (`/home/…`) in docs or code comments shipped to remote |
| No private KB paths or registry slugs in public-facing docs |
| No book PDFs · no solution manuals |
| LICENSE MIT present |
| Smoke pin green before any remote push |
