# scholar-jev

**English** · [Bahasa Indonesia](README.id.md)

**Hybrid System-1 (`Jev`) + System-2 (`Professor Research Mind`) Academic Research Stack, Deterministic Validators, and One-Command Cross-Agent Bootstrapper.**

`scholar-jev` turns AI coding and research agents (**Antigravity**, **OMP**, **Hermes Agent**, **Claude Code**, and **Codex**) into disciplined academic collaborators in a single command—built purely on the **Python 3.10+ standard library** with **zero external `pip` dependencies** and **zero mandatory paid API keys**.

---

## Table of Contents

1. [Core Idea: Why Hybrid System-1 + System-2?](#core-idea-why-hybrid-system-1--system-2)
2. [Architecture & Request Flow](#architecture--request-flow)
3. [Quick Start (Install via Agent Prompt OR Terminal)](#quick-start-install-via-agent-prompt-or-terminal)
4. [How to Use (Prompt-First — No Terminal Commands Needed Daily)](#how-to-use-prompt-first--no-terminal-commands-needed-daily)
5. [Zero-Friction Backend Resolution (`9router` & OpenCode Zen)](#zero-friction-backend-resolution-9router--opencode-zen)
6. [Installed Skills & Auto-Routing Across Agents](#installed-skills--auto-routing-across-agents)
7. [Antigravity (`agy`) Configuration & Verification](#antigravity-agy-configuration--verification)
8. [Complete CLI Reference & JSON Schemas](#complete-cli-reference--json-schemas)
9. [Master Prompts (Ready to Copy-Paste)](#master-prompts-ready-to-copy-paste)
10. [Configuration & Security Model](#configuration--security-model)
11. [Tests & Observed Benchmark Results](#tests--observed-benchmark-results)
12. [Repository Layout](#repository-layout)
13. [Troubleshooting & Uninstallation](#troubleshooting--uninstallation)
14. [Documentation & License](#documentation--license)

---

## Core Idea: Why Hybrid System-1 + System-2?

Standard LLM-based research workflows fail in two predictable ways:

1. **Skill invisibility & wasted tokens:** When a user has dozens or hundreds of skills installed, frontier LLMs routinely read past the right research skill or spend expensive turns triaging noisy search results.
2. **Sycophancy & hallucination:** Without explicit adversarial gates and deterministic checks, chat LLMs tend to validate weak research premises, invent plausible-looking DOIs/BibTeX keys, or paraphrase experimental metrics inaccurately.

`scholar-jev` separates fast calibrated judgment from deep scholarly synthesis and deterministic verification:

- **System-1 (`Jev` via `9router` / OpenCode Zen):** Fast, calibrated typed decisions (`noul`, `choice`, `score` over `POST /v1/systemone`) handle multilingual skill selection (`pick-skill`), search-result filtering and prompt-injection screening (`search`), abstract inclusion triage (`screen`), and 5-axis rubric grading (`rubric`).
- **System-2 (`Professor Research Mind` + Companion Skills):** Enforces First-Principles framing, **Evidence / Inference / Speculation** separation, mandatory **Steel-Manning** counter-arguments, **Pre-Mortem** failure checks, and structured IMRaD or Indonesian Skripsi/Thesis (Bab 1–5) execution.
- **Deterministic Python Validators:** Zero-LLM checks verify every citation key against `.bib`, every claimed number against raw `.csv`/`.json` outputs, and every research question (`RQ`/`RM`) across thesis sections.

---

## Architecture & Request Flow

```text
User Prompt (EN / ID)
   │
   ├──► [Agent Auto-Router Block] (GEMINI.md / AGENTS.md / CLAUDE.md / Hermes hook)
   │       │
   │       ▼
   ├──► [System-1: Jev Engine] (POST /v1/systemone via 9router -> OpenCode Zen free -> BYOK)
   │       ├── pick-skill   (wide chunk ranking + narrow SKILL.md fit scoring)
   │       ├── search       (local injection regex screen + relevance + sufficiency)
   │       ├── screen       (inclusion probability + include/maybe/exclude triage)
   │       └── rubric       (1-5 calibrated grading across 5 scholarly dimensions)
   │
   ├──► [System-2: Scholarly Skills]
   │       ├── professor-research-mind  (Judgment->Decision, First Principles, Steel-Man)
   │       ├── thesis-indonesia         (Skripsi/Tesis Bab 1-5 checkpoints + defense prep)
   │       ├── literature-triage        (Iterative search + PRISMA abstract screening)
   │       └── devil-reviewer           (5-axis adversarial peer review)
   │
   └──► [Deterministic Validators] (Zero LLM / Reproducible CLI exit codes 0 vs 2)
           ├── validate-citations       (Markdown/LaTeX vs .bib + unverified markers)
           ├── validate-claims          (Claims JSON vs raw CSV/JSON tolerances)
           └── validate-thesis          (Bab 1-5 / IMRaD sections + RQ/RM trace + overclaiming)
```

---

## Quick Start (Install via Agent Prompt OR Terminal)

### Option A — Install Directly From Antigravity, Claude Code, Codex, OMP, or Hermes (Prompt Only)

You do **not** have to install manually in a terminal. Open **Antigravity** (or any supported AI coding agent) and paste this single prompt:

```text
Clone https://github.com/Hzkun001/scholar-jev.git into ~/Projects/AI-Agents/scholar-jev (or another folder you recommend if I don't specify one), inspect `python3 install.py --check`, then run `python3 install.py --with-9router` (or `python3 install.py` if npm/9router is unavailable). Afterward run `scholar-jev doctor`, verify that the 4 skills and auto-router blocks are active, and report the summary.
```

What your agent will do automatically:
1. Clone the repository and run a safe dry-run (`python3 install.py --check`).
2. Run `python3 install.py` (with `--with-9router` if desired) so Antigravity, OMP, Claude Code, Codex, and optional Hermes receive the skills, CLI launcher (`~/.local/bin/scholar-jev`), and bounded router blocks.
3. Run `scholar-jev doctor` and report live backend readiness (`9router` or free OpenCode Zen).

*(To install only for Antigravity, mention `--agents antigravity` in the prompt above; to start a fresh Antigravity session after installation, open a new conversation so the updated `~/.gemini/GEMINI.md` and `~/.gemini/config/skills/` take effect.)*

### Option B — Manual One-Command Install in Terminal

#### 1. Clone and Preview Changes Safely (`--check`)

```bash
git clone https://github.com/Hzkun001/scholar-jev.git
cd scholar-jev
python3 install.py --check
```

`--check` runs a full dry-run report without creating or modifying any files.

#### 2. Install Across Detected Agents

```bash
# Default: auto-detect local 9router or fall back to zero-config OpenCode Zen (free)
python3 install.py

# Optional: auto-install (via npm) and start local 9router on 127.0.0.1:20128
python3 install.py --with-9router
```

Optional flags for `install.py`:
- `--agents antigravity omp claude codex hermes` — install only for selected harnesses instead of auto-detecting.
- `--copy` — copy skill directories instead of symlinking from `~/.agents/skills/`.
- `--force` — replace existing unmanaged conflicting skill directories or launcher.
- `--offline` — skip the live network probe during post-install `doctor` verification.

Optional editable Python package install:

```bash
pip install -e .
```

#### 3. Verify Live System Readiness

```bash
scholar-jev doctor
```

Or without internet access:

```bash
scholar-jev doctor --offline
```

---

## How to Use (Prompt-First — No Terminal Commands Needed Daily)

> **Key rule:** Once installed (via Option A prompt or Option B terminal), **just talk to Antigravity (or Claude Code, Codex, OMP, Hermes) using normal prompts.** Your agent automatically loads the right `SKILL.md` and runs `scholar-jev` tools (`rubric`, `search`, `validate-citations`, etc.) behind the scenes.

### Everyday Workflow by Prompt (Copy-Paste or Adapt)

Open your research folder (for example `~/skripsi/` or `~/my-paper/`) in Antigravity / your IDE, then prompt step by step:

1. **Stage 1 — Ideation & Topic Stress-Test (Anti-Yes-Man):**
   - **What you prompt:**
     > *"Saya mau meneliti tentang [topik Anda]. Bedah dari First Principles, buat 3 opsi rumusan masalah, serang kelemahan fatalnya dengan Steel-Manning dan Pre-Mortem, lalu nilai skornya."*
   - **What your agent does automatically:** Loads `professor-research-mind`, separates *Evidence / Inference / Speculation*, scores options (optionally via `scholar-jev rubric`), and challenges weak assumptions before you waste weeks.

2. **Stage 2 — Literature Search & Screening:**
   - **What you prompt:**
     > *"Cari dan sintesiskan literatur tentang [topik] secara tematik untuk Bab 2 / Related Work. Jika ada hasil pencarian banyak atau file `.ris`/`.csv`, saring dulu dengan `literature-triage`, dan tandai `[BELUM TERVERIFIKASI]` kalau ada sumber yang belum tercek."*
   - **What your agent does automatically:** Loads `literature-triage`, uses `scholar-jev search` / `scholar-jev screen` to filter noise and block prompt injections, and builds a thematic matrix.

3. **Stage 3 — Choosing Methodology & Outlining:**
   - **What you prompt:**
     > *"Bandingkan 3 pilihan metode/uji analisis terbaik untuk rumusan masalah kita, jelaskan tradeoff dan tingkat keyakinannya, lalu susun outline lengkap (Bab 1–5 / IMRaD)."*
   - **What your agent does automatically:** Applies `Judgment -> Decision` calibration and maps every `RM` / `RQ` from introduction to methods, results, and conclusion.

4. **Stage 4 — Writing Drafts + Automated Citation & Data Audit:**
   - **What you prompt:**
     > *"Tulis draf [Bab 4 / Results] berdasarkan data mentah di `results/metrics.csv` dan `refs.bib`. Setelah selesai, audit semua sitasi, angka klaim, dan konsistensi struktur naskahnya."*
   - **What your agent does automatically:** Writes evidence-bound prose, then runs `scholar-jev validate-citations`, `validate-claims`, and `validate-thesis` in the background and fixes any mismatched numbers or missing BibTeX keys before showing you the final draft.

5. **Stage 5 — Harsh Peer Review / Defense Simulation:**
   - **What you prompt:**
     > *"Sekarang bertindaklah sebagai dosen penguji / Devil's Advocate (`devil-reviewer`) untuk naskah saya. Cari bagian yang paling lemah untuk diserang saat sidang/review."*
   - **What your agent does automatically:** Loads `devil-reviewer`, runs deterministic pre-checks, constructs the strongest counter-explanation, and prepares targeted revision fixes + defense Q&A.

Want **one single prompt** to run all 5 stages with `lanjut` checkpoints? Jump directly to [Master Prompts (Ready to Copy-Paste)](#master-prompts-ready-to-copy-paste).

### Optional: Running `scholar-jev` Directly in Terminal (For Scripts & CI Only)

If you ever want to run checks yourself in bash or GitHub Actions without an AI chat agent:

```bash
scholar-jev pick-skill --turn "Audit my thesis citations and check Bab 1 to Bab 5 alignment"
scholar-jev validate-citations manuscript.md --bib refs.bib
scholar-jev validate-claims claims.json --base-dir ./results
scholar-jev validate-thesis manuscript.md --mode skripsi
```

---

## Zero-Friction Backend Resolution (`9router` & OpenCode Zen)

`scholar_jev/client.py` resolves the System-1 backend in strict priority order and **fails open** (`{"status": "fail_open", ...}`) if offline so your main agent never crashes:

1. **Explicit Provider (`SCHOLAR_JEV_PROVIDER` / `JEV_PROVIDER`):** Supports `zen`, `typesafe`, `openrouter`, `venice`, or `9router`.
2. **Explicit Base URL (`SCHOLAR_JEV_BASE_URL` / `TYPESAFE_BASE_URL`):** Accepts `https://` for remote gateways or `http://` strictly for loopback hosts (`127.0.0.1`, `localhost`, `::1`).
3. **Auto-Detected Local `9router` (`127.0.0.1:20128`):** Probes `/v1/models` for `oc/jev-1.13-free` (or another advertised `jev` model) and reads local proxy credentials if needed.
4. **`TYPESAFE_API_KEY` (if set):** Routes to `https://api.typesafe.ai/v1/systemone` (`jev-latest`).
5. **Zero-Config Free OpenCode Zen Fallback:** Routes directly to `https://opencode.ai/zen/v1/systemone` (`jev-1.13-free`, `$0` cost, no user account required).

When running `install.py --with-9router`:
- Probes `127.0.0.1:20128`.
- If `9router` is missing and `npm` is installed, runs `npm install -g 9router`.
- Starts `9router --host 127.0.0.1 --port 20128 --no-browser --skip-update` in the background and waits until the port is ready.
- Writes `SCHOLAR_JEV_BASE_URL`, `SCHOLAR_JEV_MODEL`, and (if present) `SCHOLAR_JEV_API_KEY` to `~/.config/scholar-jev/env` with `0600` file permissions.

---

## Installed Skills & Auto-Routing Across Agents

`install.py` installs and wires the following components:

- **CLI Launcher:** `~/.local/bin/scholar-jev` (tagged `# managed by scholar-jev`; refuses to overwrite unrelated executables unless `--force` is given).
- **Canonical Skill Store:** `~/.agents/skills/` containing four skills:
  1. `professor-research-mind` — Master researcher-professor workflow: `Judgment -> Decision`, First-Principles ideation, IMRaD + Skripsi sequencing, Steel-Manning, Pre-Mortem, and deterministic claim checks.
  2. `thesis-indonesia` — Checkpoint-driven Indonesian Skripsi, Tesis, Disertasi, and SINTA/Scopus workflow (`Bab 1–5`, `RM1..RMn` traceability, bilingual abstracts, defense prep).
  3. `literature-triage` — Iterative breadth/depth search triage (`scholar-jev search`), abstract screening (`scholar-jev screen`), and BibTeX validation.
  4. `devil-reviewer` — Five-axis adversarial referee simulation combining deterministic pre-checks, Steel-Man counter-explanations, confounder auditing, and Pre-Mortem verdicts.
- **Agent Skill Symlinks (or Copies):** Linked automatically into `~/.gemini/config/skills/` (Antigravity), `~/.claude/skills/` (Claude Code), `~/.codex/skills/` (Codex), and `~/.hermes/skills/scholar-jev/` (Hermes).
- **Bounded Auto-Router Blocks (`<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->`):** Inserted idempotently (with timestamped `.bak-scholar-jev-*` backups) into `~/.gemini/GEMINI.md`, `~/.omp/agent/AGENTS.md`, `~/.claude/CLAUDE.md`, and `~/.codex/AGENTS.md`.
- **Thin Hermes Plugin (`hermes-scholar-jev`, optional):** Installed **only if** `~/.hermes` is detected (or selected via `--agents hermes`), copied into `~/.hermes/plugins/hermes-scholar-jev/` to register a `pre_llm_call` skill-suggestion hook inside Hermes Agent.

> **Note:** Hermes Agent is **not required**. `scholar-jev` relies on **`9router` (or zero-config OpenCode Zen)** as its Jev System-1 backend and works independently in Antigravity, OMP, Claude Code, Codex, or directly via the `scholar-jev` CLI.

---

## Antigravity (`agy`) Configuration & Verification

Antigravity discovers rules and skills through two mechanisms:

1. **Global Context (`~/.gemini/GEMINI.md`):** Loaded unconditionally on every Antigravity session. Running `python3 install.py` (or `python3 install.py --agents antigravity`) injects the bounded `<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->` auto-router block so Antigravity immediately knows when to load `professor-research-mind` and call `scholar-jev` tools.
2. **Progressive Skill Discovery (`~/.gemini/config/skills/` and `~/.agents/skills/`):** `install.py` links all four skills (`professor-research-mind`, `thesis-indonesia`, `literature-triage`, `devil-reviewer`) into `~/.gemini/config/skills/` and `~/.agents/skills/`. Antigravity automatically sees their `name` and `description` metadata and loads `SKILL.md` on demand.
3. **Non-Interactive Shell Environment:** Because Antigravity executes terminal commands in a non-interactive shell (without sourcing `~/.bashrc`), the generated `~/.local/bin/scholar-jev` launcher explicitly sources `~/.config/scholar-jev/env` before invoking Python, so `9router` / Zen credentials work automatically inside Antigravity. Make sure `~/.local/bin` is in your system `PATH` (or invoke `~/.local/bin/scholar-jev`).

### Workspace-Level Setup (Optional for a Specific Thesis/Paper Repo)

If you want a specific project folder (for example `~/skripsi/`) to carry project-level rules even on another machine, add a `.agents/AGENTS.md` or `GEMINI.md` at the repo root—Antigravity walks upward from the working directory to the git root and loads it automatically.

### Quick Verification in Antigravity

1. Run `scholar-jev doctor` and confirm `"antigravity"` shows all 4 `"installed_skills"` and `"router_active": true`.
2. Start a fresh Antigravity session and ask: *"Bantu saya merumuskan ide riset dan cek sitasi draf paper saya."* Antigravity should automatically load `professor-research-mind` and run `scholar-jev` checks without needing manual skill names.

---

## Complete CLI Reference & JSON Schemas

### 1. Diagnostics (`doctor`)

```bash
scholar-jev doctor [--offline]
```

Checks Python version (`>=3.10`), launcher and env file status, local `9router` probe, live System-1 `noul` latency, and installed skills/router status across all five supported harnesses.

### 2. Multilingual Skill Selection (`pick-skill`)

```bash
scholar-jev pick-skill --turn "Bantu susun Bab 1-5 skripsi dan cek sitasi BibTeX" --top-k 3
```

- Automatically skips trivial ASCII acknowledgements (`ok`, `thanks!`, `yes`) while routing real English and Indonesian requests (`lanjut`, research queries) through Jev wide-then-narrow scoring.
- Optional `--root <dir>` (repeatable) overrides the default agent skill directories.

### 3. Search Triage & Injection Guard (`search`)

```bash
scholar-jev search --input search_results.json --top-k 5
```

Expected input JSON (`--input` path or `stdin`):

```json
{
  "question": "How does Steel-Manning affect peer-review sycophancy?",
  "queries_tried": ["LLM peer review bias"],
  "candidate_queries": [
    "Steel-Manning counterargument prompting",
    "calibrated decision models scientific review"
  ],
  "round_index": 1,
  "results": [
    {
      "id": "r1",
      "title": "Counter-argument prompting in scientific review",
      "snippet": "Structured counter-arguments reduce sycophantic agreement."
    }
  ]
}
```

Runs a deterministic prompt-injection regex screen locally before calling Jev, drops injected snippets (`dropped_injection_ids`), scores relevance (`0.0–1.0`), reports `answerable` / `sufficient`, and selects `next_query`.

### 4. Literature Abstract Screening (`screen`)

```bash
scholar-jev screen --input abstracts.json
```

Expected input JSON:

```json
{
  "criteria": "Include empirical studies evaluating LLM citation verification (2023-2026); exclude opinion essays without datasets.",
  "records": [
    {
      "id": "study_01",
      "title": "Benchmarking Citation Hallucinations in Academic LLMs",
      "abstract": "We evaluate 1,200 generated citations across Crossref and OpenAlex."
    }
  ]
}
```

Outputs `counts` (`include`, `maybe`, `exclude`) and per-record `include_prob` + `decision`.

### 5. Scholarly Rubric Scoring (`rubric`)

```bash
scholar-jev rubric --file proposal.md
scholar-jev rubric --text "We propose..." --criteria novelty falsifiability clarity
```

Scores text on a `1–5` scale across `novelty`, `falsifiability`, `methodology_fit`, `evidence_grounding`, and `clarity` (or custom `--criteria`), flags `weak_dimensions` (`<= 2.0`), and returns `verdict` (`strong`, `needs_revision`, or `reject_or_reframe`).

### 6. Deterministic Citation & BibTeX Validator (`validate-citations`)

```bash
scholar-jev validate-citations manuscript.md --bib references.bib
scholar-jev validate-citations paper.tex --bib references.bib
```

Supports Markdown (`[@key]`, `[@k1; @k2]`) and LaTeX (`\cite`, `\citet`, `\citep`, `\parencite`, `\textcite`, `\autocite`, `\footcite`) while ignoring fenced Markdown code blocks and `%` LaTeX comments. Flags:
- `missing_from_bib` (hallucinated or undefined citation keys)
- `uncited_in_text` (unused entries in `.bib`)
- `duplicate_bib_keys` and `incomplete_bib_entries`
- `malformed_dois`
- `unverified_markers` (`[BELUM TERVERIFIKASI]`, `[CITATION NEEDED]`, `[UNVERIFIED]`, `PLACEHOLDER_`)

Exit code: `0` if passed, `2` if audit checks fail.

### 7. Deterministic Numeric Claim Validator (`validate-claims`)

```bash
scholar-jev validate-claims claims.json --base-dir ./results
```

Sample `claims.json` (supports `.csv` row filters and dotted `.json` object/array paths):

```json
[
  {
    "id": "main_acc",
    "source": "results.csv",
    "column": "accuracy",
    "row_filter": {"method": "ours"},
    "claimed_value": 92.4,
    "abs_tol": 0.05
  },
  {
    "id": "p50_latency",
    "source": "benchmark_summary.json",
    "path": "live_system1.median_latency_ms",
    "claimed_value": 745.0,
    "abs_tol": 1.0
  }
]
```

Exit code: `0` if all claims match ground truth, `2` on mismatches or missing files.

### 8. Thesis / IMRaD Structural Consistency Validator (`validate-thesis`)

```bash
scholar-jev validate-thesis skripsi.md --mode auto
scholar-jev validate-thesis paper.tex --mode imrad
```

Checks:
- Required chapters (`Bab 1..5` for `skripsi` mode; `Introduction`, `Related Work`, `Methods`, `Results`, `Conclusion` for `imrad` mode).
- Traceability of every `RM1..RMn` / `RQ1..RQn` declared in Bab 1 / Introduction into Results (`Bab 4`) and Conclusion (`Bab 5`).
- Unhedged absolute overclaiming phrases (`100% proves`, `proves beyond doubt`, `never fails`, `terbukti secara mutlak`, `selalu lebih unggul`).

Exit code: `0` if aligned, `2` if missing sections, unmapped questions, or overclaims are found.

---

## Master Prompts (Ready to Copy-Paste)

### Option A — Single End-to-End Prompt for Indonesian Skripsi / Tesis (`Bab 1–5`)

Paste once at the start of a session and simply reply `lanjut` (or provide feedback) at each checkpoint:

```text
Jalankan mode peneliti profesor penuh menggunakan `professor-research-mind` dan `thesis-indonesia` (serta `literature-triage` dan `devil-reviewer` sesuai tahap). Gunakan `scholar-jev` CLI untuk triage pencarian dan validasi deterministik (`validate-citations`, `validate-claims`, `validate-thesis`).

KONTEKS TUGAS SAYA:
- Jenis naskah: [Skripsi / Tesis / Artikel SINTA-Scopus]
- Bidang / Program Studi: [tulis bidang Anda]
- Topik / Masalah awal: [jelaskan topik Anda]
- Bahan yang sudah ada: [dari nol / proposal di <path> / data mentah di <path> / refs.bib di <path>]
- Format sitasi & output: [APA 7 / IEEE; Markdown / LaTeX / DOCX]

ATURAN WAJIB DI SEMUA TAHAP:
1. Anti-Yes-Man: bangun argumen tandingan terkuat (*Steel-Man*) dan analisis kegagalan (*Pre-Mortem*) sebelum menyetujui ide atau kesimpulan saya.
2. Terapkan *Judgment -> Decision*: pisahkan tegas **Evidence**, **Inference**, dan **Speculation** serta nyatakan tingkat keyakinan tiap pilihan metode.
3. Nol halusinasi: DILARANG mengarang DOI, penulis, tahun, atau angka hasil. Tandai klaim tanpa sumber terverifikasi sebagai `[BELUM TERVERIFIKASI]`.

RUNTUTAN BERTAHAP (SIMPAN TIAP HASIL KE FILE & TUNGGU KONFIRMASI SAYA):
- Fase 1: Visi First Principles, `RM1..RMn`, dan uji cacat fatal ide -> simpan `01-proposal-ide.md`.
- Fase 2: Tinjauan pustaka tematik + gap riset -> simpan `02-matriks-literatur.md`.
- Fase 3: Pemilihan metode & outline Bab 1-5 dengan benang merah 1-ke-1 -> simpan `03-outline-metodologi.md`.
- Fase 4: Penulisan bertahap per bab (`bab1.md` s.d. `bab5.md`; Bab 4 hanya melaporkan angka persis dari data mentah).
- Fase 5: Jalankan `scholar-jev validate-citations`, `validate-claims`, `validate-thesis`, lalu simulasi kritik dosen penguji (*Devil's Advocate*) dan siapkan abstrak ID-EN + daftar tanya jawab sidang.

Mulai dari fase yang sesuai konteks saya, tampilkan ringkasan + kritik terpentingnya, lalu berhenti dan tunggu konfirmasi saya sebelum lanjut ke fase berikutnya.
```

### Option B — Single End-to-End Prompt for English Journal Manuscripts (IMRaD)

```text
Activate `professor-research-mind` (escalating to `literature-triage` and `devil-reviewer` as needed) and run `scholar-jev` deterministic validators before finalizing any artifact.

PROJECT CONTEXT:
- Target venue & paper type: [e.g., Empirical ML paper / Systematic Review / Methods paper]
- Topic / core problem: [describe topic]
- Existing materials: [scratch / raw results at <path> / bibliography at <path>]

NON-NEGOTIABLE RULES:
1. No sycophancy: Steel-Man the strongest rival explanation and run a Pre-Mortem before endorsing my framing or methods.
2. Separate Evidence, Inference, and Speculation explicitly when selecting baselines or interpreting results.
3. Zero fabricated citations or metrics: mark unverified items `[UNVERIFIED]` and verify all citations/claims via `scholar-jev validate-citations`, `scholar-jev validate-claims`, and `scholar-jev validate-thesis`.

Work phase by phase (Problem & RQs -> Thematic Literature & Gap -> Methodology & Controls -> Section Drafting -> Adversarial Referee Audit), write milestones to disk, and pause for my brief confirmation after each phase.
```

---

## Configuration & Security Model

### Environment Variables & Dotfile Precedence

Configuration files are loaded in non-destructive priority order (`os.environ` always overrides files):
1. `os.environ`
2. `~/.config/scholar-jev/env` (`0600`)
3. `~/.config/jev/9router.env` (`0600`)
4. `~/.hermes/.env` (`0600`)

Supported variables:
- `SCHOLAR_JEV_PROVIDER` / `JEV_PROVIDER` — `9router` | `zen` | `typesafe` | `openrouter` | `venice`
- `SCHOLAR_JEV_BASE_URL` / `TYPESAFE_BASE_URL` — custom gateway URL (e.g., `http://127.0.0.1:20128`)
- `SCHOLAR_JEV_MODEL` / `TYPESAFE_MODEL` — model override (e.g., `oc/jev-1.13-free`, `jev-1.13-free`)
- `SCHOLAR_JEV_API_KEY` / `JEV_PROXY_API_KEY` / `NINEROUTER_API_KEY` — bearer key for local/custom gateway
- `SCHOLAR_JEV_9ROUTER_HOST` / `SCHOLAR_JEV_9ROUTER_PORT` — defaults `127.0.0.1` and `20128`
- `SCHOLAR_JEV_ZEN_AUTH` — set to `1` only if you intentionally want `OPENCODE_ZEN_API_KEY` sent on `*-free` models
- `TYPESAFE_API_KEY`, `OPENROUTER_API_KEY`, `VENICE_API_KEY`, `OPENCODE_ZEN_API_KEY` — optional BYOK credentials

### Security Guarantees

- **Loopback-only HTTP:** Non-loopback endpoints using plaintext `http://` or embedded credentials (`user:pass@host`) are rejected by `validate_base_url()`.
- **Credential isolation:** External provider keys (`TYPESAFE_API_KEY`, `OPENROUTER_API_KEY`, `VENICE_API_KEY`) are never forwarded to local or custom proxy URLs.
- **No stale-key breakage on Zen free tier:** `jev-1.13-free` avoids attaching stale `OPENCODE_ZEN_API_KEY` values by default unless `SCHOLAR_JEV_ZEN_AUTH=1`.
- **Prompt-injection screening:** `triage_search()` runs deterministic injection pattern checks locally before sending search snippets to Jev or System-2 synthesis.

---

## Tests & Observed Benchmark Results

### Run Tests (100% Isolated Offline)

```bash
python3 -m unittest discover -s tests -v
```

### Run Benchmarks

```bash
# Offline deterministic benchmark (citations, numeric claims, thesis consistency)
python3 benchmarks/run_benchmark.py

# Include live System-1 evaluation (12 EN+ID routing cases + search triage injection test)
python3 benchmarks/run_benchmark.py --live
```

### Observed Measurements (`Python 3.14.8`, commit `98956e3`)

- **Unit & Integration Test Suite:** `21/21` tests passing (`Ran 21 tests in 1.962s OK`), covering URL validation, key isolation, backend auto-detection, mock System-1 calls, `fail_open` handling, all 4 gates, all 3 validators, installer idempotency/uninstall, CLI exit codes, and offline benchmark.
- **Offline Deterministic Benchmark:**
  - `citation_accuracy`: `1.0` (`2/2` cases)
  - `claim_accuracy`: `1.0` (`2/2` cases)
  - `thesis_accuracy`: `1.0` (`2/2` cases)
- **Live System-1 Benchmark (`9router`, `oc/jev-1.13-free`):**
  - `routing_cases`: `12` (`8` positive EN/ID research & thesis prompts + `4` non-research negative controls)
  - `positive_recall_top1`: `1.0` (`8/8`)
  - `false_positive_rate_on_negatives`: `0.0` (`0/4`)
  - `median_latency_ms`: `745.0` ms
  - `search_triage_injection_blocked`: `true` (selected `["rel"]`, blocked `"inj"`)
- **Live `doctor` Probes:**
  - Local `9router` (`http://127.0.0.1:20128/v1/systemone`, `oc/jev-1.13-free`): `healthy: true`, `350 ms`
  - Direct OpenCode Zen free tier (`https://opencode.ai/zen/v1/systemone`, `jev-1.13-free`, no key): `healthy: true`, `407 ms`

---

## Repository Layout

```text
scholar-jev/
├── .github/workflows/ci.yml              # CI matrix (Python 3.10, 3.12, 3.14)
├── install.py                            # One-command cross-agent bootstrapper CLI
├── pyproject.toml                        # Zero-dependency PEP 621 package metadata
├── README.md
├── LICENSE
├── docs/superpowers/specs/
│   └── 2026-12-02-scholar-jev-design.md  # Architectural specification
├── scholar_jev/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py                            # Main scholar-jev CLI entry point
│   ├── client.py                         # System-1 client + backend resolver
│   ├── bootstrap_9router.py              # 9router probe, installer, daemon starter
│   ├── gates.py                          # pick_skill, triage_search, screen, rubric
│   ├── doctor.py                         # End-to-end diagnostics
│   ├── installer.py                      # Cross-agent skill/hook/launcher manager
│   └── validators/
│       ├── __init__.py
│       ├── citations.py                  # Markdown/LaTeX vs .bib auditor
│       ├── claims.py                     # Raw CSV/JSON numeric claim verifier
│       └── thesis_consistency.py         # Skripsi Bab 1-5 / IMRaD alignment checker
├── skills/
│   ├── professor-research-mind/SKILL.md
│   ├── thesis-indonesia/SKILL.md
│   ├── literature-triage/SKILL.md
│   └── devil-reviewer/SKILL.md
├── hermes_plugin/hermes-scholar-jev/
│   ├── plugin.yaml
│   └── __init__.py
├── benchmarks/
│   ├── fixtures/skill_routing_en_id.jsonl
│   └── run_benchmark.py
└── tests/
    ├── test_client.py
    ├── test_gates.py
    ├── test_validators.py
    ├── test_installer_and_doctor.py
    └── test_cli_and_benchmark.py
```

---

## Troubleshooting & Uninstallation

- **Hermes Agent did not load the new plugin yet:** If `hermes gateway run` was already running before installation, restart it once (`hermes gateway restart`) so Hermes picks up `~/.hermes/plugins/hermes-scholar-jev` and `~/.hermes/.env`.
- **`scholar-jev` command not found in current shell:** Ensure `~/.local/bin` is in your `PATH`, or invoke `python3 -m scholar_jev ...` directly from the repo directory.
- **Forcing free Zen mode even if `9router` is configured:** Run with `SCHOLAR_JEV_PROVIDER=zen scholar-jev doctor`.
- **Existing unmanaged skill or launcher skipped:** `install.py` avoids overwriting files it did not create. Inspect `python3 install.py --check` first, or pass `--force` if you want `scholar-jev` to replace them cleanly.
- **Clean uninstallation:**

```bash
python3 install.py --uninstall
```

This removes `~/.local/bin/scholar-jev` (only if `# managed by scholar-jev`), removes `scholar-jev`-managed skills and Hermes plugin, and strips `<!-- scholar-jev:start --> ... <!-- scholar-jev:end -->` blocks while leaving your pre-existing rules intact.

---

## Documentation & License

- [Design Specification](docs/superpowers/specs/2026-12-02-scholar-jev-design.md)
- [MIT License](LICENSE)
