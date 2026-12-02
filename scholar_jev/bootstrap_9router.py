"""Detect, install, start, and configure local 9router with oc/jev-1.13-free."""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

from .client import (
    DEFAULT_9ROUTER_HOST,
    DEFAULT_9ROUTER_MODEL,
    DEFAULT_9ROUTER_PORT,
    load_env_file,
    probe_9router_models,
)


def find_ninerouter_key(
    *,
    env: Optional[Mapping[str, str]] = None,
    home: Optional[Path] = None,
) -> Optional[str]:
    """Locate an existing local 9router key from env or known dotfiles without printing it."""
    root = home or Path.home()
    source_env = os.environ if env is None else env
    for key_name in ("SCHOLAR_JEV_API_KEY", "JEV_PROXY_API_KEY", "NINEROUTER_API_KEY"):
        val = (source_env.get(key_name) or "").strip()
        if val:
            return val
    for env_path in (
        root / ".config" / "scholar-jev" / "env",
        root / ".config" / "jev" / "9router.env",
        root / ".hermes" / ".env",
    ):
        parsed = load_env_file(env_path)
        for key_name in ("SCHOLAR_JEV_API_KEY", "JEV_PROXY_API_KEY", "NINEROUTER_API_KEY"):
            val = (parsed.get(key_name) or "").strip()
            if val:
                return val
    return None


def write_private_env(path: Path, updates: Mapping[str, Optional[str]]) -> Path:
    """Atomically write/update key=value pairs in a 0600 dotenv file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = load_env_file(path)
    merged = dict(existing)
    for key, val in updates.items():
        if val is None:
            merged.pop(key, None)
        else:
            merged[key] = str(val)

    lines = [f"{k}={v}" for k, v in sorted(merged.items())]
    content = "\n".join(lines) + ("\n" if lines else "")
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(content)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    return path


def _wait_tcp(host: str, port: int, timeout_s: float = 15.0) -> bool:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def ensure_9router(
    *,
    home: Optional[Path] = None,
    env: Optional[Mapping[str, str]] = None,
    host: str = DEFAULT_9ROUTER_HOST,
    port: int = DEFAULT_9ROUTER_PORT,
    install_if_missing: bool = False,
    start_if_stopped: bool = False,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Ensure local 9router state and write ~/.config/scholar-jev/env cleanly."""
    root = home or Path.home()
    env_file = root / ".config" / "scholar-jev" / "env"
    probe = probe_9router_models(host=host, port=port, timeout=1.0)
    binary = shutil.which("9router")
    actions = []

    if not probe.get("running") and not binary and install_if_missing:
        npm = shutil.which("npm")
        if not npm:
            return {
                "ok": False,
                "reason": "npm_missing",
                "detail": "Node.js/npm is required to install 9router automatically; falling back to OpenCode Zen free tier.",
                "probe": probe,
            }
        actions.append("install_9router_via_npm")
        if not dry_run:
            proc = subprocess.run([npm, "install", "-g", "9router"], capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                return {
                    "ok": False,
                    "reason": "npm_install_failed",
                    "detail": (proc.stderr or proc.stdout).strip()[:400],
                    "probe": probe,
                }
            binary = shutil.which("9router")

    if not probe.get("running") and binary and start_if_stopped:
        actions.append("start_9router_daemon")
        if not dry_run:
            log_dir = root / ".config" / "scholar-jev"
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = open(log_dir / "9router-daemon.log", "a", encoding="utf-8")
            subprocess.Popen(
                [binary, "--host", host, "--port", str(port), "--no-browser", "--skip-update"],
                stdout=log_file,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,
                start_new_session=True,
            )
            log_file.close()
            _wait_tcp(host, port, timeout_s=15.0)
            probe = probe_9router_models(host=host, port=port, timeout=1.5)

    local_key = find_ninerouter_key(env=env, home=root)
    if probe.get("running") and probe.get("has_jev"):
        updates: Dict[str, Optional[str]] = {
            "SCHOLAR_JEV_BASE_URL": f"http://{host}:{port}",
            "SCHOLAR_JEV_MODEL": str(probe.get("preferred_model") or DEFAULT_9ROUTER_MODEL),
        }
        if local_key:
            updates["SCHOLAR_JEV_API_KEY"] = local_key
        actions.append("write_scholar_jev_env_9router")
        if not dry_run:
            write_private_env(env_file, updates)
        return {
            "ok": True,
            "mode": "9router",
            "url": f"http://{host}:{port}/v1/systemone",
            "model": updates["SCHOLAR_JEV_MODEL"],
            "env_file": str(env_file),
            "key_configured": bool(local_key),
            "actions": actions,
            "probe": probe,
        }

    actions.append("write_scholar_jev_env_zen_free")
    if not dry_run:
        write_private_env(
            env_file,
            {
                "SCHOLAR_JEV_PROVIDER": "zen",
                "SCHOLAR_JEV_MODEL": "jev-1.13-free",
            },
        )
    return {
        "ok": True,
        "mode": "zen_free",
        "url": "https://opencode.ai/zen/v1/systemone",
        "model": "jev-1.13-free",
        "env_file": str(env_file),
        "key_configured": True,
        "actions": actions,
        "probe": probe,
    }
