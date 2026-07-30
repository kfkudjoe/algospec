"""traceviz CLI: list | show <case_id> | demo <case_id> | trace [case_id] | --version.

Depends only on algospec.catalog (+ cli_kinds + local render).
"""

from __future__ import annotations

import argparse
import sys

from algospec import __version__
from algospec.catalog import get_case, list_cases
from algospec.catalog.cli_kinds import add_kind_flags, build_call
from algospec.traceviz.render import render_trace

DEFAULT_TRACE_CASE = "cat-madp-b2-opposite-ends-predicate-meet"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="traceviz",
        description="Trace and inspect algospec catalog cases (MVP1: two-pointers pilot).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"traceviz {__version__}",
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="List pilot cases (id + title)")

    p_show = sub.add_parser("show", help="Show case title, problem, steps, meta_ids")
    p_show.add_argument("case_id", help="Stable case id")

    p_demo = sub.add_parser("demo", help="Run case demo if present")
    p_demo.add_argument("case_id", help="Stable case id")

    p_trace = sub.add_parser("trace", help="Run case stepper and print TRACE block")
    p_trace.add_argument(
        "case_id",
        nargs="?",
        default=DEFAULT_TRACE_CASE,
        help=f"Stable case id (default: {DEFAULT_TRACE_CASE})",
    )
    add_kind_flags(p_trace)

    return parser


def cmd_list() -> int:
    cases = list_cases()
    for c in cases:
        print(f"{c.id}\t{c.title}")
    return 0


def cmd_show(case_id: str) -> int:
    try:
        case = get_case(case_id)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"title: {case.title}")
    print(f"id: {case.id}")
    print(f"band: {case.band}")
    print(f"category_id: {case.category_id}")
    print(f"meta_ids: {', '.join(case.meta_ids)}")
    print()
    print("problem:")
    print(case.problem)
    print()
    print("steps:")
    for i, step in enumerate(case.steps, 1):
        print(f"  {i}. {step}")
    return 0


def cmd_demo(case_id: str) -> int:
    try:
        case = get_case(case_id)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if case.demo is None:
        print(f"no demo for {case_id}", file=sys.stderr)
        return 1
    result = case.demo()
    print(result)
    return 0


def cmd_trace(args: argparse.Namespace) -> int:
    case_id = args.case_id
    try:
        case = get_case(case_id)
    except KeyError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if case.trace_fn is None:
        print(f"no trace_fn for {case_id}", file=sys.stderr)
        return 1

    try:
        built = build_call(case.input_kind, args, interactive=True)
        result, events = case.trace_fn(*built.args)
    except ValueError as exc:
        msg = str(exc)
        print(msg, file=sys.stderr)
        if msg.startswith("missing required argument"):
            return 2
        return 1
    except Exception as exc:  # noqa: BLE001 — surface stepper failures cleanly
        print(str(exc), file=sys.stderr)
        return 1

    sys.stdout.write(
        render_trace(case_id, built.input_line, result, events)
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    if args.command == "list":
        return cmd_list()
    if args.command == "show":
        return cmd_show(args.case_id)
    if args.command == "demo":
        return cmd_demo(args.case_id)
    if args.command == "trace":
        return cmd_trace(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
