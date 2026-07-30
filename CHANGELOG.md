# Changelog

All notable changes to this project are documented in this file.

## [0.7.0] — 2026-07-30

### Added

- MVP7: full B4 **core** catalog **5 categories × 5 cases = 25** with `trace_fn` + `demo` each
- Multi-band registry: B0 then B1 then B2 then B3 then B4 → **45 categories · 225 cases** total
- B4 modules under `catalog/b4/`: `greedy` · `dp` · `graph-opt` · `backtrack-to-dp` · `reduction`
- Full curriculum floor **B0–B4 core**; **wall-\* categories skipped** (none registered)
- Smoke: structural 45/225 + B0 5/25 + B1 11/55 + B2 13/65 + B3 11/55 + B4 5/25 + 5× B4 (trace+assert) samples
- Pin: `OK: algospec-mvp7`

### Kept

- Full B0 5×25, B1 11×55, B2 13×65, and B3 11×55 regression

## [0.6.0] — 2026-07-30

### Added

- MVP6: full B3 catalog **11 categories × 5 cases = 55** with `trace_fn` + `demo` each
- Multi-band registry: B0 then B1 then B2 then B3 → **40 categories · 200 cases** total
- B3 modules under `catalog/b3/`: `recursion-fundamentals` · `tree-dfs` · `tree-bfs` ·
  `graph-dfs-bfs` · `backtracking` · `topological-sort` · `divide-conquer-recurse` ·
  `combinatorics-perms` · `combinatorics-combs` · `combinatorics-subsets` ·
  `combinatorics-partitions`
- Smoke: structural 40/200 + B0 5/25 + B1 11/55 + B2 13/65 + B3 11/55 + 11× B3 (trace+assert) samples
- Pin: `OK: algospec-mvp6`

### Kept

- Full B0 5×25, B1 11×55, and B2 13×65 regression (two-pointers pilot + category samples)

## [0.5.0] — 2026-07-30

### Added

- MVP5: full B1 catalog **11 categories × 5 cases = 55** with `trace_fn` + `demo` each
- Multi-band registry: B0 then B1 then B2 → **29 categories · 145 cases** total
- B1 modules under `catalog/b1/`: `array-string-adt` · `linked-list` · `stack-queue` ·
  `hashmap-set` · `tree-struct` · `heap-pq` · `graph-struct` · `trie-struct` ·
  `union-find-struct` · `matrix-as-grid` · `custom-ds`
- Smoke: structural 29/145 + B0 5/25 + B1 11/55 + B2 13/65 + 11× B1 (trace+assert) samples
- Pin: `OK: algospec-mvp5`

### Kept

- Full B0 5×25 and B2 13×65 regression (two-pointers pilot + category samples)

## [0.4.0] — 2026-07-30

### Added

- MVP4: full B0 catalog **5 categories × 5 cases = 25** with `trace_fn` + `demo` each
- Multi-band registry: B0 then B2 → **18 categories · 90 cases** total
- B0 modules: `problem-contract` · `process-machine` · `invariant-progress` ·
  `resource-model` · `select-and-trace` under `catalog/b0/`
- CLI kinds: `string_only` (`-s`) · `string_list` (`--tokens`)
- `drilldeck.compare`: bare string expected tokens (e.g. `linear-scan`)
- Smoke: structural 18/90 + B2 13/65 + B0 5/25 + 5× B0 (trace+assert) samples
- Pin: `OK: algospec-mvp4`

### Kept

- Full B2 13×65 regression (two-pointers pilot + 13 category samples)

## [0.3.0] — 2026-07-30

### Added

- MVP3: full B2 catalog **13 categories × 5 cases = 65** with `trace_fn` + `demo` each
- Shared `catalog/cli_kinds.py` input-kind registry for traceviz + drilldeck
- `util/` package: `listnode` · `parse` · hand-roll `heap` (not under catalog)
- Smoke: structural 13/65 + 13×(trace+assert) samples
- Pin: `OK: algospec-mvp3`

### Fixed

- `list_*` CLI builders pass Python value lists (and ints), not pre-wired `Node` heads;
  fast-slow / inplace-ll modules wire lists internally

## [0.2.0] — 2026-07-30

### Added

- MVP2: drilldeck assert for two-pointers pilot (5 cases)
- `drilldeck list` — pilot case ids (same catalog as traceviz)
- `drilldeck assert <case_id> [flags] -e <expected>` with fixed ASSERT markers
  (`ASSERT case=` · expected · actual · `ASSERT PASS` / `ASSERT FAIL`)
- `algospec.drilldeck.compare`: `parse_expected` · `canon` · `equal` (strict bool/int/none)
- Exit contract: PASS 0 · wrong `-e` FAIL 1 · missing flags/`-e` or unknown case → 2
- Smoke pin: `OK: algospec-mvp2`

## [0.1.0] — 2026-07-30

### Added

- MVP1: execution traces for two-pointers pilot (5 cases)
- `TraceEvent` model + `Case.trace_fn` steppers on all pilot cases
- `traceviz trace` subcommand with fixed TRACE block markers
  (`TRACE case=` · step table · `result` · `TRACE end`)
- Flags: `-a/--array`, `-H/--heights`, `-t/--target`, `--keep`, `--pred`
- Default case_id for `trace`: opposite-ends predicate meet
- Non-TTY missing required flags → exit 2 (no hang)
- Smoke pin: `OK: algospec-mvp1`

## [0.0.1] — 2026-07-30

### Added

- MVP0 monorepo scaffold: `algospec` package, local git only
- Python catalog package with two-pointers pilot (5 cases + category)
- `traceviz` CLI: list / show / demo / --version
- `drilldeck` CLI stub (drills arrive MVP2)
- Smoke pin: `OK: algospec-mvp0`
