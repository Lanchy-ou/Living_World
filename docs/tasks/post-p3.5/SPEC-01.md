# Task SPEC-01: Production UI specification v0.2 and ADR 0015

## Brief

```text
Task ID / title: SPEC-01 — Frontend design specification v0.2 (clay viewer) and ADR 0015
Spec baseline (commit SHA): 10808b0 on task/ART-01-wave3-base
Goal / non-goals:
  Goal: turn the owner's art, UI, typography and data decisions of 2026-11-29/30 into the
  specification that the production viewer is built against, and record the rendering
  decision that replaces ADR 0005.
  Non-goals: code; the display envelope wire format (DE-02 writes
  docs/spec/display-envelope-v0.2.md); editing frontend-design-v0.1.md or ADR 0005 beyond
  marking 0005 superseded once the owner accepts 0015.
Lane / depends on: viewer overhaul; depends on ART-00, ART-01, DE-01 decisions; INT-01
  evidence is folded in when it is accepted.
Executor: Claude Code (owner request, 2026-11-30). Reviewer: Codex, which did not
  write the draft (SPEC-01R), then the owner (Gate 3).
Allowed files:
  docs/spec/frontend-design-v0.2.md (new)
  docs/adr/0015-frontend-rendering-v2.md (new)
  docs/spec/open-questions.md (append only)
  this card
Deliverables: the two documents as drafts with a numbered owner-decision list.
Acceptance: every decision recorded in ART-00, ART-01 and the DE-01 owner decisions
  appears in the spec or the ADR, with its source; nothing contradicts a frozen spec
  without saying so and naming the change path; open items are listed, not invented.
Verification commands: none (documents only); reviewers read against the sources.
Open risks: INT-01 may change details (collision rule, motion, font bytes, frame rate).
```

## Handoff

### What changed

- `docs/spec/frontend-design-v0.2.md` (new): the clay viewer specification. Draft
  `7c876e7`, INT-01 evidence and the owner's D1–D8 folded in at `79ce851`, revised at
  `ba6d615` after the independent review SPEC-01R (13 findings, all addressed; the author
  response is in `SPEC-01R.md`). D9 (seek-bar marks) arose from the review.
- `docs/adr/0015-frontend-rendering-v2.md` (new): Three.js, DOM text, deterministic Blender
  GLB assets, bundled OFL fonts, the performance budget. `docs/adr/0005-frontend-rendering.md`
  is marked superseded, as the brief allows.
- `docs/spec/open-questions.md`: no SPEC-01 entry; OQ-DE-01-1 arrived with DE-01.

### Open questions

None blocking. The production budget (CV-T09) and the real-run check (CV-T15) are measured by
later tasks; need thresholds arrive with DE-03.

### Owner decisions and Gate 3 (2026-11-30)

The owner decided D1–D8 as proposed, then D9 as proposed (Watch shows seek-bar marks up to the
current tick only; Debug shows the whole run's index), and signed the specification and
ADR 0015 at Gate 3. Status set to frozen and accepted.

### Required fields

1. `base_commit` / `result_commit`: `10808b0` / the commit that records this handoff on
   `task/SPEC-01-frontend-design-v0.2`.
2. `status`: accepted (owner, Gate 3, 2026-11-30).
3. `scope_changed`: no. ADR 0005 was marked superseded as the brief allows.
4. `human_interventions`: owner decisions D1–D9 and the Gate 3 signature.
5. `rework_rounds`: 1 (SPEC-01R: changes required, 9 blocking and 4 suggestions).
6. `verification`: documents only. Gate 2 by Codex (SPEC-01R) against the sources; the
   revision was checked by the author against each finding.
7. `open_questions`: none for this task.
