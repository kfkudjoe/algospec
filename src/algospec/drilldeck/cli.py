"""drilldeck CLI: list | assert <case_id> | --version (MVP2).

Depends only on algospec.catalog + local compare. No interactive input().
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import Any

from algospec import __version__
from algospec.catalog import get_case, list_cases
from algospec.drilldeck.compare import canon, equal, parse_expected

_KEEP_CHOICES = ("even", "odd", "nonzero", "positive")
_PRED_CHOICES = ("even", "odd", "nonzero", "positive")


def parse_int_list(raw: str) -> list[int]:
    """Parse comma and/or whitespace separated integers."""
    parts = [p for p in re.split(r"[\s,]+", raw.strip()) if p]
    if not parts:
        raise ValueError("empty integer list")
    try:
        return [int(p) for p in parts]
    except ValueError as exc:
        raise ValueError(f"invalid integer list: {raw!r}") from exc


def _case_kind(case_id: str) -> str:
    """Map case id substring to required-input family."""
    if "width-height" in case_id:
        return "width-height"
    if "same-direction" in case_id:
        return "same-direction"
    if "partition" in case_id:
        return "partition"
    if "opposite-ends" in case_id or "sorted-pair" in case_id:
        return "pair-sum"
    return "pair-sum"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="drilldeck",
        description="algospec drill deck — MVP2 list + assert against oracle.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"drilldeck {__version__}",
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="List pilot cases (id + title)")

    p_assert = sub.add_parser(
        "assert",
        help="Run case trace_fn and compare result to --expected",
    )
    p_assert.add_argument("case_id", help="Stable case id")
    p_assert.add_argument(
        "-a",
        "--array",
        dest="array",
        default=None,
        help="Integer array (comma and/or whitespace separated)",
    )
    p_assert.add_argument(
        "-H",
        "--heights",
        dest="heights",
        default=None,
        help="Heights array for width-height cases (preferred over -a)",
    )
    p_assert.add_argument(
        "-t",
        "--target",
        dest="target",
        type=int,
        default=None,
        help="Target sum for opposite-ends / sorted-pair cases",
    )
    p_assert.add_argument(
        "--keep",
        dest="keep",
        choices=_KEEP_CHOICES,
        default=None,
        help="Keep predicate name for same-direction compact",
    )
    p_assert.add_argument(
        "--pred",
        dest="pred",
        choices=_PRED_CHOICES,
        default=None,
        help="Partition predicate name",
    )
    p_assert.add_argument(
        "-e",
        "--expected",
        dest="expected",
        required=True,
        help="Expected oracle value (true/false/none/null/int)",
    )

    return parser


def cmd_list() -> int:
    cases = list_cases()
    for c in cases:
        print(f"{c.id}\t{c.title}")
    return 0


def _missing(name: str) -> int:
    print(f"missing required argument: {name}", file=sys.stderr)
    return 2


def cmd_assert(args: argparse.Namespace) -> int:
    case_id = args.case_id
    try:
        case = get_case(case_id)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if case.trace_fn is None:
        print(f"no trace_fn for {case_id}", file=sys.stderr)
        return 2

    try:
        expected = parse_expected(args.expected)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    kind = _case_kind(case_id)
    try:
        if kind == "width-height":
            raw_h = args.heights if args.heights is not None else args.array
            if raw_h is None or raw_h == "":
                return _missing("-H/--heights (or -a/--array)")
            heights = parse_int_list(raw_h)
            result, _ = case.trace_fn(heights)
            input_line = f"h={heights}"
        elif kind == "same-direction":
            if args.array is None or args.array == "":
                return _missing("-a/--array")
            if args.keep is None:
                return _missing("--keep")
            arr = parse_int_list(args.array)
            result, _ = case.trace_fn(arr, args.keep)
            input_line = f"a={arr} keep={args.keep}"
        elif kind == "partition":
            if args.array is None or args.array == "":
                return _missing("-a/--array")
            if args.pred is None:
                return _missing("--pred")
            arr = parse_int_list(args.array)
            result, _ = case.trace_fn(arr, args.pred)
            input_line = f"a={arr} pred={args.pred}"
        else:
            # pair-sum: opposite-ends / sorted-pair (default)
            if args.array is None or args.array == "":
                return _missing("-a/--array")
            if args.target is None:
                return _missing("-t/--target")
            arr = parse_int_list(args.array)
            result, _ = case.trace_fn(arr, args.target)
            input_line = f"a={arr} target={args.target}"
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 — surface stepper failures cleanly
        print(str(exc), file=sys.stderr)
        return 2

    exp_c = canon(expected)
    act_c = canon(result)  # type: ignore[arg-type]
    passed = equal(result, expected)  # type: ignore[arg-type]

    print(f"ASSERT case={case_id}")
    print(input_line)
    print(f"expected {exp_c}")
    print(f"actual {act_c}")
    print(f"ASSERT {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "list":
        return cmd_list()
    if args.command == "assert":
        return cmd_assert(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
