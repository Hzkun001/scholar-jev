"""Deterministic citation and BibTeX consistency auditor (Markdown + LaTeX)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

_CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_LATEX_CITE_RE = re.compile(
    r"\\(?:cite|citet|citep|citealp|citealt|citeauthor|citeyear|parencite|textcite|autocite|footcite)\*?(?:\[[^\]]*\])*\s*\{([^}]+)\}"
)
_MD_BRACKET_RE = re.compile(r"\[([^\[\]]*@[^\[\]]+)\]")
_MD_KEY_RE = re.compile(r"@([A-Za-z0-9_:\-./]+)")
_UNVERIFIED_RE = re.compile(
    r"(?:\[\s*(?:BELUM\s+TERVERIFIKASI|CITATION\s+NEEDED|UNVERIFIED)\s*\]|PLACEHOLDER_[A-Za-z0-9_]+)",
    re.IGNORECASE,
)
_DOI_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")
_BIB_HEADER_RE = re.compile(r"@([A-Za-z]+)\s*[\{\(]\s*([^,\s\{\}]+)\s*,")


def _strip_non_prose(text: str, *, is_tex: bool) -> str:
    if is_tex:
        lines = []
        for line in text.splitlines():
            # Keep escaped \% while stripping unescaped LaTeX comments.
            cleaned = re.sub(r"(?<!\\)%.*$", "", line)
            lines.append(cleaned)
        return "\n".join(lines)
    return _CODE_FENCE_RE.sub("", text)


def extract_text_citations(text: str, *, is_tex: bool = False) -> Tuple[List[str], List[Dict[str, Any]]]:
    """Return ordered unique citation keys and unverified marker locations."""
    unverified: List[Dict[str, Any]] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for match in _UNVERIFIED_RE.finditer(line):
            unverified.append({"line": line_no, "marker": match.group(0)})

    prose = _strip_non_prose(text, is_tex=is_tex)
    keys: List[str] = []
    seen: Set[str] = set()

    for match in _LATEX_CITE_RE.finditer(prose):
        for raw_key in match.group(1).split(","):
            key = raw_key.strip()
            if key and key not in seen:
                seen.add(key)
                keys.append(key)

    for match in _MD_BRACKET_RE.finditer(prose):
        for key_match in _MD_KEY_RE.finditer(match.group(1)):
            key = key_match.group(1).rstrip(".,;:)")
            if key and key not in seen:
                seen.add(key)
                keys.append(key)

    return keys, unverified


def _extract_bib_fields(body: str) -> Dict[str, str]:
    fields: Dict[str, str] = {}
    i = 0
    n = len(body)
    while i < n:
        while i < n and body[i] in " \t\r\n,":
            i += 1
        if i >= n:
            break
        eq = body.find("=", i)
        if eq == -1:
            break
        name = body[i:eq].strip().lower()
        i = eq + 1
        while i < n and body[i] in " \t\r\n":
            i += 1
        if i >= n:
            break
        if body[i] == "{":
            depth = 1
            start = i + 1
            i += 1
            while i < n and depth > 0:
                if body[i] == "{":
                    depth += 1
                elif body[i] == "}":
                    depth -= 1
                i += 1
            val = body[start : i - 1].strip()
        elif body[i] == '"':
            start = i + 1
            i += 1
            while i < n:
                if body[i] == '"' and body[i - 1] != "\\":
                    break
                i += 1
            val = body[start:i].strip()
            i += 1
        else:
            start = i
            while i < n and body[i] not in ",\r\n":
                i += 1
            val = body[start:i].strip()
        if name:
            fields[name] = " ".join(val.split())
    return fields


def parse_bibtex(bib_text: str) -> Dict[str, Any]:
    """Parse BibTeX entries and detect duplicates, missing fields, and invalid DOIs."""
    entries: Dict[str, Dict[str, str]] = {}
    duplicates: List[str] = []
    incomplete: List[Dict[str, Any]] = []
    malformed_dois: List[Dict[str, str]] = []

    i = 0
    n = len(bib_text)
    while i < n:
        match = _BIB_HEADER_RE.search(bib_text, i)
        if not match:
            break
        entry_type = match.group(1).lower()
        key = match.group(2).strip()
        open_idx = bib_text.find("{", match.start())
        open_paren = bib_text.find("(", match.start())
        if open_idx == -1 or (open_paren != -1 and open_paren < open_idx):
            open_ch, close_ch, pos = "(", ")", open_paren
        else:
            open_ch, close_ch, pos = "{", "}", open_idx

        if entry_type in ("string", "preamble", "comment"):
            i = match.end()
            continue

        depth = 1
        j = pos + 1
        while j < n and depth > 0:
            if bib_text[j] == open_ch:
                depth += 1
            elif bib_text[j] == close_ch:
                depth -= 1
            j += 1

        body_start = match.end()
        body_end = max(body_start, j - 1)
        fields = _extract_bib_fields(bib_text[body_start:body_end])
        fields["_type"] = entry_type

        if key in entries:
            duplicates.append(key)
        else:
            entries[key] = fields

        missing_req = [req for req in ("title", "year") if not fields.get(req) and not (req == "year" and fields.get("date"))]
        if missing_req:
            incomplete.append({"key": key, "missing": missing_req})

        raw_doi = fields.get("doi", "").strip()
        if raw_doi:
            cleaned_doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", raw_doi, flags=re.IGNORECASE)
            if not _DOI_RE.match(cleaned_doi):
                malformed_dois.append({"key": key, "doi": raw_doi})

        i = max(j, match.end())

    return {
        "entries": entries,
        "duplicates": sorted(set(duplicates)),
        "incomplete": incomplete,
        "malformed_dois": malformed_dois,
    }


def validate_citations(
    manuscript_path: Path,
    bib_path: Path | None = None,
) -> Dict[str, Any]:
    """Audit citations in a manuscript against a BibTeX file and detect unverified markers."""
    text = manuscript_path.read_text(encoding="utf-8", errors="replace")
    is_tex = manuscript_path.suffix.lower() == ".tex"
    cited_keys, unverified = extract_text_citations(text, is_tex=is_tex)

    if bib_path is not None and bib_path.exists():
        bib_data = parse_bibtex(bib_path.read_text(encoding="utf-8", errors="replace"))
    else:
        bib_data = {"entries": {}, "duplicates": [], "incomplete": [], "malformed_dois": []}

    bib_keys = set(bib_data["entries"].keys())
    cited_set = set(cited_keys)
    missing_from_bib = [k for k in cited_keys if k not in bib_keys] if bib_path is not None else []
    uncited_in_text = sorted(k for k in bib_keys if k not in cited_set)

    passed = (
        not missing_from_bib
        and not bib_data["duplicates"]
        and not bib_data["malformed_dois"]
        and not unverified
    )

    return {
        "status": "ok",
        "passed": passed,
        "manuscript": str(manuscript_path),
        "bib_file": str(bib_path) if bib_path else None,
        "cited_count": len(cited_keys),
        "bib_count": len(bib_keys),
        "missing_from_bib": missing_from_bib,
        "uncited_in_text": uncited_in_text,
        "duplicate_bib_keys": bib_data["duplicates"],
        "incomplete_bib_entries": bib_data["incomplete"],
        "malformed_dois": bib_data["malformed_dois"],
        "unverified_markers": unverified,
    }
