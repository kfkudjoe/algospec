# Contributing

## Scope

This monorepo is **product** SoT for apps (traceviz, drilldeck). The madp KB under
`Documents/dev-inputs` is a one-way source of ideas — **never dual-write** product → KB.

## Rules

- Python only for MVP0+
- Catalog demos/solvers: pure Python; no `heapq` / `deque` / `bisect` / `itertools` as solvers
- Stable case ids from the KB pilot (`cat-madp-b2-*`) stay stable
- No REF PDF shipping; no GitHub remote required for local work
- Pin stays green: `./scripts/smoke.sh` → `OK: algospec-mvp3`
- List CLI kinds (`list_values` / `list_cycle` / `list_n` / `list_lr` / `list_x`) pass
  **value lists** to solvers; modules own `from_list` / `wire_cycle`

## Workflow

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
make smoke
make test
```

## Layout ownership

| Path | Owns |
|------|------|
| `src/algospec/catalog/` | Case/Category registry + B2 reimplementations + cli_kinds |
| `src/algospec/util/` | listnode · parse · heap helpers |
| `src/algospec/traceviz/` | Trace / list / show / demo CLI |
| `src/algospec/drilldeck/` | Drill CLI: list · assert (compare vs oracle) |
