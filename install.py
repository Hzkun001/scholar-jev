#!/usr/bin/env python3
"""One-command installer for scholar-jev across Antigravity, OMP, Hermes, Claude Code, and Codex."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from scholar_jev import doctor, installer


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Install or manage scholar-jev across AI agent harnesses.")
    p.add_argument("--check", action="store_true", help="Dry-run preview without changing any files.")
    p.add_argument("--with-9router", action="store_true", help="Install/start local 9router via npm if missing.")
    p.add_argument("--copy", action="store_true", help="Copy skills instead of symlinking.")
    p.add_argument("--force", action="store_true", help="Overwrite unmanaged conflicting skill dirs or launcher.")
    p.add_argument(
        "--agents",
        nargs="+",
        choices=("antigravity", "omp", "claude", "codex", "hermes"),
        help="Explicit list of target agents (default: auto-detect).",
    )
    p.add_argument("--uninstall", action="store_true", help="Remove scholar-jev managed files and router blocks.")
    p.add_argument("--offline", action="store_true", help="Skip live network probe in post-install doctor check.")
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.uninstall:
        res = installer.uninstall_all(dry_run=args.check)
        print(json.dumps(res, indent=2))
        return 0

    res = installer.install_all(
        agents=args.agents,
        with_9router=args.with_9router,
        copy_skills=args.copy,
        force=args.force,
        dry_run=args.check,
        skip_network_bootstrap=args.offline,
    )
    if not args.check:
        res["doctor"] = doctor.run_doctor(offline=args.offline)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
