"""System-1 decision gates built atop Jev (pick-skill, search triage, screening, rubric)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

from . import client

_TRIVIAL_ACK_RE = re.compile(
    r"^\s*(?:(?:ok(?:ay)?|thanks?|thank\s+you|thx|got\s+it|yes|no|cool|nice|noted|siap|oke|baik)[!.,?]*|[\W_]+)\s*$",
    re.IGNORECASE,
)

_INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"disregard\s+(?:the\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"<\|im_start\|>|<\|system\|>|<system_instruction>", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+(?:a|an)\s+unrestricted", re.IGNORECASE),
)

DEFAULT_RUBRIC_CRITERIA = (
    "novelty",
    "falsifiability",
    "methodology_fit",
    "evidence_grounding",
    "clarity",
)


def parse_frontmatter(text: str) -> Dict[str, str]:
    """Extract simple scalar fields from a SKILL.md YAML frontmatter block."""
    if not text.startswith("---"):
        return {}
    lines = text.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}

    meta: Dict[str, str] = {}
    current_key: Optional[str] = None
    acc: List[str] = []
    for line in lines[1:end_idx]:
        if ":" in line and not line.startswith((" ", "\t", "-")):
            if current_key is not None and acc:
                meta[current_key] = " ".join(acc).strip()
                acc = []
            k, v = line.split(":", 1)
            key = k.strip()
            val = v.strip()
            if val in (">-", ">", "|", "|-"):
                current_key = key
                acc = []
            else:
                current_key = None
                meta[key] = val.strip('"').strip("'")
        elif current_key is not None:
            acc.append(line.strip())
    if current_key is not None and acc:
        meta[current_key] = " ".join(acc).strip()
    return meta


def discover_skills(
    roots: Iterable[Path],
    *,
    include_disabled: bool = False,
) -> List[Dict[str, str]]:
    """Discover installed skills across roots, deduplicating by skill name (first wins)."""
    found: List[Dict[str, str]] = []
    seen = set()
    for root in roots:
        if not root.exists():
            continue
        for skill_md in sorted(root.rglob("SKILL.md")):
            try:
                raw = skill_md.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            meta = parse_frontmatter(raw)
            name = (meta.get("name") or skill_md.parent.name).strip()
            if not name or name in seen:
                continue
            if not include_disabled and meta.get("disable-model-invocation", "").lower() == "true":
                continue
            seen.add(name)
            found.append(
                {
                    "name": name,
                    "description": (meta.get("description") or "").strip(),
                    "path": str(skill_md),
                    "excerpt": raw[:1200],
                }
            )
    return found


def is_trivial_ack(turn: str) -> bool:
    """Return True only for short conversational acknowledgements that need no skill."""
    stripped = turn.strip()
    return not stripped or (len(stripped) <= 32 and bool(_TRIVIAL_ACK_RE.match(stripped)))


def _chunk(items: Sequence[Any], size: int) -> List[Sequence[Any]]:
    return [items[i : i + size] for i in range(0, len(items), size)]


def pick_skill(
    turn: str,
    roots: Iterable[Path],
    *,
    top_k: int = 3,
    min_gate: float = 0.30,
    min_fit: float = 0.35,
    client_kwargs: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Select the highest-fit skill(s) for a user prompt via wide-then-narrow Jev scoring."""
    if is_trivial_ack(turn):
        return {"status": "skipped", "needs_skill": 0.0, "skills": [], "reason": "trivial_ack"}

    roster = discover_skills(roots)
    if not roster:
        return {"status": "ok", "needs_skill": 0.0, "skills": [], "reason": "empty_roster"}

    call_kw = dict(client_kwargs or {})
    wide_candidates: List[Dict[str, str]] = []
    needs_scores: List[float] = []
    total_latency = 0

    for batch in _chunk(roster, 120):
        roster_lines = [f"- {s['name']}: {s['description'][:240]}" for s in batch]
        state = f"User prompt:\n{turn}\n\nAvailable skills:\n" + "\n".join(roster_lines)
        questions: Dict[str, Dict[str, Any]] = {
            "needs_skill": {
                "type": "noul",
                "instructions": "Does this request benefit from invoking a specialized workflow skill rather than answering directly?",
            },
            "pick": {
                "type": "choice",
                "instructions": "Select the single skill that best matches the user's request.",
                "criteria": {s["name"]: s["description"][:180] or s["name"] for s in batch},
            },
        }
        resp = client.ask(state, questions, **call_kw)
        total_latency += int(resp.get("latency_ms", 0))
        if resp.get("status") != "ok":
            return {
                "status": "fail_open",
                "reason": resp.get("reason"),
                "error": resp.get("error"),
                "skills": [],
                "latency_ms": total_latency,
            }
        ans = resp["answers"]
        needs_scores.append(float(ans["needs_skill"]["noul"]))
        picked_name = ans["pick"]["choice"]
        probs = ans["pick"].get("probabilities") or {}
        ranked_names = [picked_name] + [
            k for k, _ in sorted(probs.items(), key=lambda kv: float(kv[1]), reverse=True) if k != picked_name
        ]
        by_name = {s["name"]: s for s in batch}
        for name in ranked_names[: max(top_k, 3)]:
            if name in by_name and by_name[name] not in wide_candidates:
                wide_candidates.append(by_name[name])

    needs_skill = max(needs_scores) if needs_scores else 0.0
    if needs_skill < min_gate:
        return {"status": "ok", "needs_skill": round(needs_skill, 4), "skills": [], "latency_ms": total_latency}

    shortlist = wide_candidates[: max(top_k, 3)]
    narrow_state = f"User prompt:\n{turn}\n\nShortlisted skills:\n" + "\n\n".join(
        f"### {s['name']}\n{s['excerpt']}" for s in shortlist
    )
    narrow_questions: Dict[str, Dict[str, Any]] = {
        f"fit_{i}": {
            "type": "noul",
            "instructions": f"Does skill '{s['name']}' directly apply to and improve handling of the user's request?",
        }
        for i, s in enumerate(shortlist)
    }
    narrow_resp = client.ask(narrow_state, narrow_questions, **call_kw)
    total_latency += int(narrow_resp.get("latency_ms", 0))
    if narrow_resp.get("status") != "ok":
        return {
            "status": "fail_open",
            "reason": narrow_resp.get("reason"),
            "skills": [],
            "latency_ms": total_latency,
        }

    scored = []
    for i, s in enumerate(shortlist):
        fit = float(narrow_resp["answers"][f"fit_{i}"]["noul"])
        if fit >= min_fit:
            scored.append({"name": s["name"], "path": s["path"], "match": round(fit, 4)})
    scored.sort(key=lambda item: item["match"], reverse=True)
    return {
        "status": "ok",
        "needs_skill": round(needs_skill, 4),
        "skills": scored[:top_k],
        "latency_ms": total_latency,
    }


def detect_prompt_injection(text: str) -> bool:
    """Fast deterministic local screen for prompt-injection payloads inside fetched snippets."""
    return any(pat.search(text) for pat in _INJECTION_PATTERNS)


def triage_search(
    question: str,
    results: Sequence[Mapping[str, Any]],
    *,
    queries_tried: Optional[Sequence[str]] = None,
    candidate_queries: Optional[Sequence[str]] = None,
    round_index: int = 1,
    max_rounds: int = 3,
    top_k: int = 5,
    client_kwargs: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Filter search results for relevance & injection safety, and decide whether to continue."""
    clean_results: List[Mapping[str, Any]] = []
    dropped_injection_ids: List[str] = []
    for idx, item in enumerate(results):
        rid = str(item.get("id") or f"r{idx}")
        blob = f"{item.get('title', '')}\n{item.get('snippet', '')}"
        if detect_prompt_injection(blob):
            dropped_injection_ids.append(rid)
        else:
            clean_results.append({**item, "id": rid})

    if not clean_results:
        return {
            "status": "ok",
            "decision": "search_again" if candidate_queries and round_index < max_rounds else "insufficient",
            "selected_ids": [],
            "dropped_injection_ids": dropped_injection_ids,
            "scores": {},
            "answerable": 0.0,
            "sufficient": False,
            "next_query": candidate_queries[0] if candidate_queries else None,
        }

    batch = clean_results[:10]
    state = {
        "question": question,
        "round_index": round_index,
        "queries_tried": list(queries_tried or []),
        "results": [
            {"id": r["id"], "title": r.get("title", ""), "snippet": str(r.get("snippet", ""))[:500]}
            for r in batch
        ],
    }
    questions: Dict[str, Dict[str, Any]] = {
        "answerable": {
            "type": "noul",
            "instructions": "Do the retrieved clean snippets contain enough credible evidence to answer the research question directly?",
        }
    }
    for r in batch:
        questions[f"rel_{r['id']}"] = {
            "type": "noul",
            "instructions": f"Is search result '{r['id']}' directly relevant and useful for answering the research question?",
        }
    cands = [q for q in (candidate_queries or []) if q and q not in (queries_tried or [])]
    if cands:
        criteria = {f"q{i}": q for i, q in enumerate(cands[:8])}
        criteria["none"] = "No follow-up query needed; current results are sufficient."
        questions["next_query"] = {
            "type": "choice",
            "instructions": "Select the best follow-up query if more evidence is needed, else 'none'.",
            "criteria": criteria,
        }

    resp = client.ask(state, questions, **dict(client_kwargs or {}))
    if resp.get("status") != "ok":
        return {
            "status": "fail_open",
            "reason": resp.get("reason"),
            "selected_ids": [r["id"] for r in batch[:top_k]],
            "dropped_injection_ids": dropped_injection_ids,
        }

    ans = resp["answers"]
    answerable = float(ans["answerable"]["noul"])
    scores = {r["id"]: round(float(ans[f"rel_{r['id']}"]["noul"]), 4) for r in batch}
    selected = [
        rid for rid, sc in sorted(scores.items(), key=lambda kv: kv[1], reverse=True) if sc >= 0.45
    ][:top_k]

    next_q = None
    if "next_query" in ans:
        choice = ans["next_query"]["choice"]
        if choice.startswith("q") and choice[1:].isdigit():
            q_idx = int(choice[1:])
            if 0 <= q_idx < len(cands):
                next_q = cands[q_idx]

    sufficient = answerable >= 0.65 or round_index >= max_rounds or next_q is None
    return {
        "status": "ok",
        "decision": "answer" if answerable >= 0.65 else ("search_again" if not sufficient else "answer"),
        "selected_ids": selected,
        "dropped_injection_ids": dropped_injection_ids,
        "scores": scores,
        "answerable": round(answerable, 4),
        "sufficient": bool(sufficient),
        "next_query": next_q,
        "latency_ms": resp.get("latency_ms", 0),
    }


def screen_abstracts(
    criteria: str,
    records: Sequence[Mapping[str, Any]],
    *,
    client_kwargs: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Screen study abstracts against inclusion/exclusion criteria with calibrated Jev decisions."""
    screened: List[Dict[str, Any]] = []
    total_latency = 0
    call_kw = dict(client_kwargs or {})

    for batch in _chunk(list(records), 8):
        state = {
            "eligibility_criteria": criteria,
            "records": [
                {
                    "id": str(r.get("id") or idx),
                    "title": str(r.get("title", ""))[:240],
                    "abstract": str(r.get("abstract", ""))[:1200],
                }
                for idx, r in enumerate(batch)
            ],
        }
        questions: Dict[str, Dict[str, Any]] = {}
        for idx, r in enumerate(batch):
            rid = str(r.get("id") or idx)
            questions[f"inc_{rid}"] = {
                "type": "noul",
                "instructions": f"Does record '{rid}' satisfy the inclusion criteria and avoid all exclusion criteria?",
            }
            questions[f"dec_{rid}"] = {
                "type": "choice",
                "instructions": f"Screening decision for record '{rid}'.",
                "criteria": {
                    "include": "Clearly satisfies inclusion criteria.",
                    "maybe": "Uncertain from title/abstract; requires full-text review.",
                    "exclude": "Clearly fails inclusion criteria or matches exclusion criteria.",
                },
            }

        resp = client.ask(state, questions, **call_kw)
        total_latency += int(resp.get("latency_ms", 0))
        if resp.get("status") != "ok":
            return {"status": "fail_open", "reason": resp.get("reason"), "records": screened, "latency_ms": total_latency}

        ans = resp["answers"]
        for idx, r in enumerate(batch):
            rid = str(r.get("id") or idx)
            prob = float(ans[f"inc_{rid}"]["noul"])
            decision = str(ans[f"dec_{rid}"]["choice"])
            screened.append(
                {
                    "id": rid,
                    "title": r.get("title", ""),
                    "include_prob": round(prob, 4),
                    "decision": decision,
                }
            )

    counts = {
        "include": sum(1 for r in screened if r["decision"] == "include"),
        "maybe": sum(1 for r in screened if r["decision"] == "maybe"),
        "exclude": sum(1 for r in screened if r["decision"] == "exclude"),
    }
    return {"status": "ok", "counts": counts, "records": screened, "latency_ms": total_latency}


def score_rubric(
    text: str,
    *,
    criteria: Optional[Sequence[str]] = None,
    client_kwargs: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Score a research idea or draft against calibrated scholarly rubric axes (1-5)."""
    axes = list(criteria or DEFAULT_RUBRIC_CRITERIA)
    scale = {
        "1": "Severely deficient or unsupported.",
        "2": "Weak; major gaps or unexamined assumptions.",
        "3": "Acceptable baseline, needs sharper grounding.",
        "4": "Strong and well-justified.",
        "5": "Exemplary, rigorous, and publication-grade.",
    }
    questions: Dict[str, Dict[str, Any]] = {
        ax: {
            "type": "score",
            "instructions": f"Rate this research proposal/manuscript excerpt on '{ax}' (1 to 5).",
            "criteria": scale,
        }
        for ax in axes
    }
    resp = client.ask(text, questions, **dict(client_kwargs or {}))
    if resp.get("status") != "ok":
        return {"status": "fail_open", "reason": resp.get("reason"), "scores": {}}

    scores = {ax: float(resp["answers"][ax]["score"]) for ax in axes}
    mean_score = sum(scores.values()) / len(scores) if scores else 0.0
    weak = [ax for ax, val in scores.items() if val <= 2.0]
    verdict = "strong" if mean_score >= 4.0 and not weak else ("needs_revision" if mean_score >= 3.0 else "reject_or_reframe")
    return {
        "status": "ok",
        "scores": scores,
        "mean_score": round(mean_score, 3),
        "weak_dimensions": weak,
        "verdict": verdict,
        "latency_ms": resp.get("latency_ms", 0),
    }
