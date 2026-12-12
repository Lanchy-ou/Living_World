# Task MT-02S: Spec amendment text for CR-MT-02 (terrain in Watch)

MT-02 (`task/MT-02-watch-relief`) adds an opt-in `terrain/0.1` file that Watch accepts
and draws with relief. Gate 2 (Claude Opus, 2026-12-12) found that this is a spec
change: it widens the frozen version list in `display-envelope-v0.3.md` §7 and
contradicts `frontend-design-v0.2.md` §2.1 ("The island top is flat (maps have no
heights)") and §4.1 ("a deterministic function of `map.rows`"). Under the
source-of-truth order the spec must say what the code does before MT-02 can merge.
This task writes that amendment as a proposal the owner signs. It changes no code.

## Brief

```text
Task ID / title: MT-02S — Spec amendment text for CR-MT-02
Spec baseline (commit SHA): 714ef33 (MT-02 6de9b89 merged with main ab579db).
Executor: Codex CLI, gpt-6.3-astra, effort high. No sub-agents.
Gate 2: Claude Opus (re-checks MT-02 and this amendment together). Gate 3: the owner
  signs the amended spec text.
Goal:
  1. Read CR-MT-02 (end of docs/spec/open-questions.md), the MT-02 card and Handoff,
     and the MT-02 code (`git diff 193887f..6de9b89`): the terrain schema and export
     (backend display terrain module and tests), frontend/src/replay/validate.ts,
     loader.ts, render3d/relief.ts, surface.ts, residents/slope.ts, camera.ts,
     PlaybackBar.tsx, WatchShell.tsx.
  2. Amend the passages MT-02 contradicts:
     - docs/spec/display-envelope-v0.3.md §7 (Versions): Watch also reads the opt-in
       terrain/0.1 file that encloses an unchanged display/0.3 projection; state the
       refusal behaviour the code implements for a bad terrain file.
     - docs/spec/frontend-design-v0.2.md §2.1 and §4.1: flat stays the rule for files
       without relief; with a validated terrain/0.1 file the ground follows the recorded
       integer elevations at the display scale of 0.42 tile units per level
       (provisional), feet, props, shadows and an explicitly followed camera follow the
       ground, and Debug stays a tile view.
     - Any other spec line the MT-02 code contradicts (find them: e.g. the guided
       "Follow Ella uphill" example opening in Close with follow on, playback advancing
       at most once per animation frame in terrain Watch, the frontend-design opening
       rules in §3.1). Smallest text that states what the code does.
     Mark each amended block "Amended by CR-MT-02 (2026-12-12), pending owner
     signature". Behaviour for files without relief must read exactly as before.
  3. Mark CR-MT-02 in open-questions.md "Spec text drafted in MT-02S; awaiting owner
     signature" (status line only; do not mark it resolved).
  4. Handoff in this card: a table of every amended section with old and new
     sentence(s) and the file:line in MT-02 code that each new sentence traces to, plus
     every place you checked and left unchanged, with the reason.
Non-goals: no code or test change, no change to other CRs, no new rule or number beyond
  what MT-02's code and CR-MT-02 already state. If they disagree, list it as an open
  question; do not pick.
Allowed files: docs/spec/display-envelope-v0.3.md, docs/spec/frontend-design-v0.2.md,
  and only if the code contradicts them other docs/spec/*.md files (say why);
  docs/spec/open-questions.md (CR-MT-02 status line only); this card.
Acceptance:
  - Every amended sentence traces to MT-02 code or CR-MT-02 (file:line in the table).
  - Behaviour for files without relief reads exactly as before.
  - Frontend `pnpm --dir frontend run test:schema` and backend pytest still pass
    (confirm nothing parses the spec files).
Open risks / deferred decisions:
  - Environment: remove DEEPSEEK_API_KEY first; never read .env; no live or paid call.
    LIVING_WORLD_TMP is F:\li-tmp, UV_CACHE_DIR is F:\uv-cache.
  - A parallel task is fixing MT-02 code in another worktree. Touch no code, no
    frontend or backend file, no other branch or worktree. Commit on
    task/MT-02S-spec-amendment and push it. No PR, no merge.
```
