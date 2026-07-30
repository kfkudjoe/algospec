"""MVP2 drilldeck assert contract: list · assert markers · compare helpers.

Frozen CLI contract (implementer B tests; A owns drilldeck impl):
  python -m algospec.drilldeck list
  python -m algospec.drilldeck assert <case_id> [flags] -e <expected>

Stdout markers on assert: ASSERT case= · expected · actual · ASSERT PASS|FAIL
Exit: PASS 0 · wrong -e FAIL 1 · missing -e/flags or unknown case → 2
"""

from __future__ import annotations

import subprocess
import sys

import pytest

OPPOSITE = "cat-madp-b2-opposite-ends-predicate-meet"
SORTED_PAIR = "cat-madp-b2-sorted-pair-sum-shrink-bounds"
SAME_DIR = "cat-madp-b2-same-direction-read-write-cursors"
PARTITION = "cat-madp-b2-partition-swap-two-boundary"
WIDTH_HEIGHT = "cat-madp-b2-width-height-advance-cheaper-side"

# Smoke PASS rows (short name · flags · expected string)
_SMOKE_PASS: list[tuple[str, str, list[str], str]] = [
    ("opposite-ends", OPPOSITE, ["-a", "1,2,4,7,11", "-t", "9"], "true"),
    ("sorted-pair", SORTED_PAIR, ["-a", "1,2,4,7,11", "-t", "10"], "9"),
    ("same-direction", SAME_DIR, ["-a", "1,2,3,4,5,6", "--keep", "even"], "3"),
    ("partition", PARTITION, ["-a", "3,1,4,1,5,9,2,6", "--pred", "even"], "3"),
    ("width-height", WIDTH_HEIGHT, ["-H", "1,8,6,2,5,4,8,3,7"], "49"),
]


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


def _assert_markers(stdout: str, case_id: str, *, pass_: bool) -> None:
    """Markers each assert stdout: ASSERT case= · expected · actual · ASSERT PASS|FAIL."""
    assert "ASSERT case=" in stdout, f"missing ASSERT case= in:\n{stdout}"
    assert case_id in stdout or f"ASSERT case={case_id}" in stdout, (
        f"case_id {case_id!r} not reflected in:\n{stdout}"
    )
    assert "expected" in stdout.lower(), f"missing expected marker in:\n{stdout}"
    assert "actual" in stdout.lower(), f"missing actual marker in:\n{stdout}"
    if pass_:
        assert "ASSERT PASS" in stdout, f"missing ASSERT PASS in:\n{stdout}"
        assert "ASSERT FAIL" not in stdout
    else:
        assert "ASSERT FAIL" in stdout, f"missing ASSERT FAIL in:\n{stdout}"


# ---------------------------------------------------------------------------
# Smoke: five pilot assert PASS rows
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case_id,extra,expected",
    [(cid, flags, exp) for _, cid, flags, exp in _SMOKE_PASS],
    ids=[name for name, *_ in _SMOKE_PASS],
)
def test_assert_smoke_pass(case_id: str, extra: list[str], expected: str):
    r = _run(
        "algospec.drilldeck",
        "assert",
        case_id,
        *extra,
        "-e",
        expected,
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 0, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"
    _assert_markers(r.stdout, case_id, pass_=True)


# ---------------------------------------------------------------------------
# Wrong expected → ASSERT FAIL exit 1
# ---------------------------------------------------------------------------


def test_assert_wrong_expected_exit_1_fail():
    r = _run(
        "algospec.drilldeck",
        "assert",
        OPPOSITE,
        "-a",
        "1,2,4,7,11",
        "-t",
        "9",
        "-e",
        "false",
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 1, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"
    _assert_markers(r.stdout, OPPOSITE, pass_=False)


def test_assert_wrong_int_expected_exit_1():
    r = _run(
        "algospec.drilldeck",
        "assert",
        WIDTH_HEIGHT,
        "-H",
        "1,8,6,2,5,4,8,3,7",
        "-e",
        "0",
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 1, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"
    _assert_markers(r.stdout, WIDTH_HEIGHT, pass_=False)


# ---------------------------------------------------------------------------
# Missing -e / missing flags → exit 2, no hang (DEVNULL + timeout)
# ---------------------------------------------------------------------------


def test_assert_missing_expected_exit_2():
    """Missing -e with flags present → exit 2; must not hang on stdin."""
    r = _run(
        "algospec.drilldeck",
        "assert",
        OPPOSITE,
        "-a",
        "1,2,4,7,11",
        "-t",
        "9",
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 2, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"


def test_assert_missing_flags_non_tty_exit_2():
    """Missing required flags · stdin=DEVNULL · timeout 5 → exit 2 no hang."""
    r = _run(
        "algospec.drilldeck",
        "assert",
        OPPOSITE,
        "-e",
        "true",
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 2, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"


def test_assert_missing_flags_and_expected_exit_2():
    r = _run(
        "algospec.drilldeck",
        "assert",
        WIDTH_HEIGHT,
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 2, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"


# ---------------------------------------------------------------------------
# Unknown case → exit 2
# ---------------------------------------------------------------------------


def test_assert_unknown_case_exit_2():
    r = _run(
        "algospec.drilldeck",
        "assert",
        "cat-madp-b2-does-not-exist",
        "-a",
        "1,2,3",
        "-t",
        "0",
        "-e",
        "true",
        stdin=subprocess.DEVNULL,
        timeout=5,
    )
    assert r.returncode == 2, f"stderr={r.stderr!r}\nstdout={r.stdout!r}"


# ---------------------------------------------------------------------------
# compare module unit tests (if importable)
# ---------------------------------------------------------------------------


def test_compare_parse_expected_and_equal():
    """parse none/true/false/int; equal(True, 1) is False (no truthy coercion)."""
    pytest.importorskip("algospec.drilldeck.compare")
    from algospec.drilldeck.compare import canon, equal, parse_expected

    assert parse_expected("none") is None
    assert parse_expected("true") is True
    assert parse_expected("false") is False
    assert parse_expected("9") == 9
    assert parse_expected("0") == 0
    assert parse_expected("-3") == -3
    assert parse_expected("49") == 49

    # Boolean vs int must not be equal under strict drill compare
    assert equal(True, 1) is False
    assert equal(False, 0) is False
    assert equal(True, True) is True
    assert equal(9, 9) is True
    assert equal(None, None) is True
    assert equal(True, False) is False

    # canon: public surface; True and 1 have distinct forms
    assert callable(canon)
    assert canon(True) == "true"
    assert canon(False) == "false"
    assert canon(None) == "none"
    assert canon(9) == "9"
    assert canon(True) != canon(1)

