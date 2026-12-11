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

## Handoff

### What changed

Documentation only, in the card's allowed files. Facts come from the cards on this branch
(cut from `origin/main` `2e43f55`) and from `git log --merges --first-parent origin/main`
after `git fetch origin`.

1. **`AGENTS.md`.** "Current phase and entry points": the retrospective sentence now gives
   the owner's 2026-12-10 direction (LR-03, then LR-04, then M15 sizing) in place of "which
   the owner has not yet decided". The viewer paragraph became a post-P3.5 section: a link
   to the new card index, then four bullets (clay viewer and `display/0.3`; assets and
   kits, with what Watch draws; LR-02 to LR-04 with LR-04's result; QX-01's render tiers)
   and the next step (M15 sizing from OQ-LR04-1). The P3 and P3.5 paragraphs are unchanged.
2. **`README.md`.** "Current phase and entry points": the owner's direction after the
   retrospective link, and a post-P3.5 paragraph with its own entry links (card index, the
   four plans, the `display/0.2` and `display/0.3` specs, LR-04, the QX-01 report). It
   stands on its own and shares facts, not sentences, with `AGENTS.md`.
3. **`docs/tasks/post-p3.5/README.md` (new).** The four plans with their PRs, then every
   card in the folder (45 cards, this one included) in eight groups: cleanup and
   documentation, display envelope and specification, viewer and UI, art and asset
   library, asset expansion, map and Watch, residents and pilots, quality. Each row has the
   linked ID, the card's title, its status and where it ended (PR and merge commit, with
   date). `DE-01-proposal.md`, `DE-04a-inventory.md`, `art-references.md` and
   `QX-01-report.md` are listed in their card's row; `evidence/` has its own short section.
4. **Plans.** A dated "Progress (2026-12-11)" note under the Status line of the clay viewer,
   asset library, starter display and asset expansion plans: what is merged (with PRs),
   when the owner signed, and what is left. No body text, decision or number changed.
5. **`docs/tasks/p3.5/P3.5-retrospective.md`.** A dated note at the top of §5: the owner
   chose the direction on 2026-12-10; step 1 is LR-03 (#100), step 2 is LR-04 (#105),
   step 3 is open with OQ-LR04-1 as its input; step 4's v1 removal was CL-01 (#74). The
   rest of the retrospective is unchanged.
6. **`tools/blender/README.md`.** The intro now lists `island.glb` among the production
   files and all four specimen families. A new "Island scatter" section says what Watch
   reads after FE-07. The kits section replaces "No production module reads them, so Watch
   draws none of them" with the four dev-only kits, the rule of asset-expansion-plan §2
   item 5, the MAP-01 map page, and the open ART-06 question limited to town pieces. New
   "Lands" (ART-08) and "Village" (ART-09) sections follow the style of "Biomes" and
   "Town". This settles FE-07's open question 1.

Commits: `b1dbafb` (index), `bd7933b` (AGENTS.md), `006dd53` (README.md), `9058544`
(plans), `c7b0673` (retrospective), `ccca655` (Blender README), and the commit that adds
this Handoff.

### Commands and results

- `git fetch origin`; `git log --merges --first-parent origin/main`: PRs #74 to #106 read
  for merge commits and dates; `git log --first-parent origin/main -- <card>` for the PR
  that landed each card.
- One-off relative-link check (Python, kept in the session scratchpad, not committed) over
  the changed Markdown files, files and heading anchors: 158 links in 10 files, 0 bad.
- `git diff --name-only origin/main...HEAD`: `AGENTS.md`, `README.md`, the four plans,
  `docs/tasks/p3.5/P3.5-retrospective.md`, `docs/tasks/post-p3.5/DOC-01.md`,
  `docs/tasks/post-p3.5/README.md`, `tools/blender/README.md`. All allowed.
- `pnpm --dir frontend install --frozen-lockfile`: exit 0.
- `pnpm --dir frontend run test`, first run: 301 tests, 298 pass, 1 fail, 2 skipped. The
  failure is `CV-T12 production CSS and JS refer only ...` (`clay-origin.test.mjs`), which
  reads `frontend/dist/assets/` and found no build in this fresh worktree.
- `pnpm --dir frontend build` (exit 0), then `pnpm --dir frontend run test` again: 301 tests,
  301 pass, 0 fail, 0 skipped. This is the order CI uses.
- No backend or contract file and no file they read changed (checked with a search of
  `backend/` and `frontend/tests/` for the edited paths); backend and contract checks are
  `NOT_RUN`.

### Deviations

1. `AGENTS.md` "Project" section, outside "Current phase": the spec list gains
   `display-envelope-v0.3.md` and the plan list gains the asset library, starter display
   and asset expansion plans. Both were facts the refresh would otherwise leave untrue;
   the file is allowed. Revert these two lines if Gate 2 wants the edit kept to the one
   section.
2. The plans' "Status" lines themselves are unchanged (they record when each plan was
   proposed or accepted); the update is the dated Progress note the card allows under each.
3. The verification needed `pnpm --dir frontend build` before `test` (above).

### Open questions

Statuses that the sources do not settle in one place. The index records what each source
says and guesses nothing:

1. Most cards' "Required fields" still say `READY_FOR_REVIEW`, and a later Gate 2 or Gate 3
   section on the same card records the outcome. The index uses the later section and says
   so in its introduction.
2. **SL-01** has no Gate 2 section. Its status in the index comes from ART-00 (direction A
   kept as a record only).
3. **LAND-01** and **CL-01**: each card leaves the merge to the owner's go-ahead or review
   and records no signature; git shows both merged (#76, #74). The index gives the card's
   own status and the merge.
4. **DE-03, DE-04b, FE-01 to FE-05, ART-02, ART-03, ART-04, CH-03, LIB-01** record Gate 2
   only. Their plans put the owner's Gate 3 at a milestone or a look (ACC-01 for the clay
   viewer plan) or not at all (DE-04b); the index says "Gate 2 PASS" and the merge.
5. The study cards (SL-01 to INT-01, ART-00, ART-01, SPEC-01, SPEC-01R, CH-00, CH-01) have
   no PR of their own; they landed in LAND-01's squashed commit (#76, `1105398`).
6. **LR-04**'s title says "one game day"; the owner set the horizon to two game days per arm
   at the checkpoint (2026-12-10). The index keeps the card's title; the overview texts say
   two game days.
7. The clay viewer plan has no recorded acceptance date (its Status says "proposed ... on
   2026-11-30"). Its Progress note records the Gate 3 signature at ACC-01 (2026-12-08)
   instead.
8. **QX-01**: only the card, report and evidence are merged; the study code stays on
   `task/QX-01-render-quality-study` (from the card's Gate 3). Indexed as such.

Not reviewed (outside this card): the rest of `README.md` (for example "Inspect the
replay") and the P3.5 plan's own status lines.

### Required fields

1. `base_commit` / `result_commit`: `2e43f55` (card at `092630c`) / the commit that records
   this Handoff on `task/DOC-01-overview-refresh`.
2. `status`: `READY_FOR_REVIEW`
3. `scope_changed`: no (see Deviation 1 for two factual lines in `AGENTS.md` "Project").
4. `human_interventions`: 0.
5. `rework_rounds`: 0.
6. `verification`: link check 158 links, 0 bad; scope check lists only allowed files;
   `pnpm --dir frontend install --frozen-lockfile` exit 0; `pnpm --dir frontend build`
   exit 0; `pnpm --dir frontend run test` 301 of 301 after the build (298 of 301 before
   it, the one failure needing `dist/`); backend and contract `NOT_RUN` (no file they
   read changed).
7. `open_questions`: the status notes above (items 1 to 8); nothing new for
   `docs/spec/open-questions.md`.

## Gate 2 review

Reviewer: coordinator (Claude Code, Opus 5.5), 2026-12-11. Reviewed `018e067`.

**Verdict: PASS.**

- **Scope:** `git diff --name-only origin/main...HEAD` lists only allowed files (10). No
  spec, ADR, product, code or asset file changed.
- **Card index:** a script compared every one of the 45 rows' PR numbers and merge commits
  with `git log --merges --first-parent origin/main`. 31 rows match their own task branch's
  merge. The other 14 (DE-01 and the studies SL-01 to INT-01, ART-00, ART-01, SPEC-01,
  SPEC-01R, CH-00, CH-01) list #75 or #76. `git merge-base --is-ancestor` confirms that the
  commits adding those cards first reach main in #75 (`14d67c6`, DE-01) and #76
  (`1105398`, the rest).
- **Facts in the overviews:** LR-04 (CNY 4.83 of 20, tick 222, 15.6%, two game days per
  arm), QX-01 (both tiers, no occlusion, 400,000 kept), LR-02 (CNY 0.89) and the
  2026-12-10 direction agree with the cards' Gate 3 sections. `island.glb` is in
  `frontend/public/clay/` and `render3d/stage.ts` loads it beside `props.glb`, as the
  Blender README now says.
- **Links:** an independent one-off check found 154 relative links in the changed files,
  0 broken.
- **Deviation 1 accepted:** the two factual lines in the "Project" section of `AGENTS.md`
  (the `display/0.3` spec and the newer plans) were stale for the same reason; keeping them
  is within the allowed file.
- **Open questions:** the eight status notes are recorded faithfully and need no change
  before merge. Items 3 and 4 (merged cards without a recorded owner signature) are
  history, not open work.

## Gate 3

Signed by the owner on 2026-12-11, through the coordinator ("签收，合并"). The owner
accepts the refreshed overviews, the card index and the dated notes as reviewed at Gate 2,
including the two lines in the "Project" section of `AGENTS.md`.
