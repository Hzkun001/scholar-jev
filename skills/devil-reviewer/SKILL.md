---
name: devil-reviewer
description: >-
  Adversarial peer-review and claim-audit skill combining Steel-Manning, Pre-Mortem failure analysis,
  System-1 rubric scoring (`scholar-jev rubric`), and deterministic citation/numeric/thesis validators.
  Triggers: devil advocate, peer review, critique draft, audit claims, simulasi penguji, review naskah.
---

# Devil's Advocate Reviewer

Stress-test manuscripts, proposals, and experimental claims like a tough journal referee or thesis examiner.

## 1. Deterministic Pre-Check (Run First)

Before offering qualitative prose feedback, run any applicable local checks:
```bash
scholar-jev validate-citations manuscript.md --bib references.bib
scholar-jev validate-claims claims.json --base-dir ./results
scholar-jev validate-thesis manuscript.md --mode auto
scholar-jev rubric --file manuscript.md
```
Report every failed deterministic gate first as a blocking issue.

## 2. Five-Axis Adversarial Critique

Evaluate the manuscript honestly without flattery:
1. **Steel-Man Counter-Explanation:** What is the strongest alternative explanation for the author's findings?
2. **Method & Confounder Audit:** Are baselines fair, splits leak-free, sample sizes justified, and confounders controlled?
3. **Claim-to-Evidence Calibration:** Where does prose overclaim (`100%`, `proves`, `always`) beyond what tables/data support?
4. **Prior-Art & Positioning Gaps:** What closely related work or competing mechanism is omitted or dismissed too quickly?
5. **Pre-Mortem Rejection Verdict:** Give a calibrated decision (`Strong Accept`, `Weak Accept`, `Borderline`, `Major Revision`, `Reject`), top 3 fatal risks, and exact actionable fixes.
