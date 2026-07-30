"""drilldeck CLI stub (MVP0).

Drills arrive MVP2. --help and --version only for now.
"""

from __future__ import annotations

import argparse
import sys

from algospec import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="drilldeck",
        description="algospec drill deck — MVP0 stub (drills arrive MVP2).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"drilldeck {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    # No subcommands yet — print stub note when invoked with no action flags
    # (argparse --help/--version exit before reaching here).
    print("drilldeck: MVP0 stub — drills arrive MVP2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
