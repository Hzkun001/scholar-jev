"""Deterministic verifier matching manuscript numeric claims against raw CSV/JSON results."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence


def _lookup_json_path(data: Any, dotted_path: str) -> Any:
    cur = data
    for part in dotted_path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and 0 <= int(part) < len(cur):
            cur = cur[int(part)]
        else:
            raise KeyError(dotted_path)
    return cur


def _lookup_csv_value(path: Path, column: str, row_filter: Optional[Mapping[str, Any]]) -> Any:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if row_filter:
                matched = all(str(row.get(k, "")).strip() == str(v).strip() for k, v in row_filter.items())
                if not matched:
                    continue
            if column not in row:
                raise KeyError(column)
            return row[column]
    raise KeyError(f"row_not_found:{row_filter}")


def _to_float(value: Any) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = str(value).strip().rstrip("%")
    return float(cleaned)


def validate_numeric_claims(
    claims_path: Path,
    *,
    base_dir: Optional[Path] = None,
    default_abs_tol: float = 0.05,
    default_rel_tol: float = 1e-4,
) -> Dict[str, Any]:
    """Verify each claim in a JSON claim ledger against its declared raw CSV or JSON file."""
    root = base_dir or claims_path.parent
    raw_items = json.loads(claims_path.read_text(encoding="utf-8"))
    claims: Sequence[Mapping[str, Any]] = raw_items if isinstance(raw_items, list) else raw_items.get("claims", [])

    verified: List[Dict[str, Any]] = []
    mismatched: List[Dict[str, Any]] = []
    missing_sources: List[Dict[str, Any]] = []

    for idx, claim in enumerate(claims):
        cid = str(claim.get("id") or f"claim_{idx + 1}")
        src_rel = str(claim.get("source") or "").strip()
        if not src_rel:
            missing_sources.append({"id": cid, "reason": "no_source_declared"})
            continue

        src_path = Path(src_rel) if Path(src_rel).is_absolute() else (root / src_rel)
        if not src_path.exists():
            missing_sources.append({"id": cid, "source": str(src_path), "reason": "file_not_found"})
            continue

        try:
            if src_path.suffix.lower() == ".csv":
                actual_raw = _lookup_csv_value(src_path, str(claim["column"]), claim.get("row_filter"))
            elif src_path.suffix.lower() == ".json":
                payload = json.loads(src_path.read_text(encoding="utf-8"))
                actual_raw = _lookup_json_path(payload, str(claim["path"]))
            else:
                missing_sources.append({"id": cid, "source": str(src_path), "reason": "unsupported_format"})
                continue

            actual = _to_float(actual_raw)
            claimed = _to_float(claim["claimed_value"])
            abs_tol = float(claim.get("abs_tol", default_abs_tol))
            rel_tol = float(claim.get("rel_tol", default_rel_tol))
        except (KeyError, ValueError, TypeError, json.JSONDecodeError) as exc:
            missing_sources.append({"id": cid, "source": str(src_path), "reason": str(exc)})
            continue

        if math.isclose(claimed, actual, rel_tol=rel_tol, abs_tol=abs_tol):
            verified.append({"id": cid, "claimed": claimed, "actual": actual, "source": src_rel})
        else:
            mismatched.append(
                {
                    "id": cid,
                    "claimed": claimed,
                    "actual": actual,
                    "delta": round(abs(claimed - actual), 6),
                    "source": src_rel,
                }
            )

    passed = bool(claims) and not mismatched and not missing_sources
    return {
        "status": "ok",
        "passed": passed,
        "total_claims": len(claims),
        "verified_count": len(verified),
        "mismatched_count": len(mismatched),
        "missing_source_count": len(missing_sources),
        "verified": verified,
        "mismatched": mismatched,
        "missing_sources": missing_sources,
    }
