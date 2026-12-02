---
name: literature-triage
description: >-
  Protocol-driven literature search triage and title/abstract screening powered by System-1 Jev
  (`scholar-jev search`, `scholar-jev screen`) plus deterministic BibTeX verification (`validate-citations`).
  Triggers: literature search, screen abstracts, tinjauan pustaka, PRISMA screening, filter papers, bibtex audit.
---

# Literature Triage & Screening

Combine fast System-1 Jev filtering with disciplined System-2 thematic synthesis.

## 1. Search Triage Loop

1. Run breadth queries across primary academic sources (OpenAlex, arXiv, PubMed, Semantic Scholar, or local Zotero exports).
2. Pipe candidate search results and follow-up queries to `scholar-jev search` so System-1 scores relevance (`0.0–1.0`), blocks prompt-injection strings inside fetched pages, and advises whether current evidence is sufficient (`sufficient: true/false`).
3. Only read full text for top-ranked clean results; iterate depth queries until saturation.

## 2. Title & Abstract Screening

When screening a batch of candidate studies against explicit inclusion/exclusion rules:
1. Write explicit inclusion and exclusion criteria first (population/domain, intervention/method, comparator, outcome, study design, date window).
2. Run `scholar-jev screen --input records.json` to classify studies into `include`, `maybe`, and `exclude` with calibrated `include_prob`.
3. Inspect all `include` and `maybe` records in System-2 before finalizing the included corpus; keep exclusion counts auditable for PRISMA reporting.

## 3. Bibliography Integrity

Never emit BibTeX entries from memory. Always verify keys against the project's `.bib` file with:
```bash
scholar-jev validate-citations draft.md --bib references.bib
```
