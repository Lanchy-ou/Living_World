# Task LAND-01: Land the signed viewer design on main

## Brief

```text
Task ID / title: LAND-01 — Land the clay viewer specification, ADR, study cards and demos
Spec baseline (commit SHA): 14d67c6 (main after PR #75)
Goal / non-goals:
  Goal: bring the owner-signed SPEC-01 documents and the reviewed art and UI studies to main
  as one squashed commit, so wave 1 of the clay viewer plan can branch from main.
  Content: docs/spec/frontend-design-v0.2.md, ADR 0015, ADR 0005 marked superseded, the
  study and decision cards (SL-01 to INT-01, DE-01, SPEC-01, SPEC-01R, DE-03, art
  references), demos/visual-demos/ (study code, Blender scripts and GLBs), text evidence
  (measurements, capture scripts, prompts), the clay viewer plan, the wave 1 cards
  (FE-00, ASSET-01, FE-01) and an AGENTS.md pointer.
  Non-goals: product code; the study screenshots (kept locally, see evidence/README.md).
Lane / depends on: owner Gate 3 on SPEC-01 and DE-02 (2026-11-30).
Executor: Claude Code (mechanical landing of reviewed work). Gate 2: each landed task
  already passed its own Gate 2; the owner reviews this pull request.
Allowed files: docs/spec/frontend-design-v0.2.md, docs/adr/0005-*.md, docs/adr/0015-*.md,
  docs/tasks/post-p3.5/**, docs/plans/clay-viewer-plan-v0.1.md, demos/**, AGENTS.md
Acceptance: no file outside the allowed list; DE-02 files on main unchanged; full CI passes.
Verification commands: the AGENTS.md backend, frontend and contract commands (CI).
```

## Handoff

### What changed

Squashed `task/SPEC-01-frontend-design-v0.2` (`55bed68`) merged with
`task/INT-01-integrated-viewer` (`724ce2c`), tagged locally as `viewer-studies-2026-11-30`
(`f8ffb55`). The one conflict, `docs/tasks/post-p3.5/DE-02.md`, kept `main`'s executed
card. `docs/spec/open-questions.md` and `display-envelope-v0.2.md` equal `main`. The 212
study screenshots (67.8 MB) were left out.

### Required fields

1. `base_commit` / `result_commit`: `14d67c6` / the commit that records this handoff.
2. `status`: READY_FOR_REVIEW (owner reviews the pull request).
3. `scope_changed`: no.
4. `human_interventions`: owner signatures on SPEC-01 and DE-02.
5. `rework_rounds`: 0.
6. `verification`: CI on the pull request.
7. `open_questions`: whether a small curated set of screenshots should also land.
