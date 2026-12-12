# Task MT-01S: Spec amendment text for CR-MT-01 (mountain travel)

MT-01 (`task/MT-01-mountain-travel`, `193887f`) implements CR-MT-01, which the owner
approved on 2026-12-12 (see `docs/spec/open-questions.md`, "CR-MT-01", including the
owner disposition). The frozen spec text was not amended. Under the source-of-truth order
(spec > ADR > product > code) the code now disagrees with the spec, so MT-01 cannot merge
until the spec says what the code does. This task writes that amendment, as a proposal
the owner signs. It changes no code.

## Brief

```text
Task ID / title: MT-01S — Spec amendment text for CR-MT-01
Spec baseline (commit SHA): 193887f (MT-01 result, on main 69a9ea8).
Executor: Codex CLI, gpt-6.3-astra, effort high. No sub-agents.
Gate 2: Claude Opus (reviews MT-01 and this amendment together). Gate 3: the owner signs
  the amended spec text.
Goal:
  1. Read CR-MT-01 and its owner disposition, the MT-01 card and Handoff, and the MT-01
     code (backend/src/living_island/world/v2/engine/relief.py and the other files in
     `git diff 69a9ea8...193887f`).
  2. Amend exactly the sections CR-MT-01 names: docs/spec/world-rules-v0.1.md §4.2 and §5,
     docs/spec/world-engine-v0.1.md §4 and §9, docs/spec/world-agent-protocol-v0.1.md §4.
     Plus any other spec line the MT-01 code contradicts (find them; for example the
     snapshot or map-identity sections, the starter-content spec if spring-ridge is a new
     content file, the decision-loop spec if move_to now picks a route by stamina band).
     Each amendment is the smallest text that states what MT-01 does: the elevation
     field bound to the static map and its identity, the uphill charge (positive
     elevation difference x map-supplied rate) in phase 5 on top of the moving tick, no
     refund downhill, the navigator choice by stamina band (low and critical economical;
     moderate, good, strong unchanged; frontier priced as level grass), the
     provisional demonstration rate of 40, and that worlds without an elevation layer
     keep the original costs and snapshot bytes. Mark each amended block
     "Amended by CR-MT-01 (2026-12-12), pending owner signature" and keep the old
     text's meaning for worlds without elevation.
  3. Mark CR-MT-01 in open-questions.md "Spec text drafted in MT-01S; awaiting owner
     signature" (do not mark it resolved).
  4. Handoff in this card: a table of every amended section with the old and new
     sentence(s), and every place you checked and left unchanged, with the reason.
Non-goals: no code or test change, no change to other CRs, no new rule beyond what
  MT-01's code and the owner disposition already state. If the code and the owner
  disposition disagree, do not pick: list it as an open question in the Handoff.
Allowed files: docs/spec/world-rules-v0.1.md, docs/spec/world-engine-v0.1.md,
  docs/spec/world-agent-protocol-v0.1.md, and only if the code contradicts them
  docs/spec/starter-content-v0.1.md and docs/spec/decision-loop-v0.1.md;
  docs/spec/open-questions.md (CR-MT-01 status line only); this card.
Acceptance:
  - Every amended sentence is traceable to a line of MT-01 code or the owner disposition
    (cite file:line in the Handoff table).
  - Behaviour for worlds without an elevation layer reads exactly as before.
  - Backend checks still pass unchanged (run ruff check, mypy src and pytest through
    `uv run --directory backend python ../scripts/pytest_run.py` to confirm nothing
    reads the spec files).
Open risks / deferred decisions:
  - Environment: remove DEEPSEEK_API_KEY first; never read .env; no live or paid call.
    LIVING_WORLD_TMP is F:\li-tmp.
  - Do not touch the MT-01, MT-02 or any other branch or worktree. Commit on
    task/MT-01S-spec-amendment and push it. No PR, no merge.
```

## Handoff
