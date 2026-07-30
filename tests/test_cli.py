"""CLI smoke via subprocess: help exits 0; MVP1 trace markers."""

from __future__ import annotations

import subprocess
import sys

import pytest

OPPOSITE = "cat-madp-b2-opposite-ends-predicate-meet"
SORTED_PAIR = "cat-madp-b2-sorted-pair-sum-shrink-bounds"
SAME_DIR = "cat-madp-b2-same-direction-read-write-cursors"
PARTITION = "cat-madp-b2-partition-swap-two-boundary"
WIDTH_HEIGHT = "cat-madp-b2-width-height-advance-cheaper-side"


def _run(
    *args: str,
    stdin: int | None = None,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", *args],
        capture_output=True,
        text=True,
        check=False,
        stdin=stdin,
        timeout=timeout,
    )


def test_traceviz_help_exit_0():
    r = _run("algospec.traceviz", "--help")
    assert r.returncode == 0
    assert "traceviz" in r.stdout.lower() or "list" in r.stdout.lower()


def test_drilldeck_help_exit_0():
    r = _run("algospec.drilldeck", "--help")
    assert r.returncode == 0
    assert "drilldeck" in r.stdout.lower() or "mvp" in r.stdout.lower()


def test_traceviz_list_contains_pilot():
    r = _run("algospec.traceviz", "list")
    assert r.returncode == 0
    assert "cat-madp-b2-" in r.stdout


def test_traceviz_show_width_height():
    cid = WIDTH_HEIGHT
    r = _run("algospec.traceviz", "show", cid)
    assert r.returncode == 0
    assert "title:" in r.stdout
    assert cid in r.stdout or "Width-height" in r.stdout or "width" in r.stdout.lower()


def test_traceviz_version():
    r = _run("algospec.traceviz", "--version")
    assert r.returncode == 0
    assert "0.5.0" in r.stdout


def test_drilldeck_version():
    r = _run("algospec.drilldeck", "--version")
    assert r.returncode == 0
    assert "0.5.0" in r.stdout


def test_drilldeck_list_contains_pilot():
    r = _run("algospec.drilldeck", "list")
    assert r.returncode == 0
    assert "cat-madp-b2-" in r.stdout


def test_trace_pair_sum_markers():
    """Smoke opposite-ends pair sum: markers TRACE case= · result · TRACE end."""
    r = _run(
        "algospec.traceviz",
        "trace",
        OPPOSITE,
        "-a",
        "1,2,4,7,11",
        "-t",
        "9",
    )
    assert r.returncode == 0, r.stderr
    assert "TRACE case=" in r.stdout
    assert "result" in r.stdout
    assert "TRACE end" in r.stdout


def test_trace_container_markers():
    """Width-height container via -H; result 49."""
    r = _run(
        "algospec.traceviz",
        "trace",
        WIDTH_HEIGHT,
        "-H",
        "1,8,6,2,5,4,8,3,7",
    )
    assert r.returncode == 0, r.stderr
    assert "TRACE case=" in r.stdout
    assert "result 49" in r.stdout
    assert "TRACE end" in r.stdout


def test_trace_default_case_id():
    """trace without case_id defaults to opposite-ends."""
    r = _run(
        "algospec.traceviz",
        "trace",
        "-a",
        "1,2,4,7,11",
        "-t",
        "9",
    )
    assert r.returncode == 0, r.stderr
    assert f"TRACE case={OPPOSITE}" in r.stdout
    assert "TRACE end" in r.stdout


def test_trace_missing_flags_non_tty_exit_2():
    """Non-TTY missing -a must exit 2 without hanging on input()."""
    r = _run(
        "algospec.traceviz",
        "trace",
        OPPOSITE,
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 2
    assert "missing" in r.stderr.lower() or "required" in r.stderr.lower()


@pytest.mark.parametrize(
    "case_id,extra",
    [
        (OPPOSITE, ["-a", "1,2,4,7,11", "-t", "9"]),
        (SORTED_PAIR, ["-a", "1,2,4,7,11", "-t", "10"]),
        (SAME_DIR, ["-a", "1,2,3,4,5,6", "--keep", "even"]),
        (PARTITION, ["-a", "3,1,4,1,5,9,2,6", "--pred", "even"]),
        (WIDTH_HEIGHT, ["-H", "1,8,6,2,5,4,8,3,7"]),
    ],
    ids=[
        "opposite-ends",
        "sorted-pair",
        "same-direction",
        "partition",
        "width-height",
    ],
)
def test_trace_all_five_fixed_flags(case_id: str, extra: list[str]):
    r = _run("algospec.traceviz", "trace", case_id, *extra)
    assert r.returncode == 0, r.stderr
    assert f"TRACE case={case_id}" in r.stdout
    assert "result" in r.stdout
    assert "TRACE end" in r.stdout
