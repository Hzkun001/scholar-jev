# scholar-jev

**Hybrid System-1 (`Jev`) + System-2 (`Professor Research Mind`) Academic Research Stack, Deterministic Validators, and One-Command Cross-Agent Bootstrapper.**

`scholar-jev` turns AI coding/chat agents (**Antigravity**, **OMP**, **Hermes Agent**, **Claude Code**, **Codex**) into disciplined academic collaborators in one command—requiring **zero external Python packages** and **zero paid API keys** out of the box.

---

## Why `scholar-jev`?

1. **Zero-Friction Jev Setup (No Account Gate):** Automatically detects a local [`9router`](https://github.com/decolua/9router) instance (`oc/jev-1.13-free` on `127.0.0.1:20128`), falls back seamlessly to OpenCode Zen's free `jev-1.13-free` System-1 endpoint, or installs/starts `9router` locally with `--with-9router`. Also supports `TYPESAFE_API_KEY`, `OPENROUTER_API_KEY`, and `VENICE_API_KEY`.
2. **System-1 Calibrated Selection (`Jev`):** Handles fast skill routing (`pick-skill`), search-result filtering & prompt-injection screening (`search`), abstract inclusion triage (`screen`), and 5-axis rubric scoring (`rubric`).
3. **System-2 Scholarly Rigor & Anti-Sycophancy:** Unified `professor-research-mind` skill plus specialized workflows (`thesis-indonesia`, `literature-triage`, `devil-reviewer`) enforcing **First Principles**, **Evidence / Inference / Speculation** separation, mandatory **Steel-Manning**, and **Pre-Mortem** failure checks.
4. **Deterministic Zero-LLM Validators:** Catch hallucinated BibTeX keys, unverified markers, mismatched numbers against raw CSV/JSON results, and Bab 1–5 / IMRaD structural gaps without relying on LLM memory.

---

## Quick Start (One Command)

```bash
git clone https://github.com/<your-username>/scholar-jev.git
cd scholar-jev

# Preview changes without modifying anything
python3 install.py --check

# Install CLI, skills, Hermes plugin, and agent auto-router blocks
python3 install.py

# Or also auto-install and start local 9router (requires Node.js/npm)
python3 install.py --with-9router

# Verify live connectivity and installed agent hooks
scholar-jev doctor
```

To cleanly restore backups and remove all `scholar-jev` managed files and blocks:

```bash
python3 install.py --uninstall
```

---

## Architecture Overview

- `scholar_jev/client.py` — Pure stdlib System-1 client (`POST /v1/systemone`) with automatic backend priority (`explicit provider` → `explicit base URL` → local `9router` → `TYPESAFE_API_KEY` → free OpenCode Zen `jev-1.13-free`), strict localhost/HTTPS guards, proxy-key isolation, and `fail_open` handling.
- `scholar_jev/bootstrap_9router.py` — Probes `127.0.0.1:20128`, optionally installs/starts `9router` (`--with-9router`), and stores proxy configuration cleanly in `~/.config/scholar-jev/env` (`0600`).
- `scholar_jev/gates.py` — System-1 decision gates (`pick_skill`, `triage_search` with local prompt-injection sanitization, `screen_abstracts`, `score_rubric`).
- `scholar_jev/validators/` — Deterministic academic checks:
  - `citations.py`: Markdown + LaTeX citation key extraction vs `.bib` entries, duplicate/malformed DOI checks, `[BELUM TERVERIFIKASI]` / `[UNVERIFIED]` marker detection.
  - `claims.py`: Verifies numeric claims against raw `.csv` and `.json` files within configurable tolerances.
  - `thesis_consistency.py`: Verifies Indonesian Skripsi (Bab 1–5, `RM1..RMn`) or English IMRaD (`RQ1..RQn`) structural alignment and flags unhedged overclaiming.
- `skills/` — Self-contained `SKILL.md` suite (`professor-research-mind`, `thesis-indonesia`, `literature-triage`, `devil-reviewer`).
- `hermes_plugin/hermes-scholar-jev/` — Thin `pre_llm_call` plugin for Hermes Agent.
- `benchmarks/` — Reproducible deterministic and live System-1 evaluation suite.

---

## Everyday CLI Usage

```bash
# Check System-1 connectivity, installed skills, and hooks
scholar-jev doctor

# Select best skill for an English or Indonesian prompt
scholar-jev pick-skill --turn "Bantu susun Bab 1-5 skripsi dan cek sitasi BibTeX"

# Filter search results and block prompt injections
scholar-jev search --input search_results.json

# Screen abstracts against inclusion/exclusion criteria
scholar-jev screen --input abstracts.json

# Score a proposal or draft against scholarly rubric dimensions (1-5)
scholar-jev rubric --file proposal.md

# Run deterministic validators (exit code 0 = pass, 2 = audit failures)
scholar-jev validate-citations manuscript.md --bib references.bib
scholar-jev validate-claims claims.json --base-dir ./results
scholar-jev validate-thesis manuscript.md --mode auto
```

---

## Verified Tests & Benchmark Results

All unit/integration tests use isolated temporary directories and local mock HTTP servers (`0` mutations to host dotfiles):

```bash
python3 -m unittest discover -s tests -v
```

Observed results (`Python 3.14.8`):
- **Unit & Integration Suite:** 21/21 passing (`Ran 21 tests in 1.961s OK`).
- **Offline Deterministic Benchmark (`python3 benchmarks/run_benchmark.py`):**
  - `citation_accuracy`: `1.0` (`2/2` cases)
  - `claim_accuracy`: `1.0` (`2/2` cases)
  - `thesis_accuracy`: `1.0` (`2/2` cases)
- **Live System-1 Benchmark (`python3 benchmarks/run_benchmark.py --live` via local `9router` `oc/jev-1.13-free`):**
  - `routing_cases`: `12` (EN research, ID skripsi/tesis, and non-research negative controls)
  - `positive_recall_top1`: `1.0` (`8/8`)
  - `false_positive_rate_on_negatives`: `0.0` (`0/4`)
  - `median_latency_ms`: `723.0` ms
  - `search_triage_injection_blocked`: `true`
- **Live `doctor` Reachability:**
  - Local `9router` (`http://127.0.0.1:20128/v1/systemone`, `oc/jev-1.13-free`): `496 ms`
  - Zero-config OpenCode Zen (`https://opencode.ai/zen/v1/systemone`, `jev-1.13-free`, no key): `407 ms`

---

## Documentation

- [Design Specification](docs/superpowers/specs/2026-12-02-scholar-jev-design.md)
- [MIT License](LICENSE)
