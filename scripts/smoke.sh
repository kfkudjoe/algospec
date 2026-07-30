#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

# no PDFs in product tree
if find . -name '*.pdf' 2>/dev/null | grep -q .; then
  echo "FAIL: PDF found under product tree" >&2
  find . -name '*.pdf'
  exit 1
fi

# venv: create if missing, then editable install
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python3 -m pip install -e ".[dev]" -q

python3 -c "from algospec.catalog import list_cases; assert len(list_cases('two-pointers'))==5"
python3 -m algospec.traceviz list | grep -q cat-madp-b2-
python3 -m algospec.traceviz show cat-madp-b2-width-height-advance-cheaper-side | grep -q .
python3 -m algospec.drilldeck --help

# MVP1: brief smoke traces (markers)
python3 -m algospec.traceviz trace cat-madp-b2-opposite-ends-predicate-meet \
  -a 1,2,4,7,11 -t 9 | grep -q 'TRACE case='
python3 -m algospec.traceviz trace cat-madp-b2-opposite-ends-predicate-meet \
  -a 1,2,4,7,11 -t 9 | grep -q 'result'
python3 -m algospec.traceviz trace cat-madp-b2-width-height-advance-cheaper-side \
  -H 1,8,6,2,5,4,8,3,7 | grep -q 'TRACE case='
python3 -m algospec.traceviz trace cat-madp-b2-width-height-advance-cheaper-side \
  -H 1,8,6,2,5,4,8,3,7 | grep -q 'result'

# all 5 fixed-flag traces
python3 -m algospec.traceviz trace cat-madp-b2-opposite-ends-predicate-meet \
  -a 1,2,4,7,11 -t 9 | grep -q 'TRACE end'
python3 -m algospec.traceviz trace cat-madp-b2-sorted-pair-sum-shrink-bounds \
  -a 1,2,4,7,11 -t 10 | grep -q 'TRACE end'
python3 -m algospec.traceviz trace cat-madp-b2-same-direction-read-write-cursors \
  -a 1,2,3,4,5,6 --keep even | grep -q 'TRACE end'
python3 -m algospec.traceviz trace cat-madp-b2-partition-swap-two-boundary \
  -a 3,1,4,1,5,9,2,6 --pred even | grep -q 'TRACE end'
python3 -m algospec.traceviz trace cat-madp-b2-width-height-advance-cheaper-side \
  -H 1,8,6,2,5,4,8,3,7 | grep -q 'TRACE end'

# MVP2: drilldeck list + all 5 assert PASS
python3 -m algospec.drilldeck list | grep -q cat-madp-b2-
python3 -m algospec.drilldeck assert cat-madp-b2-opposite-ends-predicate-meet \
  -a 1,2,4,7,11 -t 9 -e true | grep -q 'ASSERT PASS'
python3 -m algospec.drilldeck assert cat-madp-b2-sorted-pair-sum-shrink-bounds \
  -a 1,2,4,7,11 -t 10 -e 9 | grep -q 'ASSERT PASS'
python3 -m algospec.drilldeck assert cat-madp-b2-same-direction-read-write-cursors \
  -a 1,2,3,4,5,6 --keep even -e 3 | grep -q 'ASSERT PASS'
python3 -m algospec.drilldeck assert cat-madp-b2-partition-swap-two-boundary \
  -a 3,1,4,1,5,9,2,6 --pred even -e 3 | grep -q 'ASSERT PASS'
python3 -m algospec.drilldeck assert cat-madp-b2-width-height-advance-cheaper-side \
  -H 1,8,6,2,5,4,8,3,7 -e 49 | grep -q 'ASSERT PASS'

python3 -m pytest tests/ -q

echo "OK: algospec-mvp2"
