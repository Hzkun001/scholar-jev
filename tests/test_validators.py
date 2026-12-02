"""Tests for deterministic citation, numeric claim, and thesis consistency validators."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scholar_jev.validators import validate_citations, validate_numeric_claims, validate_thesis_alignment


class ValidatorTests(unittest.TestCase):
    def test_validate_citations_markdown_and_bib_catches_hallucinations(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            bib = root / "refs.bib"
            bib.write_text(
                """
@article{smith2024,
  author = {Smith, Jane},
  title = {Reliable Reasoning},
  year = {2024},
  doi = {10.1000/xyz123}
}
@article{unused2022,
  author = {Doe, John},
  title = {Unused Entry},
  year = {2022},
  doi = {invalid_doi}
}
""",
                encoding="utf-8",
            )
            ms = root / "draft.md"
            ms.write_text(
                """
Prior work supports calibrated routing [@smith2024].
However, [@ghost2025] is fabricated and one claim is [BELUM TERVERIFIKASI].
```
[@ignore_inside_codeblock]
```
""",
                encoding="utf-8",
            )
            res = validate_citations(ms, bib)
            self.assertFalse(res["passed"])
            self.assertEqual(res["missing_from_bib"], ["ghost2025"])
            self.assertEqual(res["uncited_in_text"], ["unused2022"])
            self.assertEqual(len(res["malformed_dois"]), 1)
            self.assertEqual(len(res["unverified_markers"]), 1)

    def test_validate_citations_latex_clean_pass(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            bib = root / "refs.bib"
            bib.write_text(
                "@inproceedings{barba2025,\n  author={Barba, L.},\n  title={Sciwrite},\n  year={2025},\n  doi={https://doi.org/10.1145/123456}\n}\n",
                encoding="utf-8",
            )
            tex = root / "paper.tex"
            tex.write_text(
                "Writing clearly improves review outcomes \\citep{barba2025}.\n% \\cite{commented_out}\n",
                encoding="utf-8",
            )
            res = validate_citations(tex, bib)
            self.assertTrue(res["passed"])
            self.assertEqual(res["cited_count"], 1)

    def test_validate_numeric_claims_csv_and_json(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "results.csv").write_text("method,accuracy,f1\nours,92.4,91.1\nbaseline,84.0,83.2\n", encoding="utf-8")
            (root / "summary.json").write_text(json.dumps({"eval": {"latency_ms": 417}}), encoding="utf-8")
            claims = root / "claims.json"
            claims.write_text(
                json.dumps(
                    [
                        {"id": "c1", "source": "results.csv", "column": "accuracy", "row_filter": {"method": "ours"}, "claimed_value": 92.4},
                        {"id": "c2", "source": "summary.json", "path": "eval.latency_ms", "claimed_value": 417},
                        {"id": "c3", "source": "results.csv", "column": "accuracy", "row_filter": {"method": "baseline"}, "claimed_value": 89.0},
                    ]
                ),
                encoding="utf-8",
            )
            res = validate_numeric_claims(claims, base_dir=root)
            self.assertFalse(res["passed"])
            self.assertEqual(res["verified_count"], 2)
            self.assertEqual(res["mismatched_count"], 1)
            self.assertEqual(res["mismatched"][0]["id"], "c3")

    def test_validate_thesis_alignment_skripsi_and_overclaim(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            skripsi = root / "skripsi.md"
            skripsi.write_text(
                """
# Bab 1 Pendahuluan
Rumusan masalah: RM1 bagaimana akurasi seleksi skill? RM2 bagaimana penurunan halusinasi?

# Bab 2 Tinjauan Pustaka
Penelitian terdahulu membahas LLM agents.

# Bab 3 Metode Penelitian
Pengujian dilakukan dengan dataset berlabel.

# Bab 4 Hasil dan Pembahasan
Untuk RM1 diperoleh akurasi 90%. Metode kami terbukti secara mutlak dalam semua kondisi.

# Bab 5 Kesimpulan
Kesimpulan menjawab RM1 dengan baik.
""",
                encoding="utf-8",
            )
            res = validate_thesis_alignment(skripsi, mode="auto")
            self.assertEqual(res["mode"], "skripsi")
            self.assertFalse(res["passed"])
            self.assertEqual(res["missing_sections"], [])
            self.assertEqual(res["unmapped_questions"][0]["id"], "RM2")
            self.assertEqual(len(res["overclaiming_warnings"]), 1)


if __name__ == "__main__":
    unittest.main()
