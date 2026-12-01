"""The CLI has to work from a clean checkout with no model and no API key."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "interview_panel", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=180,
    )


def test_demo_runs_without_a_model():
    result = run_cli("--demo")
    assert result.returncode == 0, result.stderr
    assert "Interview Panel" in result.stdout
    assert "panel_lead -> screener -> technical -> pressure -> comp -> panel_lead" in result.stdout
    assert "HIRE SIGNAL" in result.stdout


def test_json_output_has_the_trace():
    result = run_cli("--demo", "--json")
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["debrief_author"] == "panel_lead"
    assert len(payload["reports"]) == 6
    assert payload["handoff_path"][0] == "panel_lead"


def test_missing_inputs_are_reported():
    result = run_cli()
    assert result.returncode != 0
    assert "--cv" in result.stderr

