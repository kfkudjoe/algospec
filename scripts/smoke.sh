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
python3 -m pytest tests/ -q

echo "OK: algospec-mvp0"
