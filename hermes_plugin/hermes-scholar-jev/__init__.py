"""Thin Hermes Agent plugin wiring scholar-jev skill routing via System-1 Jev."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List

from .scholar_jev import gates


def _home() -> Path:
    return Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes")


def _skill_roots() -> List[Path]:
    home = _home()
    return [
        home / "skills" / "scholar-jev",
        home / "skills",
        Path.home() / ".agents" / "skills",
    ]


def _on_pre_llm_call(user_message: Any = "", **_: Any) -> Any:
    text = user_message if isinstance(user_message, str) else json.dumps(user_message, default=str)[:4000]
    if not text.strip():
        return None
    picked = gates.pick_skill(text, _skill_roots(), top_k=1)
    if picked.get("status") != "ok" or not picked.get("skills"):
        return None
    top = picked["skills"][0]
    if top["name"] not in ("professor-research-mind", "thesis-indonesia", "literature-triage", "devil-reviewer"):
        return None
    return {
        "context": (
            f"[scholar-jev] `{top['name']}` matches this research request (match {top['match']}). "
            "Load it with skill_view before answering."
        )
    }


_SYSTEM_RULE = (
    "For academic research, Indonesian skripsi/thesis, literature review, or claim auditing, "
    "use `professor-research-mind` and verify citations/claims deterministically via `scholar-jev` CLI."
)


def register(ctx: Any) -> None:
    """Register pre_llm_call skill suggestion and concise research system prompt guidance."""
    ctx.register_hook("pre_llm_call", _on_pre_llm_call)
    ctx.register_system_prompt_section("hermes-scholar-jev", _SYSTEM_RULE, max_chars=400)
