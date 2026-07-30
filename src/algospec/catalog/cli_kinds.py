"""Shared CLI input-kind registry for traceviz and drilldeck.

Maps ``Case.input_kind`` → flags, build args, and input_line strings.
Replaces case-id substring hacks in both CLIs.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from typing import Any, Callable

from algospec.util.parse import (
    parse_int_list,
    parse_interval,
    parse_intervals,
    parse_lists,
    parse_matrix,
)

_KEEP_CHOICES = ("even", "odd", "nonzero", "positive")
_PRED_CHOICES = ("even", "odd", "nonzero", "positive")


@dataclass(frozen=True)
class BuiltCall:
    """Resolved positional args for ``trace_fn`` / solver plus display line."""

    args: tuple[Any, ...]
    input_line: str


def _missing(name: str) -> ValueError:
    return ValueError(f"missing required argument: {name}")


def _prompt_raw(prompt: str) -> str:
    return input(prompt)


def _require(
    name: str,
    value: Any,
    *,
    interactive: bool,
    prompt: str,
    transform: Callable[[Any], Any] | None = None,
    empty_is_missing: bool = True,
) -> Any:
    """Return transformed value or prompt / raise missing."""
    present = value is not None and not (empty_is_missing and value == "")
    if present:
        return transform(value) if transform else value
    if interactive and sys.stdin.isatty():
        raw = _prompt_raw(prompt)
        try:
            return transform(raw) if transform else raw
        except ValueError:
            raise
    raise _missing(name)


def _as_int(v: Any) -> int:
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    return int(v)


def _as_keep(v: Any) -> str:
    s = str(v)
    if s not in _KEEP_CHOICES:
        raise ValueError(
            f"invalid --keep {s!r}; choose one of {list(_KEEP_CHOICES)}"
        )
    return s


def _as_pred(v: Any) -> str:
    s = str(v)
    if s not in _PRED_CHOICES:
        raise ValueError(
            f"invalid --pred {s!r}; choose one of {list(_PRED_CHOICES)}"
        )
    return s


# ---------------------------------------------------------------------------
# Per-kind builders
# ---------------------------------------------------------------------------


def _build_pair_sum(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    arr = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="array (comma/space ints): ",
        transform=parse_int_list,
    )
    target = _require(
        "-t/--target",
        ns.target,
        interactive=interactive,
        prompt="target (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((arr, target), f"a={arr} target={target}")


def _build_array_pred_keep(
    ns: argparse.Namespace, *, interactive: bool
) -> BuiltCall:
    arr = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="array (comma/space ints): ",
        transform=parse_int_list,
    )
    keep = _require(
        "--keep",
        ns.keep,
        interactive=interactive,
        prompt=f"keep {{{','.join(_KEEP_CHOICES)}}}: ",
        transform=_as_keep,
    )
    return BuiltCall((arr, keep), f"a={arr} keep={keep}")


def _build_array_pred_pred(
    ns: argparse.Namespace, *, interactive: bool
) -> BuiltCall:
    arr = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="array (comma/space ints): ",
        transform=parse_int_list,
    )
    pred = _require(
        "--pred",
        ns.pred,
        interactive=interactive,
        prompt=f"pred {{{','.join(_PRED_CHOICES)}}}: ",
        transform=_as_pred,
    )
    return BuiltCall((arr, pred), f"a={arr} pred={pred}")


def _build_heights(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    # Prefer -H over -a
    raw_h = ns.heights if getattr(ns, "heights", None) is not None else ns.array
    heights = _require(
        "-H/--heights (or -a/--array)",
        raw_h,
        interactive=interactive,
        prompt="heights (comma/space ints): ",
        transform=parse_int_list,
    )
    return BuiltCall((heights,), f"h={heights}")


def _build_array_only(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    arr = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="array (comma/space ints): ",
        transform=parse_int_list,
    )
    return BuiltCall((arr,), f"a={arr}")


def _build_array_k(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    arr = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="array (comma/space ints): ",
        transform=parse_int_list,
    )
    k = _require(
        "-k/--k",
        ns.k,
        interactive=interactive,
        prompt="k (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((arr, k), f"a={arr} k={k}")


def _build_array_x(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    arr = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="array (comma/space ints): ",
        transform=parse_int_list,
    )
    x = _require(
        "-x/--x",
        ns.x,
        interactive=interactive,
        prompt="x (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((arr, x), f"a={arr} x={x}")


def _build_scalar_n(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    n = _require(
        "-n/--n",
        ns.n,
        interactive=interactive,
        prompt="n (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((n,), f"n={n}")


def _build_scalar_nk(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    n = _require(
        "-n/--n",
        ns.n,
        interactive=interactive,
        prompt="n (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    k = _require(
        "-k/--k",
        ns.k,
        interactive=interactive,
        prompt="k (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((n, k), f"n={n} k={k}")


def _build_list_values(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    # Solvers wire Node heads internally from value lists.
    vals = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="list values (comma/space ints): ",
        transform=parse_int_list,
    )
    return BuiltCall((vals,), f"values={vals}")


def _build_list_cycle(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    # Pass (vals, cycle_at); modules call wire_cycle(from_list(...)) themselves.
    vals = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="list values (comma/space ints): ",
        transform=parse_int_list,
    )
    cycle_raw = getattr(ns, "cycle_at", None)
    if cycle_raw is None:
        cycle_at = -1
    else:
        cycle_at = _as_int(cycle_raw)
    return BuiltCall((vals, cycle_at), f"values={vals} cycle_at={cycle_at}")


def _build_list_n(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    vals = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="list values (comma/space ints): ",
        transform=parse_int_list,
    )
    n = _require(
        "-n/--n",
        ns.n,
        interactive=interactive,
        prompt="n (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((vals, n), f"values={vals} n={n}")


def _build_list_lr(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    vals = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="list values (comma/space ints): ",
        transform=parse_int_list,
    )
    left = _require(
        "--left",
        ns.left,
        interactive=interactive,
        prompt="left (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    right = _require(
        "--right",
        ns.right,
        interactive=interactive,
        prompt="right (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((vals, left, right), f"values={vals} left={left} right={right}")


def _build_list_x(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    vals = _require(
        "-a/--array",
        ns.array,
        interactive=interactive,
        prompt="list values (comma/space ints): ",
        transform=parse_int_list,
    )
    x = _require(
        "-x/--x",
        ns.x,
        interactive=interactive,
        prompt="x (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((vals, x), f"values={vals} x={x}")

def _build_intervals(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    ivs = _require(
        "--intervals",
        ns.intervals,
        interactive=interactive,
        prompt="intervals (; separated lo,hi): ",
        transform=parse_intervals,
    )
    return BuiltCall((ivs,), f"intervals={ivs}")


def _build_intervals_b(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    a = _require(
        "--intervals",
        ns.intervals,
        interactive=interactive,
        prompt="intervals A (; separated lo,hi): ",
        transform=parse_intervals,
    )
    b = _require(
        "--intervals-b",
        ns.intervals_b,
        interactive=interactive,
        prompt="intervals B (; separated lo,hi): ",
        transform=parse_intervals,
    )
    return BuiltCall((a, b), f"intervals={a} intervals_b={b}")


def _build_intervals_new(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    ivs = _require(
        "--intervals",
        ns.intervals,
        interactive=interactive,
        prompt="intervals (; separated lo,hi): ",
        transform=parse_intervals,
    )
    new_iv = _require(
        "--new",
        ns.new_interval,
        interactive=interactive,
        prompt="new interval (lo,hi): ",
        transform=parse_interval,
    )
    return BuiltCall((ivs, new_iv), f"intervals={ivs} new={new_iv}")


def _build_matrix(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    mat = _require(
        "-m/--matrix",
        ns.matrix,
        interactive=interactive,
        prompt="matrix (; separated rows): ",
        transform=parse_matrix,
    )
    return BuiltCall((mat,), f"matrix={mat}")


def _build_matrix_t(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    mat = _require(
        "-m/--matrix",
        ns.matrix,
        interactive=interactive,
        prompt="matrix (; separated rows): ",
        transform=parse_matrix,
    )
    target = _require(
        "-t/--target",
        ns.target,
        interactive=interactive,
        prompt="target (int): ",
        transform=_as_int,
        empty_is_missing=False,
    )
    return BuiltCall((mat, target), f"matrix={mat} target={target}")


def _build_lists(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    streams = _require(
        "--lists",
        ns.lists,
        interactive=interactive,
        prompt="lists (| separated streams): ",
        transform=parse_lists,
    )
    return BuiltCall((streams,), f"lists={streams}")


def _build_string_only(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    s = _require(
        "-s/--string",
        getattr(ns, "string", None),
        interactive=interactive,
        prompt="string: ",
        empty_is_missing=True,
    )
    s = str(s)
    return BuiltCall((s,), f"string={s}")


def _parse_tokens(raw: Any) -> list[str]:
    """Comma-separated raw tokens; strip each piece."""
    parts = str(raw).split(",")
    return [p.strip() for p in parts]


def _build_string_list(ns: argparse.Namespace, *, interactive: bool) -> BuiltCall:
    tokens = _require(
        "--tokens",
        getattr(ns, "tokens", None),
        interactive=interactive,
        prompt="tokens (comma-separated): ",
        transform=_parse_tokens,
    )
    return BuiltCall((tokens,), f"tokens={tokens}")


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------

Builder = Callable[[argparse.Namespace], BuiltCall]


def _wrap(
    fn: Callable[[argparse.Namespace], BuiltCall]
    | Callable[..., BuiltCall],
) -> Callable[[argparse.Namespace, bool], BuiltCall]:
    def inner(ns: argparse.Namespace, interactive: bool) -> BuiltCall:
        return fn(ns, interactive=interactive)  # type: ignore[call-arg]

    return inner


KIND_SPECS: dict[str, Callable[[argparse.Namespace, bool], BuiltCall]] = {
    "pair_sum": _wrap(_build_pair_sum),
    "array_pred_keep": _wrap(_build_array_pred_keep),
    "array_pred_pred": _wrap(_build_array_pred_pred),
    "heights": _wrap(_build_heights),
    "array_only": _wrap(_build_array_only),
    "array_k": _wrap(_build_array_k),
    "array_window": _wrap(_build_array_k),  # alias
    "array_x": _wrap(_build_array_x),
    "scalar_n": _wrap(_build_scalar_n),
    "scalar_nk": _wrap(_build_scalar_nk),
    "list_values": _wrap(_build_list_values),
    "list_cycle": _wrap(_build_list_cycle),
    "list_n": _wrap(_build_list_n),
    "list_lr": _wrap(_build_list_lr),
    "list_x": _wrap(_build_list_x),
    "intervals": _wrap(_build_intervals),
    "intervals_b": _wrap(_build_intervals_b),
    "intervals_new": _wrap(_build_intervals_new),
    "matrix": _wrap(_build_matrix),
    "matrix_t": _wrap(_build_matrix_t),
    "lists": _wrap(_build_lists),
    "string_only": _wrap(_build_string_only),
    "string_list": _wrap(_build_string_list),
}


def get_kind(name: str) -> Callable[[argparse.Namespace, bool], BuiltCall]:
    """Return builder for kind name.

    Raises:
        KeyError: unknown input_kind.
    """
    try:
        return KIND_SPECS[name]
    except KeyError as exc:
        raise KeyError(f"unknown input_kind: {name!r}") from exc


def build_call(
    input_kind: str,
    ns: argparse.Namespace,
    *,
    interactive: bool,
) -> BuiltCall:
    """Resolve CLI namespace into call args + input_line for ``input_kind``."""
    builder = get_kind(input_kind)
    return builder(ns, interactive)


def add_kind_flags(parser: argparse.ArgumentParser) -> None:
    """Attach all kind-related flags to a subparser (trace/assert)."""
    parser.add_argument(
        "-a",
        "--array",
        dest="array",
        default=None,
        help="Integer array / list values (comma and/or whitespace separated)",
    )
    parser.add_argument(
        "-H",
        "--heights",
        dest="heights",
        default=None,
        help="Heights array (preferred over -a for heights kind)",
    )
    parser.add_argument(
        "-t",
        "--target",
        dest="target",
        type=int,
        default=None,
        help="Target / scalar int (pair_sum, matrix_t, …)",
    )
    parser.add_argument(
        "--keep",
        dest="keep",
        choices=_KEEP_CHOICES,
        default=None,
        help="Keep predicate name (array_pred_keep)",
    )
    parser.add_argument(
        "--pred",
        dest="pred",
        choices=_PRED_CHOICES,
        default=None,
        help="Partition predicate name (array_pred_pred)",
    )
    parser.add_argument(
        "-k",
        "--k",
        dest="k",
        type=int,
        default=None,
        help="k parameter (array_k / array_window / scalar_nk)",
    )
    parser.add_argument(
        "-x",
        "--x",
        dest="x",
        type=int,
        default=None,
        help="x parameter (array_x / list_x)",
    )
    parser.add_argument(
        "-n",
        "--n",
        dest="n",
        type=int,
        default=None,
        help="n parameter (scalar_n / scalar_nk / list_n)",
    )
    parser.add_argument(
        "-m",
        "--matrix",
        dest="matrix",
        default=None,
        help="Matrix: rows separated by ';' cells by comma/space",
    )
    parser.add_argument(
        "--lists",
        dest="lists",
        default=None,
        help="Multiple int streams separated by '|'",
    )
    parser.add_argument(
        "--intervals",
        dest="intervals",
        default=None,
        help="Intervals separated by ';' (each lo,hi)",
    )
    parser.add_argument(
        "--intervals-b",
        dest="intervals_b",
        default=None,
        help="Second intervals list (intervals_b kind)",
    )
    parser.add_argument(
        "--new",
        dest="new_interval",
        default=None,
        help="New interval lo,hi (intervals_new kind)",
    )
    parser.add_argument(
        "--cycle-at",
        dest="cycle_at",
        type=int,
        default=None,
        help="Cycle attach index for list_cycle (-1 or omit = acyclic)",
    )
    parser.add_argument(
        "--left",
        dest="left",
        type=int,
        default=None,
        help="Left index (list_lr)",
    )
    parser.add_argument(
        "--right",
        dest="right",
        type=int,
        default=None,
        help="Right index (list_lr)",
    )
    parser.add_argument(
        "-s",
        "--string",
        dest="string",
        default=None,
        help="Single string input (string_only kind)",
    )
    parser.add_argument(
        "--tokens",
        dest="tokens",
        default=None,
        help="Comma-separated string tokens (string_list kind)",
    )
