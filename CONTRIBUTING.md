# Contributing

## Scope

This monorepo is **product** SoT for apps (traceviz, drilldeck). The madp KB under
`Documents/dev-inputs` is a one-way source of ideas — **never dual-write** product → KB.

## Rules

- Python only for MVP0+
- Catalog demos/solvers: pure Python; no `heapq` / `deque` / `bisect` / `itertools` as solvers
- Stable case ids from the KB (`cat-madp-bN-*`) stay stable
- No REF PDF shipping
- Pin stays green: `./scripts/smoke.sh` → `OK: algospec-mvp7` (current)
- List CLI kinds (`list_values` / `list_cycle` / `list_n` / `list_lr` / `list_x`) pass
  **value lists** to solvers; modules own `from_list` / `wire_cycle`

## Git workflow (department + product)

SoT pattern: `010-kb-version-control-systems` standards v0-git-workflow · reftree/fusebox practice.

| Rule | Practice |
|------|----------|
| **main** | Integration-only · releasable · green smoke |
| **Feature branches** | Day-to-day work on `feature/mvpN-short-slug` (e.g. `feature/mvp4-b0-catalog`) |
| **Land** | Green smoke on feature → merge to `main` (local ort merge OK while remote absent) |
| **When remote exists** | Private remote by slug · land via **private PR** · **never force-push main** · retain `feature/*` after merge |
| **Commits** | Short imperative subjects |
| **Tags** | After lead re-smoke ACCEPT: `product-mvpN` **and** `v0.N.0` on the merge tip |
| **Remote** | Local git only until explicit ship GO · then private GH by slug |

### MVP branch naming (catalog grow ladder)

| MVP | Branch (feature) | Pin |
|-----|------------------|-----|
| MVP3 | `feature/mvp3-b2-catalog` | `OK: algospec-mvp3` (landed) |
| MVP4 | `feature/mvp4-b0-catalog` | `OK: algospec-mvp4` (landed) |
| MVP5 | `feature/mvp5-b1-catalog` | `OK: algospec-mvp5` (landed) |
| MVP6 | `feature/mvp6-b3-catalog` | `OK: algospec-mvp6` (landed) |
| MVP7 | `feature/mvp7-b4-catalog` | `OK: algospec-mvp7` (this branch) · full B0–B4 core; walls skipped |

**Note:** MVP0–MVP3 shipped linear on `main` during local birth; branches `feature/mvp0-birth` … `feature/mvp3-b2-catalog` were **backfilled** as history markers. **MVP4+ must develop on feature branches** before merge.

### Dev-output implementer

| Role | Owns |
|------|------|
| implementer / dev-output | commits on **feature branch** only · no force-push main |
| dev-lead | co-sign smoke · merge to main · tag · dual-stamp KB |

## Dev workflow

```bash
git checkout main && git pull  # when remote exists
git checkout -b feature/mvpN-short-slug
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
# … implement …
make smoke   # must print current OK: algospec-mvpN
# lead: merge → tag product-mvpN + v0.N.0
```

## Layout ownership

| Path | Owns |
|------|------|
| `src/algospec/catalog/` | Case/Category registry + band reimplementations + cli_kinds |
| `src/algospec/util/` | listnode · parse · heap helpers |
| `src/algospec/traceviz/` | Trace / list / show / demo CLI |
| `src/algospec/drilldeck/` | Drill CLI: list · assert (compare vs oracle) |
