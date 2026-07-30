"""traceviz CLI: list | show <case_id> | demo <case_id> | trace [case_id] | --version.

Depends only on algospec.catalog (+ local render).
"""

from __future__ import annotations

import argparse
import re
import sys
from typing import Any

from algospec import __version__
from algospec.catalog import get_case, list_cases
from algospec.traceviz.render import render_trace

DEFAULT_TRACE_CASE = "cat-madp-b2-opposite-ends-predicate-meet"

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
    p_trace.add_argument(
        "-a",
        "--array",
        dest="array",
        default=None,
        help="Integer array (comma and/or whitespace separated)",
    )
    p_trace.add_argument(
        "-H",
        "--heights",
        dest="heights",
        default=None,
        help="Heights array for width-height cases (alias for -a; preferred if both set)",
    )
    p_trace.add_argument(
        "-t",
        "--target",
        dest="target",
        type=int,
        default=None,
        help="Target sum for opposite-ends / sorted-pair cases",
    )
    p_trace.add_argument(
        "--keep",
        dest="keep",
        choices=_KEEP_CHOICES,
        default=None,
        help="Keep predicate name for same-direction compact",
    )
    p_trace.add_argument(
        "--pred",
        dest="pred",
        choices=_PRED_CHOICES,
        default=None,
        help="Partition predicate name",
    )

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


def _case_kind(case_id: str) -> str:
    """Map case id to required-input family."""
    if "width-height" in case_id:
        return "width-height"
    if "same-direction" in case_id:
        return "same-direction"
    if "partition" in case_id:
        return "partition"
    if "opposite-ends" in case_id or "sorted-pair" in case_id:
        return "pair-sum"
    # Unknown shape — treat as pair-sum default for prompt hints.
    return "pair-sum"


def _require(
    name: str,
    value: Any,
    prompt: str,
    *,
    transform=None,
) -> Any:
    """Return value or prompt (TTY) / exit 2 (non-TTY) when missing."""
    if value is not None and value != "":
        return transform(value) if transform else value
    if sys.stdin.isatty():
        raw = input(prompt)
        try:
            return transform(raw) if transform else raw
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            raise SystemExit(1) from exc
    print(f"missing required argument: {name}", file=sys.stderr)
    raise SystemExit(2)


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

    kind = _case_kind(case_id)
    try:
        if kind == "width-height":
            raw_h = args.heights if args.heights is not None else args.array
            heights = _require(
                "-H/--heights (or -a/--array)",
                raw_h,
                "heights (comma/space ints): ",
                transform=parse_int_list,
            )
            result, events = case.trace_fn(heights)
            input_line = f"h={heights}"
        elif kind == "same-direction":
            arr = _require(
                "-a/--array",
                args.array,
                "array (comma/space ints): ",
                transform=parse_int_list,
            )
            keep = _require(
                "--keep",
                args.keep,
                f"keep {{{','.join(_KEEP_CHOICES)}}}: ",
            )
            if keep not in _KEEP_CHOICES:
                print(
                    f"invalid --keep {keep!r}; choose one of {list(_KEEP_CHOICES)}",
                    file=sys.stderr,
                )
                return 1
            result, events = case.trace_fn(arr, keep)
            input_line = f"a={arr} keep={keep}"
        elif kind == "partition":
            arr = _require(
                "-a/--array",
                args.array,
                "array (comma/space ints): ",
                transform=parse_int_list,
            )
            pred = _require(
                "--pred",
                args.pred,
                f"pred {{{','.join(_PRED_CHOICES)}}}: ",
            )
            if pred not in _PRED_CHOICES:
                print(
                    f"invalid --pred {pred!r}; choose one of {list(_PRED_CHOICES)}",
                    file=sys.stderr,
                )
                return 1
            result, events = case.trace_fn(arr, pred)
            input_line = f"a={arr} pred={pred}"
        else:
            # pair-sum: opposite-ends / sorted-pair
            arr = _require(
                "-a/--array",
                args.array,
                "array (comma/space ints): ",
                transform=parse_int_list,
            )
            target = _require(
                "-t/--target",
                args.target,
                "target (int): ",
                transform=lambda s: int(s) if not isinstance(s, int) else s,
            )
            result, events = case.trace_fn(arr, target)
            input_line = f"a={arr} target={target}"
    except SystemExit:
        raise
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 — surface stepper failures cleanly
        print(str(exc), file=sys.stderr)
        return 1

    sys.stdout.write(render_trace(case_id, input_line, result, events))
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
