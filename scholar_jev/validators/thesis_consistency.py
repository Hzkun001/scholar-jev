"""Structural consistency & overclaiming validator for IMRaD papers and Indonesian Skripsi."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

_HEADING_MD_RE = re.compile(r"^\s{0,3}#{1,3}\s+(.+?)\s*$")
_HEADING_TEX_RE = re.compile(r"\\(?:section|chapter)\*?\{([^}]+)\}")
_RQ_ID_RE = re.compile(r"\b(?:RQ|RM)[- ]?(\d+)\b", re.IGNORECASE)

_SKRIPSI_SECTIONS = (
    ("bab_1_intro", re.compile(r"\b(?:bab\s*(?:1|i)\b|pendahuluan)\b", re.IGNORECASE)),
    ("bab_2_literature", re.compile(r"\b(?:bab\s*(?:2|ii)\b|tinjauan\s+pustaka|landasan\s+teori)\b", re.IGNORECASE)),
    ("bab_3_methods", re.compile(r"\b(?:bab\s*(?:3|iii)\b|metode\s+penelitian|metodologi)\b", re.IGNORECASE)),
    ("bab_4_results", re.compile(r"\b(?:bab\s*(?:4|iv)\b|hasil\s+dan\s+pembahasan|hasil\s+penelitian)\b", re.IGNORECASE)),
    ("bab_5_conclusion", re.compile(r"\b(?:bab\s*(?:5|v)\b|kesimpulan|simpulan)\b", re.IGNORECASE)),
)

_IMRAD_SECTIONS = (
    ("intro", re.compile(r"\b(?:introduction|background)\b", re.IGNORECASE)),
    ("literature", re.compile(r"\b(?:related\s+work|literature\s+review)\b", re.IGNORECASE)),
    ("methods", re.compile(r"\b(?:method|methods|methodology|experimental\s+setup)\b", re.IGNORECASE)),
    ("results", re.compile(r"\b(?:results|experiments|findings|evaluation)\b", re.IGNORECASE)),
    ("conclusion", re.compile(r"\b(?:discussion|conclusion|conclusions)\b", re.IGNORECASE)),
)

_OVERCLAIM_RE = re.compile(
    r"\b(?:100%\s*(?:proves?|akurat)|proves?\s+beyond\s+doubt|never\s+fails|always\s+outperforms|"
    r"terbukti\s+(?:secara\s+)?mutlak|selalu\s+lebih\s+unggul|pasti\s+berhasil\s+di\s+semua)\b",
    re.IGNORECASE,
)


def _split_sections(text: str, *, is_tex: bool) -> List[Tuple[str, str]]:
    sections: List[Tuple[str, List[str]]] = [("preamble", [])]
    for line in text.splitlines():
        if is_tex:
            m = _HEADING_TEX_RE.search(line)
        else:
            m = _HEADING_MD_RE.match(line)
        if m:
            sections.append((m.group(1).strip(), []))
        else:
            sections[-1][1].append(line)
    return [(title, "\n".join(body)) for title, body in sections]


def _detect_mode(headings: List[str], requested_mode: str) -> str:
    if requested_mode in ("skripsi", "imrad"):
        return requested_mode
    joined = " ".join(headings).lower()
    if any(tok in joined for tok in ("bab 1", "bab i", "pendahuluan", "tinjauan pustaka", "kesimpulan", "simpulan")):
        return "skripsi"
    return "imrad"


def validate_thesis_alignment(
    manuscript_path: Path,
    *,
    mode: str = "auto",
) -> Dict[str, Any]:
    """Check required chapters/sections, RQ/RM trace across sections, and overclaiming language."""
    text = manuscript_path.read_text(encoding="utf-8", errors="replace")
    is_tex = manuscript_path.suffix.lower() == ".tex"
    sections = _split_sections(text, is_tex=is_tex)
    headings = [title for title, _ in sections if title != "preamble"]

    resolved_mode = _detect_mode(headings, mode)
    expected = _SKRIPSI_SECTIONS if resolved_mode == "skripsi" else _IMRAD_SECTIONS

    section_bodies: Dict[str, str] = {}
    for canonical, pat in expected:
        matched_text = "\n".join(body for title, body in sections if pat.search(title))
        if matched_text.strip() or any(pat.search(title) for title in headings):
            section_bodies[canonical] = matched_text

    missing_sections = [canonical for canonical, _ in expected if canonical not in section_bodies]

    # Trace RQ/RM identifiers declared in Intro/Bab 1 into Results and Conclusion.
    intro_key = "bab_1_intro" if resolved_mode == "skripsi" else "intro"
    results_key = "bab_4_results" if resolved_mode == "skripsi" else "results"
    concl_key = "bab_5_conclusion" if resolved_mode == "skripsi" else "conclusion"

    intro_text = section_bodies.get(intro_key, "")
    declared_rqs = sorted(
        {m.group(0).upper().replace(" ", "") for m in _RQ_ID_RE.finditer(intro_text)},
        key=lambda x: int(re.sub(r"\D", "", x) or "0"),
    )

    unmapped_rqs: List[Dict[str, Any]] = []
    if declared_rqs:
        res_ids = {m.group(0).upper().replace(" ", "") for m in _RQ_ID_RE.finditer(section_bodies.get(results_key, ""))}
        con_ids = {m.group(0).upper().replace(" ", "") for m in _RQ_ID_RE.finditer(section_bodies.get(concl_key, ""))}
        for rq in declared_rqs:
            missing_in = []
            if rq not in res_ids:
                missing_in.append(results_key)
            if rq not in con_ids:
                missing_in.append(concl_key)
            if missing_in:
                unmapped_rqs.append({"id": rq, "missing_in": missing_in})

    overclaims: List[Dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        match = _OVERCLAIM_RE.search(line)
        if match:
            overclaims.append({"line": line_no, "phrase": match.group(0), "excerpt": line.strip()[:120]})

    passed = not missing_sections and not unmapped_rqs and not overclaims
    return {
        "status": "ok",
        "passed": passed,
        "mode": resolved_mode,
        "sections_found": sorted(section_bodies.keys()),
        "missing_sections": missing_sections,
        "declared_questions": declared_rqs,
        "unmapped_questions": unmapped_rqs,
        "overclaiming_warnings": overclaims,
    }
