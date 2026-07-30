"""drilldeck CLI: list | assert <case_id> | --version (MVP2).

Depends on algospec.catalog (+ cli_kinds) + local compare. No interactive input().
"""

from __future__ import annotations

import argparse
import sys

from algospec import __version__
from algospec.catalog import get_case, list_cases
from algospec.catalog.cli_kinds import add_kind_flags, build_call
from algospec.drilldeck.compare import canon, equal, parse_expected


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
    add_kind_flags(p_assert)
    p_assert.add_argument(
        "-e",
        "--expected",
        dest="expected",
        required=True,
        help="Expected oracle value (true/false/none/null/int/float/list)",
    )

    return parser


def cmd_list() -> int:
    cases = list_cases()
    for c in cases:
        print(f"{c.id}\t{c.title}")
    return 0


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

    try:
        built = build_call(case.input_kind, args, interactive=False)
        result, _ = case.trace_fn(*built.args)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 — surface stepper failures cleanly
        print(str(exc), file=sys.stderr)
        return 2

    exp_c = canon(expected)
    act_c = canon(result)
    passed = equal(result, expected)

    print(f"ASSERT case={case_id}")
    print(built.input_line)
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
