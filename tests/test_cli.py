"""CLI smoke via subprocess: help exits 0."""

from __future__ import annotations

import subprocess
import sys


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", *args],
        capture_output=True,
        text=True,
        check=False,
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
    cid = "cat-madp-b2-width-height-advance-cheaper-side"
    r = _run("algospec.traceviz", "show", cid)
    assert r.returncode == 0
    assert "title:" in r.stdout
    assert cid in r.stdout or "Width-height" in r.stdout or "width" in r.stdout.lower()


def test_traceviz_version():
    r = _run("algospec.traceviz", "--version")
    assert r.returncode == 0
    assert "0.0.1" in r.stdout


def test_drilldeck_version():
    r = _run("algospec.drilldeck", "--version")
    assert r.returncode == 0
    assert "0.0.1" in r.stdout
