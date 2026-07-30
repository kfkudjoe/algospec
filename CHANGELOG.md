# Changelog

All notable changes to this project are documented in this file.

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
