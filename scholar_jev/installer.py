"""Idempotent cross-agent installer and uninstaller for scholar-jev."""

from __future__ import annotations

import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

from . import bootstrap_9router

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_SRC = REPO_ROOT / "skills"
HERMES_PLUGIN_SRC = REPO_ROOT / "hermes_plugin" / "hermes-scholar-jev"

OWNED_MARKER = "# managed by scholar-jev"
SKILL_MARKER_FILE = ".scholar-jev-managed"
ROUTER_START = "<!-- scholar-jev:start -->"
ROUTER_END = "<!-- scholar-jev:end -->"
_ROUTER_BLOCK_RE = re.compile(
    re.escape(ROUTER_START) + r".*?" + re.escape(ROUTER_END) + r"\n?",
    re.DOTALL,
)

ROUTER_BLOCK = f"""{ROUTER_START}
# Scholar-Jev Research & Critical Reasoning Router

- For journal/article research, thesis/skripsi writing, literature reviews, hypothesis design, method selection, or argument/claim audits (including Indonesian prompts: penelitian, jurnal, skripsi, tesis, tinjauan pustaka, validasi klaim), ALWAYS load `~/.agents/skills/professor-research-mind/SKILL.md` first.
- Escalate as needed to `thesis-indonesia` (Bab 1–5 skripsi/tesis), `literature-triage` (search/screening), or `devil-reviewer` (adversarial audit).
- Before finalizing claims or manuscripts, run deterministic checks via `scholar-jev validate-citations`, `scholar-jev validate-claims`, or `scholar-jev validate-thesis` when artifacts exist.
- Anti-hallucination & anti-sycophancy gate: separate **Evidence**, **Inference**, and **Speculation**; Steel-Man counter-arguments before agreeing; flag unverified citations or metrics as `[BELUM TERVERIFIKASI]`.
{ROUTER_END}
"""


def _detect_agents(home: Path, requested: Optional[Sequence[str]]) -> List[str]:
    supported = ("antigravity", "omp", "claude", "codex", "hermes")
    if requested:
        return [a for a in requested if a in supported]
    detected = []
    if (home / ".gemini").exists():
        detected.append("antigravity")
    if (home / ".omp").exists():
        detected.append("omp")
    if (home / ".claude").exists():
        detected.append("claude")
    if (home / ".codex").exists():
        detected.append("codex")
    if (home / ".hermes").exists():
        detected.append("hermes")
    return detected or ["antigravity"]


def _skill_names() -> List[str]:
    if not SKILLS_SRC.is_dir():
        return []
    return sorted(p.name for p in SKILLS_SRC.iterdir() if (p / "SKILL.md").is_file())


def _backup_file(path: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(f"{path.name}.bak-scholar-jev-{stamp}")
    shutil.copy2(path, backup)
    return backup


def _upsert_router_block(path: Path, *, dry_run: bool) -> str:
    if path.exists():
        original = path.read_text(encoding="utf-8", errors="replace")
    else:
        original = ""

    if ROUTER_START in original and ROUTER_END in original:
        updated = _ROUTER_BLOCK_RE.sub(ROUTER_BLOCK, original, count=1)
    else:
        sep = "\n\n" if original and not original.endswith("\n\n") else ("\n" if original and not original.endswith("\n") else "")
        updated = original + sep + ROUTER_BLOCK

    if updated == original:
        return "unchanged"
    if dry_run:
        return "would_update"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        _backup_file(path)
    path.write_text(updated, encoding="utf-8")
    return "updated"


def _remove_router_block(path: Path, *, dry_run: bool) -> str:
    if not path.exists():
        return "absent"
    original = path.read_text(encoding="utf-8", errors="replace")
    if ROUTER_START not in original:
        return "absent"
    updated = _ROUTER_BLOCK_RE.sub("", original).rstrip() + ("\n" if original.strip() else "")
    if updated.strip() == "":
        updated = ""
    if dry_run:
        return "would_remove"
    _backup_file(path)
    path.write_text(updated, encoding="utf-8")
    return "removed"


def _install_launcher(home: Path, *, dry_run: bool, force: bool) -> Dict[str, str]:
    launcher = home / ".local" / "bin" / "scholar-jev"
    script = (
        "#!/usr/bin/env sh\n"
        f"{OWNED_MARKER}\n"
        f'REPO="{REPO_ROOT}"\n'
        'if [ -f "$HOME/.config/scholar-jev/env" ]; then\n'
        '  set -a\n'
        '  . "$HOME/.config/scholar-jev/env"\n'
        '  set +a\n'
        "fi\n"
        f'PYTHONPATH="$REPO${{PYTHONPATH:+:$PYTHONPATH}}" exec "{sys.executable}" -m scholar_jev "$@"\n'
    )
    if launcher.exists() and not launcher.is_symlink():
        existing = launcher.read_text(encoding="utf-8", errors="replace")
        if OWNED_MARKER not in existing and not force:
            return {"path": str(launcher), "status": "skipped_foreign_file"}
        if existing == script:
            return {"path": str(launcher), "status": "unchanged"}
    if dry_run:
        return {"path": str(launcher), "status": "would_write"}
    launcher.parent.mkdir(parents=True, exist_ok=True)
    if launcher.is_symlink():
        launcher.unlink()
    launcher.write_text(script, encoding="utf-8")
    os.chmod(launcher, 0o755)
    return {"path": str(launcher), "status": "installed"}


def _remove_launcher(home: Path, *, dry_run: bool) -> str:
    launcher = home / ".local" / "bin" / "scholar-jev"
    if not launcher.exists() and not launcher.is_symlink():
        return "absent"
    if launcher.is_file() and not launcher.is_symlink():
        if OWNED_MARKER not in launcher.read_text(encoding="utf-8", errors="replace"):
            return "kept_foreign_file"
    if dry_run:
        return "would_remove"
    launcher.unlink()
    return "removed"


def _sync_skill_dir(src: Path, dst: Path, *, copy: bool, force: bool, dry_run: bool) -> str:
    if dst.is_symlink():
        if dst.resolve() == src.resolve():
            return "unchanged"
        if dry_run:
            return "would_relink"
        dst.unlink()
    elif dst.is_dir():
        managed = (dst / SKILL_MARKER_FILE).exists()
        if not managed and not force:
            return "skipped_existing_unmanaged"
        if dry_run:
            return "would_update"
        shutil.rmtree(dst)

    if dry_run:
        return "would_copy" if copy else "would_link"

    dst.parent.mkdir(parents=True, exist_ok=True)
    if copy:
        shutil.copytree(src, dst)
        (dst / SKILL_MARKER_FILE).write_text("scholar-jev\n", encoding="utf-8")
        return "copied"
    try:
        dst.symlink_to(src)
        return "linked"
    except OSError:
        shutil.copytree(src, dst)
        (dst / SKILL_MARKER_FILE).write_text("scholar-jev\n", encoding="utf-8")
        return "copied_fallback"


def _remove_skill_dir(dst: Path, *, dry_run: bool) -> str:
    if dst.is_symlink():
        if dry_run:
            return "would_unlink"
        dst.unlink()
        return "unlinked"
    if dst.is_dir() and (dst / SKILL_MARKER_FILE).exists():
        if dry_run:
            return "would_remove"
        shutil.rmtree(dst)
        return "removed"
    return "absent_or_unmanaged"


def _install_hermes_plugin(home: Path, *, dry_run: bool) -> str:
    dst = home / ".hermes" / "plugins" / "hermes-scholar-jev"
    if dry_run:
        return "would_install"
    if dst.exists():
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(HERMES_PLUGIN_SRC, dst)
    # Copy scholar_jev package inside plugin so Hermes can import it standalone.
    pkg_dst = dst / "scholar_jev"
    shutil.copytree(REPO_ROOT / "scholar_jev", pkg_dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return "installed"


def install_all(
    *,
    home: Optional[Path] = None,
    agents: Optional[Sequence[str]] = None,
    with_9router: bool = False,
    copy_skills: bool = False,
    force: bool = False,
    dry_run: bool = False,
    skip_network_bootstrap: bool = False,
) -> Dict[str, Any]:
    """Install scholar-jev CLI, skills, router blocks, Hermes plugin, and Jev config."""
    root = home or Path.home()
    selected = _detect_agents(root, agents)
    skills = _skill_names()

    canonical_root = root / ".agents" / "skills"
    skill_results: Dict[str, Dict[str, str]] = {"canonical": {}}
    for sk in skills:
        # Canonical store always gets a real copy tagged with SKILL_MARKER_FILE.
        skill_results["canonical"][sk] = _sync_skill_dir(
            SKILLS_SRC / sk,
            canonical_root / sk,
            copy=True,
            force=force,
            dry_run=dry_run,
        )

    agent_skill_dirs = {
        "antigravity": root / ".gemini" / "config" / "skills",
        "claude": root / ".claude" / "skills",
        "codex": root / ".codex" / "skills",
        "hermes": root / ".hermes" / "skills" / "scholar-jev",
    }
    for agent in selected:
        tdir = agent_skill_dirs.get(agent)
        if not tdir:
            continue
        skill_results[agent] = {}
        for sk in skills:
            src = (SKILLS_SRC / sk) if dry_run or copy_skills else (canonical_root / sk)
            skill_results[agent][sk] = _sync_skill_dir(
                src,
                tdir / sk,
                copy=copy_skills,
                force=force,
                dry_run=dry_run,
            )

    instruction_files = {
        "antigravity": root / ".gemini" / "GEMINI.md",
        "omp": root / ".omp" / "agent" / "AGENTS.md",
        "claude": root / ".claude" / "CLAUDE.md",
        "codex": root / ".codex" / "AGENTS.md",
    }
    instruction_results: Dict[str, str] = {}
    for agent in selected:
        ipath = instruction_files.get(agent)
        if ipath is not None:
            instruction_results[agent] = _upsert_router_block(ipath, dry_run=dry_run)

    hermes_plugin_status = "skipped"
    if "hermes" in selected and HERMES_PLUGIN_SRC.is_dir():
        hermes_plugin_status = _install_hermes_plugin(root, dry_run=dry_run)

    launcher_status = _install_launcher(root, dry_run=dry_run, force=force)

    if skip_network_bootstrap:
        jev_setup: Dict[str, Any] = {"ok": True, "mode": "skipped"}
    else:
        jev_setup = bootstrap_9router.ensure_9router(
            home=root,
            install_if_missing=with_9router,
            start_if_stopped=with_9router,
            dry_run=dry_run,
        )

    return {
        "mode": "check" if dry_run else "install",
        "repo": str(REPO_ROOT),
        "agents": selected,
        "launcher": launcher_status,
        "skills": skill_results,
        "instructions": instruction_results,
        "hermes_plugin": hermes_plugin_status,
        "jev_setup": jev_setup,
    }


def uninstall_all(*, home: Optional[Path] = None, dry_run: bool = False) -> Dict[str, Any]:
    """Cleanly remove scholar-jev launcher, managed skills, Hermes plugin, and router blocks."""
    root = home or Path.home()
    skills = _skill_names()

    removed_skills: Dict[str, Dict[str, str]] = {}
    roots = {
        "canonical": root / ".agents" / "skills",
        "antigravity": root / ".gemini" / "config" / "skills",
        "claude": root / ".claude" / "skills",
        "codex": root / ".codex" / "skills",
        "hermes": root / ".hermes" / "skills" / "scholar-jev",
    }
    for label, sdir in roots.items():
        removed_skills[label] = {sk: _remove_skill_dir(sdir / sk, dry_run=dry_run) for sk in skills}

    instruction_files = {
        "antigravity": root / ".gemini" / "GEMINI.md",
        "omp": root / ".omp" / "agent" / "AGENTS.md",
        "claude": root / ".claude" / "CLAUDE.md",
        "codex": root / ".codex" / "AGENTS.md",
    }
    removed_blocks = {k: _remove_router_block(p, dry_run=dry_run) for k, p in instruction_files.items()}

    plugin_dir = root / ".hermes" / "plugins" / "hermes-scholar-jev"
    plugin_status = "absent"
    if plugin_dir.exists():
        plugin_status = "would_remove" if dry_run else "removed"
        if not dry_run:
            shutil.rmtree(plugin_dir)

    launcher_status = _remove_launcher(root, dry_run=dry_run)
    return {
        "mode": "check_uninstall" if dry_run else "uninstall",
        "launcher": launcher_status,
        "skills": removed_skills,
        "instructions": removed_blocks,
        "hermes_plugin": plugin_status,
    }
