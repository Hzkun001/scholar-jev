"""Tests for scholar_jev.client endpoint resolution, security guards, and System-1 calls."""

from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

from scholar_jev import client


class _MockSystemOneHandler(BaseHTTPRequestHandler):
    responses = []
    last_headers = {}
    last_body = {}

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
        raw = self.rfile.read(length).decode("utf-8")
        _MockSystemOneHandler.last_headers = {k.lower(): v for k, v in self.headers.items()}
        _MockSystemOneHandler.last_body = json.loads(raw)
        if self.responses:
            status, payload = self.responses.pop(0)
        else:
            status, payload = 200, {"model": "mock-jev", "answers": {"q": {"type": "noul", "noul": 0.88}}}
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _MockSystemOneHandler)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        _MockSystemOneHandler.responses = []
        _MockSystemOneHandler.last_headers = {}
        _MockSystemOneHandler.last_body = {}

    def test_validate_base_url_allows_loopback_http_and_rejects_remote_http(self):
        self.assertEqual(client.validate_base_url("http://127.0.0.1:20128"), "http://127.0.0.1:20128/v1/systemone")
        self.assertEqual(client.validate_base_url("http://localhost:20128/v1"), "http://localhost:20128/v1/systemone")
        self.assertEqual(client.validate_base_url("https://gw.example.com/jev"), "https://gw.example.com/jev/v1/systemone")
        with self.assertRaises(client.SystemOneError):
            client.validate_base_url("http://remote-host.example.com:20128")
        with self.assertRaises(client.SystemOneError):
            client.validate_base_url("https://user:pass@gw.example.com")

    def test_resolve_backend_never_leaks_typesafe_key_to_custom_proxy(self):
        with TemporaryDirectory() as tmp:
            target = client.resolve_backend(
                env={
                    "SCHOLAR_JEV_BASE_URL": f"http://127.0.0.1:{self.port}",
                    "TYPESAFE_API_KEY": "ts_secret_should_not_leak",
                    "JEV_PROXY_API_KEY": "proxy_only_key",
                },
                home=Path(tmp),
                allow_local_probe=False,
            )
            self.assertEqual(target.api_key, "proxy_only_key")
            self.assertEqual(target.url, f"http://127.0.0.1:{self.port}/v1/systemone")

    def test_resolve_backend_autodetects_9router_on_configured_port(self):
        with TemporaryDirectory() as tmp:
            target = client.resolve_backend(
                env={
                    "SCHOLAR_JEV_9ROUTER_PORT": str(self.port),
                    "NINEROUTER_API_KEY": "nr_local_key",
                },
                home=Path(tmp),
                allow_local_probe=True,
            )
            self.assertEqual(target.provider, "9router")
            self.assertEqual(target.model, "oc/jev-1.13-free")
            self.assertEqual(target.api_key, "nr_local_key")

    def test_resolve_backend_zero_config_falls_back_to_zen_free(self):
        with TemporaryDirectory() as tmp:
            target = client.resolve_backend(env={}, home=Path(tmp), allow_local_probe=False)
            self.assertEqual(target.provider, "zen")
            self.assertEqual(target.model, client.ZEN_MODEL)
            self.assertEqual(target.url, client.ZEN_ENDPOINT)
            self.assertIn("x-opencode-client", target.extra_headers)

    def test_explicit_provider_zen_overrides_dotfile_base_url(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            env_dir = home / ".config" / "scholar-jev"
            env_dir.mkdir(parents=True)
            (env_dir / "env").write_text(
                "TYPESAFE_BASE_URL=http://127.0.0.1:20128\nTYPESAFE_MODEL=oc/jev-1.13-free\n",
                encoding="utf-8",
            )
            target = client.resolve_backend(
                env={"SCHOLAR_JEV_PROVIDER": "zen", "OPENCODE_ZEN_API_KEY": "stale_key"},
                home=home,
                allow_local_probe=False,
            )
            self.assertEqual(target.provider, "zen")
            self.assertEqual(target.model, "jev-1.13-free")
            self.assertIsNone(target.api_key)
            self.assertEqual(target.source, "explicit_provider")

    def test_ask_validates_typed_answers_and_fails_open_on_bad_responses(self):
        with TemporaryDirectory() as tmp:
            target = client.BackendTarget(
                provider="9router",
                url=f"http://127.0.0.1:{self.port}/v1/systemone",
                model="oc/jev-1.13-free",
                api_key="nr_test",
                extra_headers={},
                source="test",
            )
            ok = client.ask(
                "state",
                {"q": {"type": "noul", "instructions": "yes?"}},
                target=target,
                home=Path(tmp),
            )
            self.assertEqual(ok["status"], "ok")
            self.assertAlmostEqual(ok["answers"]["q"]["noul"], 0.88)
            self.assertEqual(_MockSystemOneHandler.last_headers.get("authorization"), "Bearer nr_test")

            _MockSystemOneHandler.responses = [(200, {"answers": {"q": {"type": "noul", "noul": 9.9}}})]
            bad_range = client.ask("state", {"q": {"type": "noul", "instructions": "yes?"}}, target=target)
            self.assertEqual(bad_range["status"], "fail_open")

            _MockSystemOneHandler.responses = [(502, b"bad gateway")]
            err = client.ask("state", {"q": {"type": "noul", "instructions": "yes?"}}, target=target)
            self.assertEqual(err["status"], "fail_open")
            self.assertEqual(err["reason"], "http_502")


if __name__ == "__main__":
    unittest.main()
