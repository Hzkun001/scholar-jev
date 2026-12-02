"""Zero-dependency System-1 (Jev) client with 9router & OpenCode Zen auto-resolution."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

ZEN_ENDPOINT = "https://opencode.ai/zen/v1/systemone"
ZEN_MODEL = "jev-1.13-free"
ZEN_HEADERS = {
    "x-opencode-client": "desktop",
    "User-Agent": "opencode/1.18.31",
}

DEFAULT_9ROUTER_HOST = "127.0.0.1"
DEFAULT_9ROUTER_PORT = 20128
DEFAULT_9ROUTER_MODEL = "oc/jev-1.13-free"

PROVIDER_CONFIG = {
    "typesafe": ("https://api.typesafe.ai/v1/systemone", "jev-latest", "TYPESAFE_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/alpha/decisions", "~typesafe/jev-latest", "OPENROUTER_API_KEY"),
    "venice": ("https://api.venice.ai/api/v1/decisions", "jev-latest", "VENICE_API_KEY"),
    "zen": (ZEN_ENDPOINT, ZEN_MODEL, "OPENCODE_ZEN_API_KEY"),
}

_LOCAL_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
_MAX_STATE_CHARS = 60_000
_MAX_RESPONSE_BYTES = 1_000_000


class SystemOneError(ValueError):
    """Raised on invalid local endpoint or request construction."""


@dataclass(frozen=True)
class BackendTarget:
    """Resolved System-1 endpoint configuration."""

    provider: str
    url: str
    model: str
    api_key: Optional[str]
    extra_headers: Dict[str, str]
    source: str


def load_env_file(path: Path) -> Dict[str, str]:
    """Parse KEY=VALUE pairs from a dotenv file without mutating os.environ."""
    result: Dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return result
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        if key:
            result[key] = val
    return result


def validate_base_url(base_url: str, *, suffix: str = "/v1/systemone") -> str:
    """Validate an explicit System-1 base URL and append /v1/systemone when missing.

    HTTP is allowed only for loopback addresses so credentials cannot traverse
    unencrypted remote connections.
    """
    cleaned = base_url.strip()
    if not cleaned:
        raise SystemOneError("empty_base_url")
    parsed = urllib.parse.urlsplit(cleaned)
    host = (parsed.hostname or "").lower()
    if (
        parsed.scheme not in ("http", "https")
        or not host
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
        or (parsed.scheme == "http" and host not in _LOCAL_HOSTS)
    ):
        raise SystemOneError(f"invalid_endpoint:{cleaned}")
    path = parsed.path.rstrip("/")
    if path.endswith(suffix):
        full_path = path
    elif path.endswith("/v1") and suffix.startswith("/v1/"):
        full_path = path + suffix[3:]
    else:
        full_path = path + suffix
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, full_path, "", ""))


def probe_9router_models(
    host: str = DEFAULT_9ROUTER_HOST,
    port: int = DEFAULT_9ROUTER_PORT,
    *,
    timeout: float = 1.0,
) -> Dict[str, Any]:
    """Probe a local 9router /v1/models endpoint to see if Jev is available."""
    url = f"http://{host}:{port}/v1/models"
    req = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(_MAX_RESPONSE_BYTES).decode("utf-8", errors="replace")
            data = json.loads(raw)
    except Exception as exc:
        return {"running": False, "has_jev": False, "jev_models": [], "error": str(exc), "url": url}

    models = [
        str(m.get("id", ""))
        for m in (data.get("data") or [])
        if isinstance(m, dict) and "jev" in str(m.get("id", "")).lower()
    ]
    preferred = DEFAULT_9ROUTER_MODEL if DEFAULT_9ROUTER_MODEL in models else (models[0] if models else None)
    return {
        "running": True,
        "has_jev": bool(models),
        "jev_models": models,
        "preferred_model": preferred,
        "url": url,
    }


def _merged_env(env: Optional[Mapping[str, str]], home: Optional[Path]) -> Dict[str, str]:
    root = home or Path.home()
    merged: Dict[str, str] = {}
    for candidate in (
        root / ".config" / "scholar-jev" / "env",
        root / ".config" / "jev" / "9router.env",
        root / ".hermes" / ".env",
    ):
        for k, v in load_env_file(candidate).items():
            merged.setdefault(k, v)
    source_env = os.environ if env is None else env
    for k, v in source_env.items():
        if v is not None:
            merged[k] = str(v)
    return merged


def _proxy_key(cfg: Mapping[str, str]) -> Optional[str]:
    for name in ("SCHOLAR_JEV_API_KEY", "JEV_PROXY_API_KEY", "NINEROUTER_API_KEY"):
        val = (cfg.get(name) or "").strip()
        if val:
            return val
    return None


def resolve_backend(
    *,
    env: Optional[Mapping[str, str]] = None,
    home: Optional[Path] = None,
    allow_local_probe: bool = True,
    probe_timeout: float = 0.8,
) -> BackendTarget:
    """Resolve the best System-1 backend using explicit overrides -> 9router -> Zen -> BYOK."""
    cfg = _merged_env(env, home)
    explicit_base = (cfg.get("SCHOLAR_JEV_BASE_URL") or cfg.get("TYPESAFE_BASE_URL") or "").strip()
    explicit_model = (cfg.get("SCHOLAR_JEV_MODEL") or cfg.get("TYPESAFE_MODEL") or "").strip()
    explicit_provider = (cfg.get("SCHOLAR_JEV_PROVIDER") or cfg.get("JEV_PROVIDER") or "").strip().lower()

    if explicit_provider in PROVIDER_CONFIG:
        ep, default_m, key_var = PROVIDER_CONFIG[explicit_provider]
        if explicit_provider == "zen":
            # Avoid forwarding 9router-prefixed models (oc/...) or stale Zen keys on the free tier.
            raw_m = (cfg.get("SCHOLAR_JEV_MODEL") or "").strip()
            model_name = raw_m if raw_m and "/" not in raw_m else default_m
            key = (cfg.get(key_var) or "").strip() or None
            if model_name.endswith("-free") and cfg.get("SCHOLAR_JEV_ZEN_AUTH") != "1":
                key = None
        else:
            model_name = explicit_model or default_m
            key = (cfg.get(key_var) or "").strip() or None
        headers = dict(ZEN_HEADERS) if explicit_provider == "zen" else {}
        return BackendTarget(
            provider=explicit_provider,
            url=ep,
            model=model_name,
            api_key=key,
            extra_headers=headers,
            source="explicit_provider",
        )

    if explicit_base:
        url = validate_base_url(explicit_base)
        return BackendTarget(
            provider="9router" if "127.0.0.1" in url or "localhost" in url else "custom",
            url=url,
            model=explicit_model or DEFAULT_9ROUTER_MODEL,
            api_key=_proxy_key(cfg),
            extra_headers={},
            source="explicit_base_url",
        )

    if explicit_provider == "9router" or allow_local_probe:
        port = int(cfg.get("SCHOLAR_JEV_9ROUTER_PORT") or DEFAULT_9ROUTER_PORT)
        host = (cfg.get("SCHOLAR_JEV_9ROUTER_HOST") or DEFAULT_9ROUTER_HOST).strip()
        probe = probe_9router_models(host=host, port=port, timeout=probe_timeout)
        if probe.get("running") and probe.get("has_jev"):
            return BackendTarget(
                provider="9router",
                url=f"http://{host}:{port}/v1/systemone",
                model=explicit_model or str(probe.get("preferred_model") or DEFAULT_9ROUTER_MODEL),
                api_key=_proxy_key(cfg),
                extra_headers={},
                source="9router_autodetect",
            )
        if explicit_provider == "9router":
            return BackendTarget(
                provider="9router",
                url=f"http://{host}:{port}/v1/systemone",
                model=explicit_model or DEFAULT_9ROUTER_MODEL,
                api_key=_proxy_key(cfg),
                extra_headers={},
                source="explicit_9router_offline",
            )

    ts_key = (cfg.get("TYPESAFE_API_KEY") or "").strip()
    if ts_key:
        ep, default_m, _ = PROVIDER_CONFIG["typesafe"]
        return BackendTarget(
            provider="typesafe",
            url=ep,
            model=explicit_model or default_m,
            api_key=ts_key,
            extra_headers={},
            source="typesafe_key",
        )

    raw_zen_m = (cfg.get("SCHOLAR_JEV_MODEL") or "").strip()
    zen_model = raw_zen_m if raw_zen_m and "/" not in raw_zen_m else ZEN_MODEL
    zen_key = (cfg.get("OPENCODE_ZEN_API_KEY") or "").strip() or None
    if zen_model.endswith("-free") and cfg.get("SCHOLAR_JEV_ZEN_AUTH") != "1":
        zen_key = None
    return BackendTarget(
        provider="zen",
        url=ZEN_ENDPOINT,
        model=zen_model,
        api_key=zen_key,
        extra_headers=dict(ZEN_HEADERS),
        source="zen_free_zero_config",
    )


def _validate_answers(questions: Mapping[str, Mapping[str, Any]], answers: Any) -> Dict[str, Any]:
    if not isinstance(answers, dict):
        raise SystemOneError("invalid_answers_container")
    normalized: Dict[str, Any] = {}
    for qid, qspec in questions.items():
        ans = answers.get(qid)
        if not isinstance(ans, dict):
            raise SystemOneError(f"missing_answer:{qid}")
        qtype = qspec.get("type")
        if qtype == "noul":
            val = ans.get("noul")
            if not isinstance(val, (int, float)) or not (0.0 <= float(val) <= 1.0):
                raise SystemOneError(f"invalid_noul:{qid}")
            normalized[qid] = {"type": "noul", "noul": float(val)}
        elif qtype == "choice":
            choice = ans.get("choice")
            if not isinstance(choice, str) or not choice:
                raise SystemOneError(f"invalid_choice:{qid}")
            probs = ans.get("probabilities")
            normalized[qid] = {
                "type": "choice",
                "choice": choice,
                "confidence": ans.get("confidence"),
                "probabilities": probs if isinstance(probs, dict) else {},
            }
        elif qtype == "score":
            val = ans.get("score")
            if not isinstance(val, (int, float)):
                raise SystemOneError(f"invalid_score:{qid}")
            normalized[qid] = {
                "type": "score",
                "score": float(val),
                "confidence": ans.get("confidence"),
            }
        else:
            normalized[qid] = ans
    return normalized


def ask(
    state: Any,
    questions: Mapping[str, Mapping[str, Any]],
    *,
    timeout: float = 8.0,
    target: Optional[BackendTarget] = None,
    env: Optional[Mapping[str, str]] = None,
    home: Optional[Path] = None,
    allow_local_probe: bool = True,
) -> Dict[str, Any]:
    """Query System-1 Jev safely and return validated answers or fail_open status."""
    started = time.monotonic()
    try:
        resolved = target or resolve_backend(env=env, home=home, allow_local_probe=allow_local_probe)
    except SystemOneError as exc:
        return {
            "status": "fail_open",
            "reason": "invalid_endpoint",
            "error": str(exc),
            "latency_ms": int((time.monotonic() - started) * 1000),
        }

    state_str = state if isinstance(state, str) else json.dumps(state, ensure_ascii=False)
    if len(state_str) > _MAX_STATE_CHARS:
        state_str = state_str[:_MAX_STATE_CHARS]

    payload = {
        "model": resolved.model,
        "state": state_str,
        "questions": dict(questions),
    }
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        **resolved.extra_headers,
    }
    if resolved.api_key:
        headers["Authorization"] = f"Bearer {resolved.api_key}"

    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(resolved.url, data=body, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(_MAX_RESPONSE_BYTES).decode("utf-8", errors="replace")
        parsed = json.loads(raw)
        answers = _validate_answers(questions, parsed.get("answers"))
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read(512).decode("utf-8", errors="replace")
        except Exception:
            pass
        finally:
            try:
                exc.close()
            except Exception:
                pass
        return {
            "status": "fail_open",
            "reason": f"http_{exc.code}",
            "error": err_body or str(exc),
            "provider": resolved.provider,
            "url": resolved.url,
            "latency_ms": int((time.monotonic() - started) * 1000),
        }
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, SystemOneError, OSError) as exc:
        return {
            "status": "fail_open",
            "reason": type(exc).__name__,
            "error": str(exc),
            "provider": resolved.provider,
            "url": resolved.url,
            "latency_ms": int((time.monotonic() - started) * 1000),
        }

    return {
        "status": "ok",
        "provider": resolved.provider,
        "source": resolved.source,
        "model": str(parsed.get("model") or resolved.model),
        "answers": answers,
        "usage": parsed.get("usage") if isinstance(parsed.get("usage"), dict) else {},
        "latency_ms": int((time.monotonic() - started) * 1000),
    }
