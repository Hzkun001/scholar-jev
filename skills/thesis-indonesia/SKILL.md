---
name: thesis-indonesia
description: >-
  Structured end-to-end guide for Indonesian academic manuscripts (Skripsi, Tesis, Disertasi, and SINTA/Scopus
  articles) covering Bab 1-5 alignment, checkpoint prompts, bilingual abstracts, and thesis defense readiness.
  Triggers: skripsi, tesis, disertasi, bab 1, bab 2, bab 3, bab 4, bab 5, rumusan masalah, SINTA, sidang skripsi.
---

# Thesis & Skripsi Indonesia Workflow

Guide Indonesian academic writing from initial topic validation to defense readiness without sacrificing empirical rigor or hallucinating references.

## 1. Checkpoint Execution Discipline

Never generate an entire multi-chapter thesis in one shot. Save each milestone to disk and wait for brief user confirmation (`lanjut` or corrections) between checkpoints:
1. `01-proposal-ide.md` — First-Principles framing, `RM1..RMn`, Steel-Man & Pre-Mortem critique.
2. `02-matriks-literatur.md` — Thematic synthesis + verified citations/BibTeX (flag anything missing as `[BELUM TERVERIFIKASI]`).
3. `03-outline-metodologi.md` — Bab 1–5 outline with 1-to-1 trace between `RM` in Bab 1, method in Bab 3, and planned evidence in Bab 4.
4. `bab1.md` .. `bab5.md` — Sequential chapter drafting where Bab 4 reports exact numbers matching raw `.csv`/`.json` outputs.
5. `05-audit-sidang.md` — Deterministic validator output + Devil's Advocate defense Q&A + bilingual abstract (ID & EN).

## 2. Mandatory Structural & Integrity Checks

Before declaring any chapter or final thesis complete, run:
```bash
scholar-jev validate-thesis skripsi.md --mode skripsi
scholar-jev validate-citations skripsi.md --bib referensi.bib
scholar-jev validate-claims claims.json --base-dir ./data
```
Verify explicitly that:
- Every `RM1`, `RM2`, ... declared in Bab 1 is addressed in Bab 4 (Hasil dan Pembahasan) and answered in Bab 5 (Kesimpulan).
- No unhedged overclaiming phrases (`terbukti mutlak`, `selalu lebih unggul`, `100% akurat`) appear without empirical boundary conditions.
- No chapter introduces new empirical claims in Bab 5 that were not established in Bab 4.
