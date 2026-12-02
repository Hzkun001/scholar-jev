"""End-to-end CLI exit code and benchmark runner tests."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

REPO_ROOT = Path(__file__).resolve().parent.parent


class CliAndBenchmarkTests(unittest.TestCase):
    def test_cli_validators_return_expected_exit_codes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            bib = root / "refs.bib"
            bib.write_text("@article{ok2024,\n title={Good},\n year={2024},\n doi={10.1000/ok}\n}\n", encoding="utf-8")
            good_md = root / "good.md"
            good_md.write_text(
                "# Introduction\nRQ1 works [@ok2024].\n# Related Work\nText.\n# Methodology\nMethod.\n# Results\nRQ1 result.\n# Conclusion\nRQ1 answered.\n",
                encoding="utf-8",
            )
            bad_md = root / "bad.md"
            bad_md.write_text("Claim [@missing2025].\n", encoding="utf-8")

            p_ok = subprocess.run(
                [sys.executable, "-m", "scholar_jev", "validate-citations", str(good_md), "--bib", str(bib)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(p_ok.returncode, 0, p_ok.stderr)
            self.assertTrue(json.loads(p_ok.stdout)["passed"])

            p_bad = subprocess.run(
                [sys.executable, "-m", "scholar_jev", "validate-citations", str(bad_md), "--bib", str(bib)],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(p_bad.returncode, 2)
            self.assertFalse(json.loads(p_bad.stdout)["passed"])

            p_thesis = subprocess.run(
                [sys.executable, "-m", "scholar_jev", "validate-thesis", str(good_md), "--mode", "imrad"],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(p_thesis.returncode, 0, p_thesis.stderr)

    def test_offline_benchmark_passes_all_deterministic_checks(self):
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "benchmarks" / "run_benchmark.py")],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        summary = json.loads(proc.stdout)
        self.assertEqual(summary["deterministic"]["citation_accuracy"], 1.0)
        self.assertEqual(summary["deterministic"]["claim_accuracy"], 1.0)
        self.assertEqual(summary["deterministic"]["thesis_accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()
