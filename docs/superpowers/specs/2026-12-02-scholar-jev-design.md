# `scholar-jev` Design Specification

**Date:** 2026-12-02  
**Path:** `/home/hzsan/Projects/AI-Agents/scholar-jev`  
**Language:** English-first (with dedicated Indonesian Skripsi/Thesis Bab 1–5 workflows and bilingual EN/ID evaluation fixtures)  
**Runtime Requirement:** Python 3.10+ standard library only (zero required third-party `pip` dependencies); optional Node.js/`npm` only when `--with-9router` installs `9router` locally.

---

## 1. Problem & Goal

Academic AI agents suffer from two structural failures:
1. **Skill invisibility & noisy routing:** When users install dozens or hundreds of agent skills, frontier models frequently miss the right workflow unless routing is explicit or guided by a fast selector.
2. **Sycophancy & ungrounded prose:** LLM-only academic assistants frequently validate weak research premises, invent plausible-looking DOIs/citations, or misreport numbers from raw experimental files.

`scholar-jev` solves both in a **100% self-contained repository** with a **one-command setup** that wires:
- **System-1 (Jev Decision Engine):** Fast, calibrated typed decisions (`noul`, `choice`, `score`) over `POST /v1/systemone` for multilingual skill routing (`pick-skill`), literature search triage (`search`), abstract inclusion screening (`screen`), and idea/claim rubric scoring (`rubric`).
- **System-2 (Professor Research Mind + Deterministic Validators):** Structured scholarly workflows (IMRaD journals and Indonesian Skripsi/Thesis Bab 1–5), mandatory Steel-Manning & Pre-Mortem critique, plus deterministic Python validators that catch hallucinated citations, unbacked numeric claims, and Bab 1–5 structural gaps without relying on LLM memory.
- **Reproducible Evaluation Suite:** Offline deterministic validator benchmarks plus an optional live Jev benchmark measuring EN/ID routing accuracy, false-positive suppression, latency, and cost.

---

## 2. System Architecture & Module Boundaries

### 2.1 `scholar_jev/client.py` (System-1 Transport & Endpoint Resolution)

Single responsibility: resolve the Jev endpoint/credentials safely, send `POST /v1/systemone` JSON payloads, validate typed responses (`noul`, `choice`, `score`), and fail open on network/timeout/malformed responses.

**Resolution Priority Order:**
1. **Explicit Override (`SCHOLAR_JEV_PROVIDER` or `SCHOLAR_JEV_BASE_URL` / `TYPESAFE_BASE_URL`):**
   - Remote HTTP (`http://`) to non-loopback hosts is rejected (`invalid_endpoint`); only `https://` or loopback (`127.0.0.1`, `localhost`, `::1`) `http://` is accepted.
   - Proxy credentials (`JEV_PROXY_API_KEY` or `SCHOLAR_JEV_API_KEY`) are never automatically replaced with `TYPESAFE_API_KEY` / `OPENROUTER_API_KEY` / `VENICE_API_KEY` so external provider secrets cannot leak to third-party relays.
2. **Auto-Detected Local `9router` (`http://127.0.0.1:20128`):**
   - Checks `GET http://127.0.0.1:20128/v1/models` (or configured `SCHOLAR_JEV_9ROUTER_URL`). If `oc/jev-1.13-free` (or another `jev` model) is advertised, routes to `http://127.0.0.1:20128/v1/systemone` with `model="oc/jev-1.13-free"` and optional bearer token from `~/.config/scholar-jev/env`, `NINEROUTER_API_KEY`, or `~/.hermes/.env` (read-only lookup, never logged or printed).
3. **Zero-Config Free OpenCode Zen (`https://opencode.ai/zen/v1/systemone`):**
   - Uses `model="jev-1.13-free"` with `x-opencode-client: desktop` and `User-Agent: opencode/1.18.31` (plus optional `OPENCODE_ZEN_API_KEY` if configured). Allows fresh GitHub users to run immediately with zero accounts or proxies.
4. **Optional BYOK Providers:**
   - `typesafe` (`TYPESAFE_API_KEY` → `https://api.typesafe.ai/v1/systemone`, `jev-latest`)
   - `openrouter` (`OPENROUTER_API_KEY` → `https://openrouter.ai/api/alpha/decisions`, `~typesafe/jev-latest`)
   - `venice` (`VENICE_API_KEY` → `https://api.venice.ai/api/v1/decisions`, `jev-latest`)

**Failure Mode Contract:**
All System-1 calls return a dictionary containing `"status": "ok"` or `"status": "fail_open"` with `"reason"` and `"error_detail"`. Callers never crash when offline.

### 2.2 `scholar_jev/bootstrap_9router.py` (Zero-Friction `9router` Connector)

Single responsibility: inspect local `9router` availability and optionally install/start it cleanly.
- `probe_9router(host="127.0.0.1", port=20128)`: checks TCP reachability and `/v1/models` for `jev` models.
- `ensure_9router(install_if_missing=False, start_if_stopped=False, env_path=...)`:
  - When `--with-9router` is passed to `install.py` and `9router` binary is missing, verifies `node`/`npm`, installs `9router` via `npm install -g 9router`, starts `9router --host 127.0.0.1 --port 20128 --no-browser --skip-update` detached, polls TCP readiness up to 15 seconds, and records `SCHOLAR_JEV_BASE_URL=http://127.0.0.1:20128` + `SCHOLAR_JEV_MODEL=oc/jev-1.13-free` in `~/.config/scholar-jev/env` (`0600`).
  - If `NINEROUTER_API_KEY` already exists in environment or `~/.hermes/.env`, stores it as `SCHOLAR_JEV_API_KEY` inside `~/.config/scholar-jev/env` (`0600`) without ever printing it.

### 2.3 `scholar_jev/gates.py` (System-1 Research Decision Gates)

Four focused functions built on `client.ask(...)`:
1. **`pick_skill(turn, roots, top_k=3)`:**
   - Fast deterministic skip only for trivial ASCII acknowledgements (`ok`, `thanks`, `yes`, `got it`) while sending real prompts (including Indonesian/non-Latin scripts) to Jev.
   - Scans `SKILL.md` frontmatter (`name`, `description`), filters `disable-model-invocation: true`, chunks >200 skills cleanly, uses `noul` (`needs_skill`) + `choice` + narrow `noul` (`fit`) scoring, returning ranked skills and latency.
2. **`triage_search(question, results, queries_tried=None, candidate_queries=None, round_index=1)`:**
   - Runs a local prompt-injection regex pre-screen before Jev scoring, then uses Jev to score each search result's `relevance` and `injection` risk (`0.0–1.0`), evaluate `answerable` / `sufficient`, and select the strongest follow-up query from `candidate_queries`.
3. **`screen_abstracts(criteria, records, batch_size=10)`:**
   - Evaluates candidate papers (`id`, `title`, `abstract`, `year`) against user-defined inclusion/exclusion criteria using calibrated `noul` (`include_prob`) and `choice` (`include` / `maybe` / `exclude`), sorting borderline (`maybe`) records for human/LLM System-2 review.
4. **`score_rubric(text, rubric=None)`:**
   - Evaluates a research idea or draft section across standardized scholarly axes (`novelty`, `falsifiability`, `methodology_fit`, `evidence_grounding`, `clarity`) using `score` primitives (`1–5` scale) and flags any weak dimension (`<= 2`).

### 2.4 `scholar_jev/validators/` (Deterministic Academic Validators)

Zero-LLM, reproducible Python standard-library audits:
1. **`citations.py` (`validate_citations`):**
   - Extracts citation keys from Markdown (`[@key]`, `[key1; key2]`) and LaTeX (`\cite{...}`, `\citet{...}`, `\citep{...}`, `\parencite{...}`, `\textcite{...}`), plus detects explicit unverified markers (`[BELUM TERVERIFIKASI]`, `[CITATION NEEDED]`, `[UNVERIFIED]`, `PLACEHOLDER_`).
   - Parses `.bib` entries (`@article{key, ...}`, etc.), detecting duplicate keys, missing required fields (`title`/`author`/`year`), and malformed DOI patterns.
   - Reports `missing_from_bib` (hallucinated/undefined keys), `uncited_in_text`, `unverified_markers`, `duplicate_bib_keys`, `malformed_dois`, and `passed` boolean.
2. **`claims.py` (`validate_numeric_claims`):**
   - Loads structured ground truth from `.csv` or `.json` result files and verifies a claim ledger (JSON or Markdown claim assertions) or inline metric mentions against exact ground-truth numbers within configurable rounding tolerance (`abs_tol` / `rel_tol`), reporting verified vs mismatched vs missing-source claims.
3. **`thesis_consistency.py` (`validate_thesis_alignment`):**
   - Inspects structured manuscripts (Indonesian Skripsi Bab 1–5 or English IMRaD sections) for:
     - Presence of core required sections (`Bab 1/Introduction`, `Bab 2/Literature`, `Bab 3/Methods`, `Bab 4/Results`, `Bab 5/Conclusion`).
     - Mapping between Research Questions (`RQ1` / `RM1` / numbered questions in Introduction) and coverage in Methodology, Results, and Conclusions.
     - Unhedged absolute overclaiming terms (`100% proves`, `terbukti mutlak`, `selalu`, `never fails`) lacking nearby citation or uncertainty framing.

### 2.5 `skills/` & `hermes_plugin/`

- **`skills/professor-research-mind/SKILL.md`:** Unified master skill combining Judgment→Decision scoring, First-Principles ideation & novelty gate, Professor's scholarly workflow (IMRaD + Indonesian Skripsi Bab 1–5), mandatory Steel-Manning & Pre-Mortem, zero-hallucination citation rules, and `scholar-jev` CLI invocation.
- **`skills/thesis-indonesia/SKILL.md`:** Focused Indonesian Skripsi/Tesis workflow (Bab 1–5 alignment, SINTA/Scopus bridge, single master prompt, defense prep).
- **`skills/literature-triage/SKILL.md`:** Iterative literature search + `scholar-jev search` & `scholar-jev screen` + `validate-citations` integration.
- **`skills/devil-reviewer/SKILL.md`:** Adversarial 5-lens review + Steel-Manning + `validate-claims` & `validate-thesis` audit workflow.
- **`hermes_plugin/hermes-scholar-jev/`:** Lightweight `pre_llm_call` Hermes plugin (`plugin.yaml` + `__init__.py`) invoking `scholar_jev.gates.pick_skill` cleanly and failing open.

### 2.6 `scholar_jev/installer.py`, `install.py` & `doctor.py`

Cross-agent one-command installer supporting:
- `--check` (dry-run JSON summary, no filesystem mutations)
- `--with-9router` (auto-install/start `9router` if absent)
- `--agents` (filter among `antigravity`, `omp`, `hermes`, `claude`, `codex`, default: auto-detect existing agent homes or `~/.agents`)
- `--copy` (copy skills instead of symlinking)
- `--uninstall` (cleanly restore backups, remove bounded router blocks, skill links, Hermes plugin, and owned CLI launcher)

**Detected Targets & Bounded Markers:**
- CLI launcher: `~/.local/bin/scholar-jev` (refuses to overwrite non-owned executables unless `--force` is passed)
- Canonical skill root: `~/.agents/skills/<skill>` (plus copies/symlinks into `~/.gemini/config/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, `~/.hermes/skills/scholar-jev/`)
- Instruction files (`<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->` with `.bak-scholar-jev-<timestamp>` backup):
  - `~/.gemini/GEMINI.md`
  - `~/.omp/agent/AGENTS.md` (if present)
  - `~/.claude/CLAUDE.md`
  - `~/.codex/AGENTS.md`

### 2.7 `benchmarks/` & `tests/`

- **Offline Unit & Integration Tests (`tests/`):** Isolated `tempfile.TemporaryDirectory` homes + local `http.server` System-1 mock verifying client resolution/security/fail-open, all 4 gates, all 3 validators, installer idempotency + uninstall restoration, doctor diagnostics, and CLI exit codes.
- **Benchmark Suite (`benchmarks/run_benchmark.py`):**
  - Offline deterministic suite over curated positive/negative fixtures for citation verification, numeric claim verification, and thesis consistency alignment.
  - Live System-1 evaluation (`--live`) over 20 multilingual EN/ID prompts (`benchmarks/fixtures/skill_routing_en_id.jsonl`) + search triage fixture, outputting accuracy, false-positive rate, median latency, and token/cost telemetry.
