"""Diagnostics for scholar-jev: backend reachability, Jev probe, skills, and agent hooks."""

from __future__ import annotations

import platform
import sys
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

from . import client

MANAGED_SKILLS = (
    "professor-research-mind",
    "thesis-indonesia",
    "literature-triage",
    "devil-reviewer",
)

ROUTER_START = "<!-- scholar-jev:start -->"


def _agent_status(home: Path) -> Dict[str, Any]:
    targets = {
        "antigravity": (home / ".gemini" / "GEMINI.md", home / ".gemini" / "config" / "skills"),
        "omp": (home / ".omp" / "agent" / "AGENTS.md", home / ".agents" / "skills"),
        "claude": (home / ".claude" / "CLAUDE.md", home / ".claude" / "skills"),
        "codex": (home / ".codex" / "AGENTS.md", home / ".codex" / "skills"),
        "hermes": (None, home / ".hermes" / "skills" / "scholar-jev"),
    }
    report: Dict[str, Any] = {}
    for name, (instr_path, skill_dir) in targets.items():
        present_skills = [s for s in MANAGED_SKILLS if (skill_dir / s / "SKILL.md").exists()]
        hook_active = False
        if instr_path is not None and instr_path.exists():
            try:
                hook_active = ROUTER_START in instr_path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                hook_active = False
        elif name == "hermes":
            hook_active = (home / ".hermes" / "plugins" / "hermes-scholar-jev" / "plugin.yaml").exists()
        report[name] = {
            "installed_skills": present_skills,
            "router_active": hook_active,
        }
    return report


def run_doctor(
    *,
    home: Optional[Path] = None,
    env: Optional[Mapping[str, str]] = None,
    offline: bool = False,
) -> Dict[str, Any]:
    """Inspect environment health and optionally execute a live System-1 noul probe."""
    root = home or Path.home()
    probe_9r = {"running": False, "has_jev": False} if offline else client.probe_9router_models()
    target = client.resolve_backend(env=env, home=root, allow_local_probe=not offline)

    live_probe: Dict[str, Any]
    if offline:
        live_probe = {"skipped": True, "reason": "offline_mode"}
    else:
        resp = client.ask(
            "Verify scholar-jev System-1 readiness.",
            {"ready": {"type": "noul", "instructions": "Is this a valid diagnostic probe?"}},
            target=target,
            timeout=6.0,
        )
        live_probe = {
            "reachable": resp.get("status") == "ok",
            "status": resp.get("status"),
            "latency_ms": resp.get("latency_ms"),
            "model": resp.get("model"),
            "reason": resp.get("reason"),
        }

    launcher = root / ".local" / "bin" / "scholar-jev"
    env_file = root / ".config" / "scholar-jev" / "env"
    agents = _agent_status(root)
    healthy = (offline or bool(live_probe.get("reachable"))) and sys.version_info >= (3, 10)

    return {
        "healthy": healthy,
        "python": platform.python_version(),
        "launcher": {"path": str(launcher), "exists": launcher.exists()},
        "env_file": {"path": str(env_file), "exists": env_file.exists()},
        "backend": {
            "provider": target.provider,
            "url": target.url,
            "model": target.model,
            "source": target.source,
            "has_api_key": bool(target.api_key),
        },
        "nine_router": probe_9r,
        "live_probe": live_probe,
        "agents": agents,
    }
