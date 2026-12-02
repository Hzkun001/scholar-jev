"""Isolated tests for scholar_jev.installer and scholar_jev.doctor."""

from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from scholar_jev import doctor, installer


class _DoctorMockHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        return

    def do_GET(self):  # noqa: N802
        if self.path == "/v1/models":
            body = json.dumps({"data": [{"id": "oc/jev-1.13-free"}]}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        _ = self.rfile.read(length)
        body = json.dumps({"model": "oc/jev-1.13-free", "answers": {"ready": {"type": "noul", "noul": 0.99}}}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


class InstallerAndDoctorTests(unittest.TestCase):
    def _seed_fake_home(self, home: Path) -> None:
        (home / ".gemini").mkdir(parents=True)
        (home / ".gemini" / "GEMINI.md").write_text("# Existing Gemini Rule\n", encoding="utf-8")
        (home / ".omp" / "agent").mkdir(parents=True)
        (home / ".omp" / "agent" / "AGENTS.md").write_text("# Existing OMP Rule\n", encoding="utf-8")
        (home / ".claude").mkdir(parents=True)
        (home / ".claude" / "CLAUDE.md").write_text("# Existing Claude Rule\n", encoding="utf-8")
        (home / ".codex").mkdir(parents=True)
        (home / ".codex" / "AGENTS.md").write_text("# Existing Codex Rule\n", encoding="utf-8")
        (home / ".hermes").mkdir(parents=True)

    def test_dry_run_check_leaves_home_untouched(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            self._seed_fake_home(home)
            res = installer.install_all(home=home, dry_run=True, skip_network_bootstrap=True)
            self.assertEqual(res["mode"], "check")
            self.assertFalse((home / ".local" / "bin" / "scholar-jev").exists())
            self.assertNotIn("scholar-jev:start", (home / ".gemini" / "GEMINI.md").read_text(encoding="utf-8"))

    def test_install_idempotency_doctor_and_clean_uninstall(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            self._seed_fake_home(home)

            first = installer.install_all(home=home, skip_network_bootstrap=True)
            self.assertEqual(first["launcher"]["status"], "installed")
            self.assertEqual(first["hermes_plugin"], "installed")
            self.assertTrue((home / ".hermes" / "plugins" / "hermes-scholar-jev" / "scholar_jev" / "client.py").exists())

            # Second run must be idempotent with no duplicate router blocks.
            second = installer.install_all(home=home, skip_network_bootstrap=True)
            self.assertEqual(second["launcher"]["status"], "unchanged")
            self.assertEqual(second["instructions"]["antigravity"], "unchanged")
            gemini_txt = (home / ".gemini" / "GEMINI.md").read_text(encoding="utf-8")
            self.assertEqual(gemini_txt.count("<!-- scholar-jev:start -->"), 1)

            diag = doctor.run_doctor(home=home, env={}, offline=True)
            self.assertTrue(diag["healthy"])
            self.assertTrue(diag["launcher"]["exists"])
            self.assertTrue(diag["agents"]["antigravity"]["router_active"])
            self.assertTrue(diag["agents"]["hermes"]["router_active"])
            self.assertIn("professor-research-mind", diag["agents"]["antigravity"]["installed_skills"])

            removed = installer.uninstall_all(home=home)
            self.assertEqual(removed["launcher"], "removed")
            self.assertEqual(removed["hermes_plugin"], "removed")
            self.assertEqual((home / ".gemini" / "GEMINI.md").read_text(encoding="utf-8").strip(), "# Existing Gemini Rule")

    def test_foreign_launcher_is_preserved_without_force(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            self._seed_fake_home(home)
            launcher = home / ".local" / "bin" / "scholar-jev"
            launcher.parent.mkdir(parents=True)
            launcher.write_text("#!/bin/sh\necho custom\n", encoding="utf-8")

            res = installer.install_all(home=home, skip_network_bootstrap=True)
            self.assertEqual(res["launcher"]["status"], "skipped_foreign_file")
            self.assertIn("echo custom", launcher.read_text(encoding="utf-8"))

    def test_live_doctor_probe_against_mock_server(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _DoctorMockHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with TemporaryDirectory() as tmp:
                home = Path(tmp)
                diag = doctor.run_doctor(
                    home=home,
                    env={"SCHOLAR_JEV_BASE_URL": f"http://127.0.0.1:{server.server_port}", "JEV_PROXY_API_KEY": "k"},
                    offline=False,
                )
                self.assertTrue(diag["healthy"])
                self.assertTrue(diag["live_probe"]["reachable"])
                self.assertEqual(diag["backend"]["model"], "oc/jev-1.13-free")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
