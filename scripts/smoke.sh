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

# Structural: multi-band totals 45 cats / 225 cases; B0 5/25; B1 11/55; B2 13/65; B3 11/55; B4 5/25
python3 -c "from algospec.catalog import list_cases, list_categories; assert len(list_categories())==45; assert len(list_cases())==225"
python3 -c "from algospec.catalog import list_cases, list_categories; assert len([c for c in list_categories() if c.band=='B0'])==5; assert len([c for c in list_cases() if c.band=='B0'])==25"
python3 -c "from algospec.catalog import list_cases, list_categories; assert len([c for c in list_categories() if c.band=='B1'])==11; assert len([c for c in list_cases() if c.band=='B1'])==55"
python3 -c "from algospec.catalog import list_cases, list_categories; assert len([c for c in list_categories() if c.band=='B2'])==13; assert len([c for c in list_cases() if c.band=='B2'])==65"
python3 -c "from algospec.catalog import list_cases, list_categories; assert len([c for c in list_categories() if c.band=='B3'])==11; assert len([c for c in list_cases() if c.band=='B3'])==55"
python3 -c "from algospec.catalog import list_cases, list_categories; assert len([c for c in list_categories() if c.band=='B4'])==5; assert len([c for c in list_cases() if c.band=='B4'])==25"
python3 -c "from algospec.catalog import list_cases; assert len(list_cases('two-pointers'))==5"
python3 -m algospec.traceviz list | grep -q cat-madp-b2-
python3 -m algospec.traceviz list | grep -q cat-madp-b0-
python3 -m algospec.traceviz list | grep -q cat-madp-b1-
python3 -m algospec.traceviz list | grep -q cat-madp-b3-
python3 -m algospec.traceviz list | grep -q cat-madp-b4-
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

# all 5 fixed-flag traces (MVP1/MVP2 two-pointers)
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

# MVP3: 13×(trace + assert) samples — one solid fixture per B2 category
# two-pointers
python3 -m algospec.traceviz trace cat-madp-b2-opposite-ends-predicate-meet \
  -a 1,2,4,7,11 -t 9 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-opposite-ends-predicate-meet \
  -a 1,2,4,7,11 -t 9 -e true | grep -q 'ASSERT PASS'
# sliding-window
python3 -m algospec.traceviz trace cat-madp-b2-at-most-k-kind-freq-shrink \
  -a 1,2,1,2,3 -k 2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-at-most-k-kind-freq-shrink \
  -a 1,2,1,2,3 -k 2 -e 4 | grep -q 'ASSERT PASS'
# fast-slow
python3 -m algospec.traceviz trace cat-madp-b2-cycle-detect-meet-or-null \
  -a 1,2,3 --cycle-at -1 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-cycle-detect-meet-or-null \
  -a 1,2,3 --cycle-at -1 -e false | grep -q 'ASSERT PASS'
# modified-binary-search
python3 -m algospec.traceviz trace cat-madp-b2-half-open-lo-hi-invariant-pin \
  -a 1,3,5,7,9 -t 7 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-half-open-lo-hi-invariant-pin \
  -a 1,3,5,7,9 -t 7 -e 3 | grep -q 'ASSERT PASS'
# inplace-ll
python3 -m algospec.traceviz trace cat-madp-b2-reverse-singly-three-ptr-segment \
  -a 1,2,3,4,5 --left 2 --right 4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-reverse-singly-three-ptr-segment \
  -a 1,2,3,4,5 --left 2 --right 4 -e '[1, 4, 3, 2, 5]' | grep -q 'ASSERT PASS'
# merge-intervals
python3 -m algospec.traceviz trace cat-madp-b2-sort-key-then-linear-overlap-merge \
  --intervals '1,3;2,6;8,10' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-sort-key-then-linear-overlap-merge \
  --intervals '1,3;2,6;8,10' -e '[[1, 6], [8, 10]]' | grep -q 'ASSERT PASS'
# k-way-merge
python3 -m algospec.traceviz trace cat-madp-b2-handroll-minheap-stream-heads \
  --lists '1,4,5|1,3,4|2,6' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-handroll-minheap-stream-heads \
  --lists '1,4,5|1,3,4|2,6' -e '[1, 1, 2, 3, 4, 4, 5, 6]' | grep -q 'ASSERT PASS'
# cyclic-sort
python3 -m algospec.traceviz trace cat-madp-b2-swap-until-index-equals-value \
  -a 3,1,5,4,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-swap-until-index-equals-value \
  -a 3,1,5,4,2 -e '[1, 2, 3, 4, 5]' | grep -q 'ASSERT PASS'
# knowing-what-to-track
python3 -m algospec.traceviz trace cat-madp-b2-first-last-seen-index-map \
  -a 1,2,1,2,3 -x 1 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-first-last-seen-index-map \
  -a 1,2,1,2,3 -x 1 -e 3 | grep -q 'ASSERT PASS'
# bitwise
python3 -m algospec.traceviz trace cat-madp-b2-xor-cancel-pair-scan \
  -a 2,3,2,4,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-xor-cancel-pair-scan \
  -a 2,3,2,4,4 -e 3 | grep -q 'ASSERT PASS'
# top-k
python3 -m algospec.traceviz trace cat-madp-b2-handroll-minheap-bounded-k \
  -a 3,1,5,12,2,11 -k 3 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-handroll-minheap-bounded-k \
  -a 3,1,5,12,2,11 -k 3 -e '[5, 11, 12]' | grep -q 'ASSERT PASS'
# two-heaps
python3 -m algospec.traceviz trace cat-madp-b2-maxheap-minheap-median-pair \
  -a 1,2,3 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-maxheap-minheap-median-pair \
  -a 1,2,3 -e 2 | grep -q 'ASSERT PASS'
# matrix
python3 -m algospec.traceviz trace cat-madp-b2-spiral-layer-bounds-contract \
  -m '1,2,3;4,5,6;7,8,9' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b2-spiral-layer-bounds-contract \
  -m '1,2,3;4,5,6;7,8,9' -e '[1, 2, 3, 6, 9, 8, 7, 4, 5]' | grep -q 'ASSERT PASS'

# MVP4: 5 B0 pairs (trace TRACE end + assert ASSERT PASS) — one per B0 category
# problem-contract
python3 -m algospec.traceviz trace cat-madp-b0-empty-domain-refuse \
  -a 3,1,4,1,5 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b0-empty-domain-refuse \
  -a 3,1,4,1,5 -e 5 | grep -q 'ASSERT PASS'
# process-machine
python3 -m algospec.traceviz trace cat-madp-b0-phase-shell-linear-scan \
  -a 1,2,3,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b0-phase-shell-linear-scan \
  -a 1,2,3,4 -e 10 | grep -q 'ASSERT PASS'
# invariant-progress
python3 -m algospec.traceviz trace cat-madp-b0-prefix-max-invariant \
  -a 2,5,1,8,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b0-prefix-max-invariant \
  -a 2,5,1,8,4 -e '[2, 5, 5, 8, 8]' | grep -q 'ASSERT PASS'
# resource-model
python3 -m algospec.traceviz trace cat-madp-b0-worst-case-honesty \
  -n 5 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b0-worst-case-honesty \
  -n 5 -e 5 | grep -q 'ASSERT PASS'
# select-and-trace
python3 -m algospec.traceviz trace cat-madp-b0-wrong-family-detect \
  -a 1,3,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b0-wrong-family-detect \
  -a 1,3,2 -e linear-scan | grep -q 'ASSERT PASS'

# MVP5: 11 B1 pairs (trace TRACE end + assert ASSERT PASS) — one per B1 category
# array-string-adt
python3 -m algospec.traceviz trace cat-madp-b1-index-scan-empty-unit \
  -a 3,1,4,1,5,9,2,6,5,3,5,8 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-index-scan-empty-unit \
  -a 3,1,4,1,5,9,2,6,5,3,5,8 -e 9 | grep -q 'ASSERT PASS'
# linked-list
python3 -m algospec.traceviz trace cat-madp-b1-reverse-singly-three-ptr \
  -a 1,2,3,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-reverse-singly-three-ptr \
  -a 1,2,3,4 -e '[4, 3, 2, 1]' | grep -q 'ASSERT PASS'
# stack-queue
python3 -m algospec.traceviz trace cat-madp-b1-lifo-fifo-order-oracle \
  -a 1,2,3,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-lifo-fifo-order-oracle \
  -a 1,2,3,4 -e '[4, 3, 2, 1]' | grep -q 'ASSERT PASS'
# hashmap-set
python3 -m algospec.traceviz trace cat-madp-b1-set-as-map-true \
  -a 1,2,1,3 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-set-as-map-true \
  -a 1,2,1,3 -e 3 | grep -q 'ASSERT PASS'
# tree-struct
python3 -m algospec.traceviz trace cat-madp-b1-bst-search-insert-shape \
  -a 5,3,7,2,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-bst-search-insert-shape \
  -a 5,3,7,2,4 -e '[2, 3, 4, 5, 7]' | grep -q 'ASSERT PASS'
# heap-pq
python3 -m algospec.traceviz trace cat-madp-b1-sift-down-extract-min \
  -a 3,1,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-sift-down-extract-min \
  -a 3,1,2 -e '[1, 2, 3]' | grep -q 'ASSERT PASS'
# graph-struct
python3 -m algospec.traceviz trace cat-madp-b1-adj-list-undirected-add-edge \
  --lists '0,1|1,2' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-adj-list-undirected-add-edge \
  --lists '0,1|1,2' -e 2 | grep -q 'ASSERT PASS'
# trie-struct
python3 -m algospec.traceviz trace cat-madp-b1-insert-path-end-flag \
  --tokens apple,app | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-insert-path-end-flag \
  --tokens apple,app -e 2 | grep -q 'ASSERT PASS'
# union-find
python3 -m algospec.traceviz trace cat-madp-b1-make-set-find-naive \
  -n 5 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-make-set-find-naive \
  -n 5 -e 4 | grep -q 'ASSERT PASS'
# matrix-as-grid
python3 -m algospec.traceviz trace cat-madp-b1-row-major-flat-index \
  -m '1,2,3;4,5,6' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-row-major-flat-index \
  -m '1,2,3;4,5,6' -e '[1, 2, 3, 4, 5, 6]' | grep -q 'ASSERT PASS'
# custom-ds
python3 -m algospec.traceviz trace cat-madp-b1-dual-write-mutator-template \
  -a 3,5,2,7 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b1-dual-write-mutator-template \
  -a 3,5,2,7 -e 2 | grep -q 'ASSERT PASS'

# MVP6: 11 B3 pairs (trace TRACE end + assert ASSERT PASS) — one per B3 category
# recursion-fundamentals (factorial)
python3 -m algospec.traceviz trace cat-madp-b3-base-case-before-recurse-guard \
  -n 5 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-base-case-before-recurse-guard \
  -n 5 -e 120 | grep -q 'ASSERT PASS'
# tree-dfs (inorder BST)
python3 -m algospec.traceviz trace cat-madp-b3-inorder-bst-sorted-emit \
  -a 5,3,7,2,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-inorder-bst-sorted-emit \
  -a 5,3,7,2,4 -e '[2, 3, 4, 5, 7]' | grep -q 'ASSERT PASS'
# tree-bfs (level order)
python3 -m algospec.traceviz trace cat-madp-b3-level-order-list-queue-head \
  -a 5,3,7,2,4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-level-order-list-queue-head \
  -a 5,3,7,2,4 -e '[5, 3, 7, 2, 4]' | grep -q 'ASSERT PASS'
# graph-dfs-bfs (adj DFS order)
python3 -m algospec.traceviz trace cat-madp-b3-adj-dfs-visited-mark-enter \
  --lists '0,1|1,2' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-adj-dfs-visited-mark-enter \
  --lists '0,1|1,2' -e '[0, 1, 2]' | grep -q 'ASSERT PASS'
# backtracking (perms count)
python3 -m algospec.traceviz trace cat-madp-b3-choose-explore-unchoose-template \
  -a 1,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-choose-explore-unchoose-template \
  -a 1,2 -e 2 | grep -q 'ASSERT PASS'
# topological-sort (Kahn)
python3 -m algospec.traceviz trace cat-madp-b3-kahn-indegree-zero-queue \
  --lists '0,1|1,2' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-kahn-indegree-zero-queue \
  --lists '0,1|1,2' -e '[0, 1, 2]' | grep -q 'ASSERT PASS'
# divide-conquer-recurse (mergesort)
python3 -m algospec.traceviz trace cat-madp-b3-split-mid-conquer-merge-shell \
  -a 3,1,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-split-mid-conquer-merge-shell \
  -a 3,1,2 -e '[1, 2, 3]' | grep -q 'ASSERT PASS'
# combinatorics-perms (count)
python3 -m algospec.traceviz trace cat-madp-b3-swap-fix-perms-backtrack \
  -a 1,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-swap-fix-perms-backtrack \
  -a 1,2 -e 2 | grep -q 'ASSERT PASS'
# combinatorics-combs
python3 -m algospec.traceviz trace cat-madp-b3-start-index-choose-k-recurse \
  -a 1,2,3 -k 2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-start-index-choose-k-recurse \
  -a 1,2,3 -k 2 -e 3 | grep -q 'ASSERT PASS'
# combinatorics-subsets (power set)
python3 -m algospec.traceviz trace cat-madp-b3-include-exclude-power-set-dfs \
  -a 1,2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-include-exclude-power-set-dfs \
  -a 1,2 -e '[[1, 2], [1], [2], []]' | grep -q 'ASSERT PASS'
# combinatorics-partitions (count)
python3 -m algospec.traceviz trace cat-madp-b3-partition-count-only-no-list \
  -n 4 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b3-partition-count-only-no-list \
  -n 4 -e 5 | grep -q 'ASSERT PASS'

# MVP7: 5 B4 core pairs (trace TRACE end + assert ASSERT PASS) — one per B4 category
# greedy earliest-finish
python3 -m algospec.traceviz trace cat-madp-b4-earliest-finish-leaves-max-room \
  --intervals '1,4;3,5;0,6;5,7;3,9;5,9;6,10;8,11;8,12;2,14;12,16' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b4-earliest-finish-leaves-max-room \
  --intervals '1,4;3,5;0,6;5,7;3,9;5,9;6,10;8,11;8,12;2,14;12,16' -e 4 | grep -q 'ASSERT PASS'
# dp unique paths
python3 -m algospec.traceviz trace cat-madp-b4-memo-top-down-dict-key \
  -n 3 -k 2 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b4-memo-top-down-dict-key \
  -n 3 -k 2 -e 3 | grep -q 'ASSERT PASS'
# graph-opt kruskal
python3 -m algospec.traceviz trace cat-madp-b4-mst-kruskal-sort-union-by-size \
  --lists '0,1,1|1,2,2|0,2,3|0,3,4|2,3,5' | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b4-mst-kruskal-sort-union-by-size \
  --lists '0,1,1|1,2,2|0,2,3|0,3,4|2,3,5' -e 7 | grep -q 'ASSERT PASS'
# backtrack-to-dp fib
python3 -m algospec.traceviz trace cat-madp-b4-bare-bt-to-memoized-return \
  -n 10 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b4-bare-bt-to-memoized-return \
  -n 10 -e 55 | grep -q 'ASSERT PASS'
# reduction pair sum
python3 -m algospec.traceviz trace cat-madp-b4-instance-encode-decode-pair \
  -a 3,1,4,1,5 -t 9 | grep -q 'TRACE end'
python3 -m algospec.drilldeck assert cat-madp-b4-instance-encode-decode-pair \
  -a 3,1,4,1,5 -t 9 -e true | grep -q 'ASSERT PASS'

python3 -m pytest tests/ -q

echo "OK: algospec-mvp7"
