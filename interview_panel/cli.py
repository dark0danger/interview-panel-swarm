"""Command line entry point: run one panel over a CV and a job description."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import List, Optional

from interview_panel.graph import run_panel
from interview_panel.prompts import ENTRY_AGENT, TITLES

PROVIDER_NOTE = {
    "scripted": "deterministic replay of the bundled panel, no model",
    "ollama": "local model through Ollama",
    "openai": "OpenAI-compatible endpoint",
    "groq": "Groq",
    "compatible": "OpenAI-compatible endpoint",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="interview-panel",
        description="Run a five-agent interview panel as a swarm: specialists hand the "
        "interview to each other and the Panel Lead writes the debrief.",
    )
    parser.add_argument("--cv", type=pathlib.Path, help="Path to the candidate CV (text).")
    parser.add_argument("--jd", type=pathlib.Path, help="Path to the job description (text).")
    parser.add_argument(
        "--provider",
        default=None,
        choices=["ollama", "openai", "groq", "compatible", "scripted"],
        help="Model provider. Defaults to $PANEL_PROVIDER or ollama.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the bundled example packet with the scripted provider (no model needed).",
    )
    parser.add_argument("--trace", action="store_true", help="Print every panel member's report.")
    parser.add_argument("--json", action="store_true", help="Print the run as JSON.")
    parser.add_argument("--out", type=pathlib.Path, help="Write the debrief to this file.")
    parser.add_argument("--recursion-limit", type=int, default=80, help="LangGraph recursion limit.")
    return parser


def read_text(path: pathlib.Path, label: str) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"Could not read the {label} at {path}: {exc}") from exc


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    provider = args.provider
    cv_path, jd_path = args.cv, args.jd
    if args.demo:
        root = pathlib.Path(__file__).resolve().parent.parent
        cv_path = cv_path or root / "examples" / "cv_amira.txt"
        jd_path = jd_path or root / "examples" / "jd_senior_backend.txt"
        provider = provider or "scripted"
    if cv_path is None or jd_path is None:
        raise SystemExit("Pass --cv and --jd, or use --demo for the bundled packet.")

    cv_text = read_text(cv_path, "CV")
    jd_text = read_text(jd_path, "job description")

    result = run_panel(
        cv_text,
        jd_text,
        provider=provider,
        recursion_limit=args.recursion_limit,
    )
    path = result["handoff_path"]
    debrief = result["debrief"]

    if args.json:
        payload = {
            "provider": provider or "default",
            "handoff_path": path,
            "reports": result["reports"],
            "debrief": debrief,
            "debrief_author": result["debrief_author"],
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        effective = (provider or "ollama").lower()
        print("Interview Panel - 5-agent swarm")
        print(f"provider: {effective} ({PROVIDER_NOTE.get(effective, 'model provider')})")
        print(f"packet:   {cv_path} + {jd_path}")
        print()
        print("handoffs: " + " -> ".join(path))
        print()
        if args.trace:
            for index, report in enumerate(result["reports"], start=1):
                title = TITLES.get(report["agent"], report["agent"])
                print(f"[{index}] {title} ({report['agent']})")
                print(report["content"])
                print()
        author = result["debrief_author"] or "unknown"
        print(f"DEBRIEF ({TITLES.get(author, author)})")
        print(debrief)

    if not debrief.strip():
        print("The panel ended without a debrief.", file=sys.stderr)
        return 2
    if result["debrief_author"] != ENTRY_AGENT:
        print(
            f"Warning: the panel was closed by {result['debrief_author']}, not the Panel Lead.",
            file=sys.stderr,
        )
    if args.out:
        args.out.write_text(debrief + "\n", encoding="utf-8")
        print(f"\nDebrief written to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

