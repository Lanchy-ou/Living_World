# Task HQ-01B: Shore Cottage candidate B, sculpt and bake

Read [the HQ plan](HQ-plan.md) first. Baseline: VIS-10 `shore_cottage` (unchanged).
The three candidates (A, B, C) must differ in structure, form logic and production method.

## Brief

```text
Task ID / title: HQ-01B — Shore Cottage candidate B: sculpt and bake
Spec baseline (commit SHA): task/HQ-base (main after MT-02, plus the HQ cards).
Executor: Codex CLI, gpt-6.3-astra, effort ultra. Sub-agents allowed (gpt-6.3-astra).
Goal: build, from scratch, the highest-quality Shore Cottage you can with the approach
  below, then show how much of it survives in real time. Answer the plan's core
  question for this approach: with no budget, how fine can this cottage get?
Approach (B): Treat the cottage as one hand-made clay sculpture with crisp, intentional creases. Build high-resolution form (multiresolution, remesh, sculpt-style displacement or scripted sculpt operations) with tool marks, pressed edges and tile ridges cut into the clay. Then make a game mesh (retopology or guided decimation) and bake normal, AO, curvature and colour maps from the high mesh. The real-time path tests whether baked maps can carry clay precision at Mid where geometry cannot; show the high mesh, the game mesh and the baked result side by side.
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
  3. Build in `tools/blender/quality/hq01b/` as deterministic Blender 5.2.5 headless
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
Deliverables: scripts; frontend/specimens/quality/hq01b/manifest.json + GLBs/textures
  (contract in the plan, at most 40 MB); evidence WebPs (at most 15 MB) in
  docs/tasks/post-p3.5/evidence/HQ-01B/; a report docs/tasks/post-p3.5/HQ-01B-report.md
  (research notes, art brief, rounds, A/B/C results, measured numbers, gaps, what worked
  and what did not, a recommendation for phase 2 with this approach, and your honest
  comparison with the baseline). Large files stay in F:\li-tmp\hq\HQ-01B\ (listed).
Non-goals: no production asset, default build, Watch default, world logic or protocol
  change; no edit to existing kit files (import shared helpers read-only if useful);
  no edit to other HQ tasks' folders.
Allowed files: tools/blender/quality/hq01b/**, frontend/specimens/quality/hq01b/**,
  docs/tasks/post-p3.5/evidence/HQ-01B/**, docs/tasks/post-p3.5/HQ-01B-report.md, this card.
  After merging the rig: nothing in the rig's own files.
Acceptance: the build reproduces from the scripts; the manifest loads in the HQ-00 page;
  the evidence set is complete and controlled; the report states measured numbers and
  the A-to-B gap; frontend CI still passes if you touched nothing outside your folders.
Environment: see the plan (no DEEPSEEK key, no .env, no paid call, no installs or MCP
  servers without approval; report what you would install and why). GPU is shared with
  other HQ tasks: iterate with low Cycles samples, render finals denoised.
  Commit on task/HQ-01B-sculpt-bake and push often. No PR, no merge.
```

## Handoff

### What changed

[Tern House report and reproduction steps](HQ-01B-report.md) ·
[Copper Cove](evidence/HQ-01B/cove-close-day.webp) ·
[Mid transfer](evidence/HQ-01B/transfer-mid.webp) ·
[Mid material controls](evidence/HQ-01B/mid-controls.webp)

Built an original clay cottage in `tools/blender/quality/hq01b`. Continuous
sculpted slopes, pressed boarding, a folded chimney apron, turned joinery
and a combed ridge share a registered colour and relief bake. The master
has 6,714,708 triangles. The one-primitive GLBs at Close, Mid and Map have
65,742 / 9,294 / 1,228 triangles and three embedded maps each. Specimens
total 27,556,300 GLB bytes. The 59 review WebPs total 11,894,432 bytes.
The original village asset and the shared rig are unchanged by this lane.

The Mid bake keeps the tile joints when the geometry alone loses them.
Removing normals changed the roof patch by 8.31 RGB levels on average.
Removing AO changed it by 1.74. At 48 Mid copies the rig reports 460,194
scene triangles in 52 calls. All times are **CONTENDED** and provisional.

### Commands and results

- Blender 5.2.5 headless `build.py --out` to `fired` and `replica` exited
  0 twice. The three GLBs, manifest and four source PNGs matched byte for
  byte. `relief.py` analytical checks exited 0. A separate binary readback
  checked the indices, counts, unit normals, UV bounds, ground and nine PNGs.
  It found no zero-area triangles.
- Merged HQ-00 after its ready marker at `8a01cf1`, then its capture and
  contention updates through `e65bea7`. HQ-00 `render.py` used OptiX, fixed
  cameras, 64 samples and denoising. The baseline batch was stopped after
  the seven needed Close/detail views to free GPU memory. The restart
  interrupted the final batch. Remaining renders exited 0 on resumption.
- `quality-capture.py --images-only` resumed in subsets. The interrupted
  night ridge material file was empty and all three night ridge modes were
  recaptured. All subsets completed with exit 0. Decoded all 81 studio
  and nine Copper Cove pairs at 4000 by 1250 and checked the two halves
  differed. `ablation.py` exited 0 with a pixel-identical full-map repeat.
  `plates.py` exited 0. All 59 published files decode. All 46 local links
  in the report resolve.
- `quality-capture.py --timing-only` exited 0 once, 18 six-second windows
  across reference and B, three LODs and 1 / 12 / 48 copies. The JSON
  records `CONTENDED`. No idle measurement or performance acceptance.
- Using existing dependencies resolved read-only from scratch, the three
  HQ-00 Node tests passed. `tests/replay-schema.smoke.mjs` passed 17 + 3 + 4
  checks. The wider 39-file Node subset returned exit 1 with 297 passes
  and one missing-dist failure (CV-T12). A Vite production build on a
  scratch copy of tracked app sources, font licence generation and a rerun
  of `tests/clay-origin.test.mjs` there each exited 0, both tests passed.
  This build inlined local font data and omitted public assets and tsc.
- `git diff --check e65bea7` passed after trimming two trailing blank lines.
  The diff against HQ-00 contains only the allowed HQ-01B paths.

### Deviations

There was no installed dependency tree in this worktree. No install was
approved or performed. The page used the existing Vite 8.3.6 and a scratch
resolver for cached Three.js 0.187.0 and fonts. The standard locked frontend
CI commands remain unverified. No live calls, credentials, dotenv files,
add-ons or new packages were used. The original X media was inaccessible,
so the report separates the plan's notes from accessible sources.

Scratch root is `F:\li-tmp\hq\HQ-01B\`. The large files are the design
views and block scene in `design`, Cycles masters and maps in `clay1`,
`clay2`, `press3`, `fired` and `replica`, and interim work in `clay3`,
`game2` and `test3`. Keep `block`, `baseline`, `round1` through `round3`,
`firedA`, `firedB`, `runtime`, `ridge`, `cove`, `controls` and
`CONTENDED/measurements.json` for evidence. `publish` is an earlier
packing trial. The final plates are in the repository. `localvite` and
`prodcheck` hold the offline verification setup. The temporary server
has been stopped.

### Open questions

Does the owner want the stronger seam contrast on everyday houses, or on
landmarks only? Can a shared atlas and a lighter Mid preserve those joints
in a mixed scene? The coordinator will establish idle-GPU timing separately.

### Required fields

1. `base_commit` / `result_commit`: `a12a390d0c193558deb9e62701faab466da05f1b`
   / `e094deee6321ec30d766f663af28a040cfbae606` (evidence and report,
   asset source `f75c44c`). The following commit records this handoff and
   trims trailing whitespace.
2. `status`: READY_FOR_REVIEW. Gate 2 and the owner's art choice are pending.
3. `scope_changed`: no. The owner assigned final idle timing to the coordinator.
4. `human_interventions`: one restart and timing clarification, no manual art edits.
5. `rework_rounds`: three. Brick and gable contact, flat panes and step,
   then porthole intersections, ridge finish and doubled roof shading.
6. `verification`: commands, counts and exit codes above. NOT_RUN standard
   pnpm lint, typecheck, build, test:schema and test, backend and contract
   CI, and idle timing. The partial offline checks are listed separately.
7. `open_questions`: contrast across the village, shared atlas and mixed
   LOD budget, and idle performance.

## Gate 2 (Claude Opus, 2026-12-12)

Verdict: **PASS**, no blocking items. Reviewed at `4920649`.

- Scope: outside the hq01b folders, the evidence, the report and this card, every changed
  path is byte-identical to the HQ-00 rig tip `e65bea7`. No production build change; no
  `.blend` or EXR. GLBs 27.56 MB, WebP 11.89 MB (within caps).
- Reproducibility: Close, Mid and Map rebuilt with Blender 5.2.5; all three GLBs and the
  manifest are SHA-256 identical. The 6.7M-triangle `high` level was not rebuilt (shared
  RAM) and its count is unverified.
- Manifest: 65,742 / 9,294 / 1,228 triangles confirmed by an independent reader; nine
  textures match; footprint 3 x 2, ground at y = 0.
- Evidence: ten pairs checked for matching camera, light and resolution; ablation numbers
  recomputed exactly; the material-only control changes one factor; timings labelled
  CONTENDED; all ten plan items present.
- Frontend CI (supersedes Handoff field 6): lint 0 errors, typecheck, build, test:schema,
  test 353/353. Headless check: `quality.html` lists `baseline` and `hq01b` and loads all
  three stops with no console errors.
- Nits: Cycles evidence covers day only (Map, dusk and night are Chrome-only; undeclared);
  rounds 1–3 rebuild only from scratch masters (declared); Close dusk/night plates are
  lossy (declared); Map crops are small (180 x 154).

Merge waits for the HQ-00 rig's own Gate 2, since this branch carries that code.
Gate 3 (owner's aesthetic choice) is pending.

### Merge note (coordinator, 2026-12-13)

This branch now carries the fixed HQ-00 rig (Gate 2 PASS at `c3df133`). The Three.js
pairs in this task's evidence were captured before that fix, when the baseline subject was
drawn with its glTF material instead of Watch's `clayMaterial()`. Their baseline halves
look plainer than Watch, so surface comparisons are overstated. Geometry, silhouette and
roof structure comparisons are unaffected. The HQ-00 Handoff ("Gate 2 fixes") lists the
affected images. The owner chose the hybrid direction (HQ-04), which re-captures against
the fixed baseline.
