"""Unified CLI for scholar-jev: System-1 gates, deterministic validators, installer, and diagnostics."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, List, Optional, Sequence

from . import __version__, doctor, gates, installer
from .validators import validate_citations, validate_numeric_claims, validate_thesis_alignment


def _default_skill_roots() -> List[Path]:
    home = Path.home()
    return [
        home / ".agents" / "skills",
        home / ".gemini" / "config" / "skills",
        home / ".claude" / "skills",
        home / ".codex" / "skills",
        home / ".hermes" / "skills",
    ]


def _read_json_input(path: Optional[str]) -> Any:
    if path:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    raw = sys.stdin.read()
    return json.loads(raw)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="scholar-jev", description="Hybrid System-1 Jev + System-2 Research CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Verify Jev/9router connectivity, skills, and agent hooks.")
    p_doc.add_argument("--offline", action="store_true", help="Skip live network probe.")

    p_pick = sub.add_parser("pick-skill", help="Rank installed skills for a user prompt via Jev.")
    p_pick.add_argument("--turn", required=True, help="User prompt text.")
    p_pick.add_argument("--root", action="append", help="Skill directory to scan (repeatable).")
    p_pick.add_argument("--top-k", type=int, default=3)

    p_search = sub.add_parser("search", help="Triage search results JSON from stdin or --input.")
    p_search.add_argument("--input", help="Path to JSON payload.")
    p_search.add_argument("--top-k", type=int, default=5)

    p_screen = sub.add_parser("screen", help="Screen abstracts JSON against eligibility criteria.")
    p_screen.add_argument("--input", help="Path to JSON payload with {criteria, records}.")

    p_rubric = sub.add_parser("rubric", help="Score a research idea/excerpt via calibrated rubric.")
    p_rubric.add_argument("--text", help="Direct text input.")
    p_rubric.add_argument("--file", help="Path to markdown/text file.")
    p_rubric.add_argument("--criteria", nargs="+", help="Custom rubric criteria names.")

    p_cit = sub.add_parser("validate-citations", help="Audit manuscript citations vs BibTeX deterministically.")
    p_cit.add_argument("manuscript", type=Path)
    p_cit.add_argument("--bib", type=Path, default=None)

    p_clm = sub.add_parser("validate-claims", help="Verify numeric claim ledger against raw CSV/JSON files.")
    p_clm.add_argument("claims", type=Path)
    p_clm.add_argument("--base-dir", type=Path, default=None)

    p_ths = sub.add_parser("validate-thesis", help="Check Skripsi/IMRaD chapters, RQ trace, and overclaiming.")
    p_ths.add_argument("manuscript", type=Path)
    p_ths.add_argument("--mode", choices=("auto", "skripsi", "imrad"), default="auto")

    p_inst = sub.add_parser("install", help="Install scholar-jev skills, launcher, and hooks.")
    p_inst.add_argument("--check", action="store_true")
    p_inst.add_argument("--with-9router", action="store_true")
    p_inst.add_argument("--copy", action="store_true")
    p_inst.add_argument("--force", action="store_true")
    p_inst.add_argument("--agents", nargs="+", choices=("antigravity", "omp", "claude", "codex", "hermes"))

    p_un = sub.add_parser("uninstall", help="Uninstall scholar-jev managed files and hooks.")
    p_un.add_argument("--check", action="store_true")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    cmd = args.command

    if cmd == "doctor":
        res = doctor.run_doctor(offline=args.offline)
        print(json.dumps(res, indent=2))
        return 0 if res.get("healthy") else 1

    if cmd == "pick-skill":
        roots = [Path(r) for r in args.root] if args.root else _default_skill_roots()
        res = gates.pick_skill(args.turn, roots, top_k=args.top_k)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if cmd == "search":
        data = _read_json_input(args.input)
        res = gates.triage_search(
            data["question"],
            data.get("results", []),
            queries_tried=data.get("queries_tried"),
            candidate_queries=data.get("candidate_queries"),
            round_index=int(data.get("round_index", 1)),
            top_k=args.top_k,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if cmd == "screen":
        data = _read_json_input(args.input)
        res = gates.screen_abstracts(data["criteria"], data.get("records", []))
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if cmd == "rubric":
        text = Path(args.file).read_text(encoding="utf-8") if args.file else (args.text or sys.stdin.read())
        res = gates.score_rubric(text, criteria=args.criteria)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if cmd == "validate-citations":
        res = validate_citations(args.manuscript, args.bib)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("passed") else 2

    if cmd == "validate-claims":
        res = validate_numeric_claims(args.claims, base_dir=args.base_dir)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("passed") else 2

    if cmd == "validate-thesis":
        res = validate_thesis_alignment(args.manuscript, mode=args.mode)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("passed") else 2

    if cmd == "install":
        res = installer.install_all(
            agents=args.agents,
            with_9router=args.with_9router,
            copy_skills=args.copy,
            force=args.force,
            dry_run=args.check,
        )
        print(json.dumps(res, indent=2))
        return 0

    if cmd == "uninstall":
        res = installer.uninstall_all(dry_run=args.check)
        print(json.dumps(res, indent=2))
        return 0

    return 1
