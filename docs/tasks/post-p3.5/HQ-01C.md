# Task HQ-01C: Shore Cottage candidate C, stylised game art

Read [the HQ plan](HQ-plan.md) first. Baseline: VIS-10 `shore_cottage` (unchanged).
The three candidates (A, B, C) must differ in structure, form logic and production method.

## Brief

```text
Task ID / title: HQ-01C — Shore Cottage candidate C: stylised game art
Spec baseline (commit SHA): task/HQ-base (main after MT-02, plus the HQ cards).
Executor: Codex CLI, gpt-6.3-astra, effort ultra. Sub-agents allowed (gpt-6.3-astra).
Goal: build, from scratch, the highest-quality Shore Cottage you can with the approach
  below, then show how much of it survives in real time. Answer the plan's core
  question for this approach: with no budget, how fine can this cottage get?
Approach (C): Design-led stylised game art. Start from shape language and silhouette (confident, slightly exaggerated proportions, chunky readable parts, clear primary/secondary/tertiary forms) designed to read at Map and Mid first. Model mid-poly with crisp bevelled edges and authored normals, and carry fine detail with trim sheets and a small texture atlas made in Blender (tile courses, wood grain, plaster, stone), plus baked cavity and gradient lighting in the clay palette. Few materials and draw calls by design. Map stop is an authored icon-like model, not a decimation.
Work like an artist, not a parameter tuner:
  1. Research first: study high-quality Blender miniatures, handmade clay and scale
     models, stylised 3D buildings, miniature photography and AI-driven Blender work
     (the plan names the two X references). Write down what makes them read as precise
     and what transfers to this approach. Keep our design original; copy no one's work.
  2. Design: a short art brief (proportion, silhouette, shape language, materials per
     part, controlled irregularity and hand-made marks, restrained life details) and
     design references (blockout renders from front, side, three-quarter and top;
     sketches rendered from Blender are fine). Keep the baseline's 3 x 2 footprint,
     anchor and role (a small seaside cottage in Copper Cove).
  3. Build in `tools/blender/quality/hq01c/` as deterministic Blender 5.2.5 headless
     scripts (seeded). Cover: overall proportion and silhouette; tiles with real
     thickness, gaps and overlap (or the approach's equivalent); ridge, eaves and
     verge trims; roof-wall junction; beams, posts, boards; windows with frames,
     sills, shutters and depth; door; chimney structure and material; step and ground
     contact; a few restrained life details. Edges must suit each material: soft face
     for clay skin, crisp but rounded stone, square bevelled timber, thick tiles.
     Judge smoothing, bevels, hard edges and weighted normals by rendered results.
  4. Iterate at least three rounds: render through the rig, critique in writing
     against the owner's complaints (blurred shapes, unclear part borders, over-rounded
     forms, mushy roof, plastic look, nothing to see up close), change, re-render. Keep
     each round's images (WebP) and critique in the evidence folder.
  5. Level A (art ceiling): Cycles renders, no budget.
  6. Level B (real-time ceiling): export GLB(s) for Three.js as faithful as possible
     (textures allowed: colour, normal, roughness, AO; state sizes). Record the gap to
     level A and the technical reason for each loss.
  7. Distances: design Close, Mid and Map deliberately (Mid is the main viewing
     distance; do not rely on blind decimation). Show what each stop keeps.
  8. Level C first look: with the HQ-00 page, measure 1, 12 and 48 copies (triangles,
     draw calls, fps, frame time, memory, GLB bytes, load time) and propose a budget.
Rig: HQ-00 (branch task/HQ-00-quality-rig) is building the shared rig in parallel.
  Do your research, design and first builds now. When the card
  docs/tasks/post-p3.5/HQ-00.md on that branch shows "RIG READY <sha>", merge
  origin/task/HQ-00-quality-rig into your branch and use the rig for all evidence.
  Until then use your own interim renders. All final evidence must come from the rig.
Evidence: the plan's ten-item set, each paired with the baseline at the same camera,
  light and resolution, plus the round-by-round images. Change one factor at a time
  when comparing. No camera, light, framing or post change may hide a model problem.
Deliverables: scripts; frontend/specimens/quality/hq01c/manifest.json + GLBs/textures
  (contract in the plan, at most 40 MB); evidence WebPs (at most 15 MB) in
  docs/tasks/post-p3.5/evidence/HQ-01C/; a report docs/tasks/post-p3.5/HQ-01C-report.md
  (research notes, art brief, rounds, A/B/C results, measured numbers, gaps, what worked
  and what did not, a recommendation for phase 2 with this approach, and your honest
  comparison with the baseline). Large files stay in F:\li-tmp\hq\HQ-01C\ (listed).
Non-goals: no production asset, default build, Watch default, world logic or protocol
  change; no edit to existing kit files (import shared helpers read-only if useful);
  no edit to other HQ tasks' folders.
Allowed files: tools/blender/quality/hq01c/**, frontend/specimens/quality/hq01c/**,
  docs/tasks/post-p3.5/evidence/HQ-01C/**, docs/tasks/post-p3.5/HQ-01C-report.md, this card.
  After merging the rig: nothing in the rig's own files.
Acceptance: the build reproduces from the scripts; the manifest loads in the HQ-00 page;
  the evidence set is complete and controlled; the report states measured numbers and
  the A-to-B gap; frontend CI still passes if you touched nothing outside your folders.
Environment: see the plan (no DEEPSEEK key, no .env, no paid call, no installs or MCP
  servers without approval; report what you would install and why). GPU is shared with
  other HQ tasks: iterate with low Cycles samples, render finals denoised.
  Commit on task/HQ-01C-stylised and push often. No PR, no merge.
```

## Handoff

### What changed

[Mackerel House report and paired gallery](HQ-01C-report.md) ·
[runtime Mid](evidence/HQ-01C/three-material-mid-day.webp) ·
[Cycles Close](evidence/HQ-01C/cycles-material-close-day.webp) ·
[Copper Cove](evidence/HQ-01C/cove-material-close-day.webp)

Built a new 3 × 2 fisher's cottage with a projecting gable, overlapping
cut slates, enamel sign and an original painted trim atlas. Added a seeded
Blender builder, export checks and plate preparation in
`tools/blender/quality/hq01c/`. The three authored GLBs in
`frontend/specimens/quality/hq01c/` total 9,108,424 bytes. Close, Mid and Map
use 46,452 / 6,692 / 540 triangles per house and two draws each. The 71 WebPs
total 14,550,178 bytes. Kept VIS-10, Watch, kit files and the shared rig intact.
Merged HQ-00 after its ready marker and included its capture and contention
updates through `e65bea7`. All candidate changes are confined to this card's
allowlist relative to that rig commit.

### Commands and results

The [reproduction commands](HQ-01C-report.md#reproduction) give the complete
invocations. The following checks exited 0.

- Blender 5.2.5 `-b --factory-startup -t 1 --python-exit-code 1` with
  `hq01c/build.py`, seed 73, twice. `python tools/blender/quality/hq01c/check.py
  frontend/specimens/quality/hq01c F:/li-tmp/hq/HQ-01C/trim` matched the manifest
  and all GLBs byte for byte. Six PNGs decoded. No collapsed triangles,
  reversed faces or bad tangents remained.
- `sketch.py` and HQ-00 `rig/render.py` produced four paired design views,
  four rounds at five samples and 21 final pairs at 64 denoised samples.
  The final Close views were regenerated after the half-slate repair.
- `python frontend/tests/quality-capture.py --candidate hq01c` on the local
  comparison page produced 36 stop/context pairs, six inspection pairs and
  18 six-second grid windows. Timing status **CONTENDED**, provisional only.
  The 48-copy Mid scene measured 335,298 triangles and 100 calls including
  Ella and the floor. The full results are in the report.
- `python tools/blender/quality/hq01c/plates.py` for `studies`, `cycles`
  and `three`. Verified all 84 source RGB hashes, 52 exact crop halves,
  42 final Blender PNGs, 71 decodable WebPs, report links and grid rows.
- From `frontend`, using the scratch cache hook `node-checks/store.mjs`,
  `node --import <hook> tests/replay-schema.smoke.mjs` passed 24 checks.
  `node --import <hook> --test --test-concurrency=1 <test-files.txt entries>`
  passed 296 tests in 38 files including all three HQ-00 cases.
  `node --test --test-name-pattern="CV-T12 catches" tests/clay-origin.test.mjs`
  passed one additional test. `node <scratch>/node-checks/typecheck.mjs`
  used the TypeScript 6.0.3 compiler API with both existing configs and
  reported zero diagnostics. `git diff --check` passed.

### Deviations

The user prohibited new installs. This worktree had no frontend dependencies
installed. A loopback server in scratch served the HQ-00 page with in-memory
TypeScript processing and the existing, hash-checked pnpm cache. No packages
were installed. These checks do not establish full frontend CI. Lint, the
production build, eight Vite-dependent test files and one dist-dependent
case were NOT_RUN. The normal pnpm jobs remain for CI. No backend, contract,
live or paid model run. The two X references were available as captions and
the coordinator's review only.

The app restarted during rendering. I checked the surviving files, resumed
the missing views and applied the owner's instruction to leave idle timings
to the coordinator. Larger outputs are under `F:\li-tmp\hq\HQ-01C\`.
`art/` and `base/` contain the final PNGs. `runtime/` and `detail/` hold
the lossless Chrome pairs. `grid-CONTENDED/measurements.json` records the
one provisional pass. `ship/` and `trim/` contain final maps and the repeat
build. `design/`, `b5/`, `r1/` through `r4/`, `cut1/` through `cut4/`,
`studio-test/`, `final/`, `repeat/`, `oneA/`, `oneB/`, `check/` and
`estimate/` are studies or intermediate checks. The earlier folder named
`final/` predates the half-slate repair. Use the checked-in GLBs for review.
`serve.mjs`, `low.py`, `node-checks/` and the logs retain the local setup.

### Open questions

Does the owner want this much saturation and roof detail across a village,
or only on selected houses? The coordinator's idle-GPU pass and a mixed
scene test are needed before adopting a delivery budget.

### Required fields

1. `base_commit` / `result_commit` — `a12a390d0c193558deb9e62701faab466da05f1b`
   / `50785b017aba406539c2ef93d0674c4b8df6d548` (complete result before this handoff).
2. `status` — `READY_FOR_REVIEW`. Independent Gate 2 and owner selection pending.
3. `scope_changed` — no. The owner clarified shared-GPU timing validity.
4. `human_interventions` — one restart and timing clarification from the owner.
5. `rework_rounds` — four visual revisions after the initial rig render,
   covering joinery, materials, occupation and contact/LOD corrections,
   followed by one geometry audit repair.
6. `verification` — exit 0 for the checks above. 297 Node tests and 24 schema
   checks passed. Remaining CI items and idle timing are NOT_RUN as listed.
7. `open_questions` — village-wide contrast, owner choice and mixed-scene
   performance after the idle pass.

## Gate 2 (Claude Opus, 2026-12-12)

Verdict: **PASS**, no blocking items. Reviewed at `9b4f6ba`.

- Scope: all task commits touch only the allowed hq01c paths; other files arrived through
  the HQ-00 merges and equal the rig at `e65bea7`. No `.blend` or EXR; production build
  unchanged. GLBs 9.11 MB, WebP 14.55 MB (within caps, 0.45 MB headroom).
- Reproducibility: rebuild with seed 73 gives SHA-256 identical GLBs and manifest.
- Manifest: 46,452 / 6,692 / 540 triangles confirmed (two primitives per stop); footprint
  3 x 2; ground at y = 0. Mid and Map are authored (`b.close`, `b.icon` branches).
- Evidence: checked pairs match camera, light and resolution; between rounds only the
  candidate changes; timings labelled CONTENDED; all ten plan items present.
- Frontend CI (supersedes the Handoff's NOT_RUN): lint 0 errors, typecheck, build,
  test:schema 24, test 353/353. `quality.html` loads `hq01c` with no errors (46,452
  triangles per house, 6 calls).
- Nits: the Copper Cove table does not say it is Three.js only; round-study baseline halves
  are re-renders (noise-level differences); the Handoff's "297 Node tests" is stale; Map
  keeps an unused `TEXCOORD_0`.

Merge waits for the HQ-00 rig's own Gate 2. Gate 3 (owner's choice) is pending.

### Merge note (coordinator, 2026-12-13)

This branch now carries the fixed HQ-00 rig (Gate 2 PASS at `c3df133`). The Three.js
pairs in this task's evidence were captured before that fix, when the baseline subject was
drawn with its glTF material instead of Watch's `clayMaterial()`. Their baseline halves
look plainer than Watch, so surface comparisons are overstated. Geometry, silhouette and
roof structure comparisons are unaffected. The HQ-00 Handoff ("Gate 2 fixes") lists the
affected images. The owner chose the hybrid direction (HQ-04), which re-captures against
the fixed baseline.
