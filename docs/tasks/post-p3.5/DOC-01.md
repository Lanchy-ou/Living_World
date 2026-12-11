# Task DOC-01: Overview docs refresh after the post-P3.5 work

The overview documents still describe the state of late November. Since then the owner
chose a direction (2026-12-10), the clay viewer and asset work went through many merged
tasks, LR-02 to LR-04 ran the resident fixes and the paid pilots, and QX-01 chose two render
tiers. A new agent that reads `AGENTS.md` and `README.md` today learns none of this. On
2026-12-10 the owner asked for a docs-only refresh once LR-04 and FE-07 were merged; both
are merged now (LR-04 #105, FE-07 #102), and so is QX-01 (#106).

This task changes documentation only. It records what the merged cards, Gate 3 sections and
git history already say. It decides nothing and invents no status.

## Brief

```text
Task ID / title: DOC-01 — Overview docs refresh after the post-P3.5 work
Spec baseline (commit SHA): 2e43f55 (main after QX-01, #106).
Executor: Claude Code session. Gate 2: Claude Code (coordinator). Gate 3: the owner.
Goal: make the overview documents true for main at 2e43f55:
  1. `AGENTS.md` "Current phase and entry points" and `README.md` "Current phase and entry
     points": say what is current now. Keep the P3 and P3.5 paragraphs (shorten only if
     nothing is lost), replace "which the owner has not yet decided" with the owner's
     2026-12-10 direction, and add a short post-P3.5 paragraph: the clay viewer and asset
     work (plans and what is merged), the resident fixes and pilots (LR-02, LR-03, LR-04
     with its result in one or two sentences), the render tier decision (QX-01), and the
     next step (M15 sizing from OQ-LR04-1). Link the new card index (item 2). The two
     files may share wording but each must stand on its own.
  2. A new `docs/tasks/post-p3.5/README.md`: an index of every post-P3.5 card in that
     folder, grouped by plan or track (cleanup, display envelope and spec, viewer and UI,
     art and asset library, asset expansion, map and Watch, residents and pilots, quality).
     One row per card: ID (linked), title, status, and where it ended (PR number and merge
     commit, or "not merged" with the reason). Supporting files (`DE-01-proposal.md`,
     `DE-04a-inventory.md`, `QX-01-report.md`, `art-references.md`, `evidence/`) are
     listed under their card, not as cards. Take each status from the card's own Gate 3
     or Handoff and from `git log --merges --first-parent main`; where they disagree,
     report it in the Handoff and do not guess.
  3. `docs/plans/*.md` for the post-P3.5 plans (clay viewer, asset library, asset
     expansion, starter display): bring the "Status" line up to date (accepted when,
     which tasks are merged, what is left). Change no decision, number or task text in
     a plan's body; a short dated "Progress" note under the status is allowed.
  4. `docs/tasks/p3.5/P3.5-retrospective.md`: under §5, a short dated note that the owner
     chose this direction on 2026-12-10, and which steps are done (step 1 = LR-03, step 2 =
     LR-04, step 3 open). Do not rewrite the retrospective.
  5. `tools/blender/README.md`: the paragraph that says no production module reads the
     ART-05/ART-06 kits and Watch draws none of them is out of date after FE-07 and
     MAP-01. Say what Watch reads now, from the FE-07 and MAP-01 cards and the code on
     main; add the `lands` (ART-08) and `village` (ART-09) families if they are missing.
Non-goals: no change to `docs/spec/`, `docs/adr/`, `docs/product/`, code, tests, assets,
  generated files or any card other than this one. No new decisions. No cleanup of
  branches or worktrees.
Lane / depends on: docs; LR-04 #105, FE-07 #102, MAP-01 #101 and QX-01 #106 merged.
Allowed files: AGENTS.md, README.md, docs/tasks/post-p3.5/README.md (new),
  docs/tasks/post-p3.5/DOC-01.md, docs/plans/clay-viewer-plan-v0.1.md,
  docs/plans/asset-library-plan-v0.1.md, docs/plans/asset-expansion-plan-v0.1.md,
  docs/plans/starter-display-plan-v0.1.md, docs/tasks/p3.5/P3.5-retrospective.md,
  tools/blender/README.md.
Deliverables: the edits above, and a Handoff on this card.
Acceptance:
  - Every status, date, PR number and commit written comes from a card or git history on
    main; the Handoff lists any card whose status could not be settled.
  - Every relative link in the changed files resolves on the branch (check with a
    one-off script, not committed).
  - `git diff --name-only origin/main...HEAD` lists only allowed files.
  - Written in plain English, in the style of the files being edited.
Verification commands: the link check above; `pnpm --dir frontend install
  --frozen-lockfile` then `pnpm --dir frontend run test` (one frontend test reads an
  assets README); backend and contract checks are NOT_RUN unless a file they read changes.
Open risks / deferred decisions: the owner's main checkout (E:\桌面\Living_World) is behind
  main and holds untracked old copies of some cards; read only the branch (it is cut from
  origin/main), never that checkout. Cards whose work ended without a merge (parked or
  superseded) are indexed with that status, taken from the card.
```
