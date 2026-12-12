# Task HQ-01A: Shore Cottage candidate A, built like a scale model

Read [the HQ plan](HQ-plan.md) first. Baseline: VIS-10 `shore_cottage` (unchanged).
The three candidates (A, B, C) must differ in structure, form logic and production method.

## Brief

```text
Task ID / title: HQ-01A — Shore Cottage candidate A: built like a scale model
Spec baseline (commit SHA): task/HQ-base (main after MT-02, plus the HQ cards).
Executor: Codex CLI, gpt-6.3-astra, effort ultra. Sub-agents allowed (gpt-6.3-astra).
Goal: build, from scratch, the highest-quality Shore Cottage you can with the approach
  below, then show how much of it survives in real time. Answer the plan's core
  question for this approach: with no budget, how fine can this cottage get?
Approach (A): Discrete construction, the way a model maker builds a miniature. Every roof tile, ridge tile, board, beam, post, frame bar and stone is its own piece with real thickness, small bevels and gaps, laid by script with controlled irregularity (offset, tilt, wear). Use instancing (geometry nodes or linked duplicates) and modular parts. Hard-surface edges via Bevel + Weighted Normal where right. Materials per part with distinct roughness and response, still clay-like. Real-time path: instancing and merged per-stop meshes; Mid and Map as designed simplifications (e.g. tile rows merged into stepped strips that keep the shadow lines).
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
  3. Build in `tools/blender/quality/hq01a/` as deterministic Blender 5.2.5 headless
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
Deliverables: scripts; frontend/specimens/quality/hq01a/manifest.json + GLBs/textures
  (contract in the plan, at most 40 MB); evidence WebPs (at most 15 MB) in
  docs/tasks/post-p3.5/evidence/HQ-01A/; a report docs/tasks/post-p3.5/HQ-01A-report.md
  (research notes, art brief, rounds, A/B/C results, measured numbers, gaps, what worked
  and what did not, a recommendation for phase 2 with this approach, and your honest
  comparison with the baseline). Large files stay in F:\li-tmp\hq\HQ-01A\ (listed).
Non-goals: no production asset, default build, Watch default, world logic or protocol
  change; no edit to existing kit files (import shared helpers read-only if useful);
  no edit to other HQ tasks' folders.
Allowed files: tools/blender/quality/hq01a/**, frontend/specimens/quality/hq01a/**,
  docs/tasks/post-p3.5/evidence/HQ-01A/**, docs/tasks/post-p3.5/HQ-01A-report.md, this card.
  After merging the rig: nothing in the rig's own files.
Acceptance: the build reproduces from the scripts; the manifest loads in the HQ-00 page;
  the evidence set is complete and controlled; the report states measured numbers and
  the A-to-B gap; frontend CI still passes if you touched nothing outside your folders.
Environment: see the plan (no DEEPSEEK key, no .env, no paid call, no installs or MCP
  servers without approval; report what you would install and why). GPU is shared with
  other HQ tasks: iterate with low Cycles samples, render finals denoised.
  Commit on task/HQ-01A-scale-model and push often. No PR, no merge.
```

## Handoff

### What changed

HQ-01A is ready for independent review. See the [study report and gallery](HQ-01A-report.md), [build entry point](../../../tools/blender/quality/hq01a/build.py) and [specimen manifest](../../../frontend/specimens/quality/hq01a/manifest.json). The new cottage uses 1,031 pieces from 223 linked masters at Close, including 248 laid tiles and ten ridge caps. Close, Mid and Map contain 153,432 / 8,344 / 620 triangles. The three GLBs use 4,731,676 bytes with one embedded normal map. All 61 WebPs together use 12,421,740 bytes.

The only upstream changes came from the requested HQ-00 integration after its readiness marker. Merges `d211d9b` and `ade6c75` brought in the rig and its later capture script through `4e7ba97`. The diff against that point is limited to the candidate folders, this card and report. No production assets, Watch defaults or rig sources changed in this work.

Large files remain under `F:\li-tmp\hq\HQ-01A\`. Retain the following for review.

- `close-0.blend` through `close-6.blend`, `mid-5.blend`, `mid-6.blend`, `map-5.blend`, `map-6.blend`, the low-sample tests and the `sketch`, `study1` through `study5` folders. The release masters are in `publish`. Use its wider-joint Mid for final inspection. The release Close and Map reproduce the earlier stage-6 exports.
- `baseline`, `master` and `packed` contain the rig PNGs. `first`, `second`, `repeat` and `verify` hold export trials and reproduction files. `views`, `detail`, `force-close`, `force-map`, `strips` and `fittings` hold lossless Three.js pairs and hashes.
- `CONTENDED/measurements.json` is the original provisional grid run. `CONTENDED/annotated.json` marks every row. `check` is the isolated CI and Vite copy. Local checks, caches, logs and interrupted Blender scratch are also retained. No bulk cleanup.

### Commands and results

The [report](HQ-01A-report.md#reproduce) gives the exact build and capture arguments. The API key was cleared on every shell launch, including after the restart. No dotenv reads, paid calls, external assets, new tools, add-ons or MCP servers. The existing pnpm 10.34.9 and local store supplied the frozen frontend in scratch with `--offline --frozen-lockfile --ignore-scripts --package-import-method=copy` (188 reused, zero downloaded). No backend dependency sync was necessary.

| Gate 1 check | Result |
|---|---|
| Blender 5.2.5 background `build.py --seed 1212 --stage 6 --scratch … --export …` twice | Exit 0 both times. The three SHA-256 hashes and manifest match byte for byte. No invalid indices, zero-area triangles, non-unit normals or reversed triangles detected. Ground Y = 0 at every stop. |
| HQ-00 `render.py` and design-only `sketch.py` | Completed with exit 0 after resuming interrupted views. Matching baseline, assembly and packed-file controls. Scored Cycles images use fixed 64 samples, OptiX denoising and the shared cameras. |
| HQ-00 `quality-capture.py --images-only` and `--timing-only` | Exit 0. 36 main pairs plus six macro pairs, two forced LOD pairs and five earlier trial pairs. 18 six-second windows on Chrome 158 / RTX 3070 Laptop GPU. **All timing values CONTENDED**, provisional only. |
| Host Python `plates.py` and scratch `audit.py`, `check.py` | Exit 0. All 61 WebPs decode and have gallery links, all 75 local report links resolve, 98 individual RGB hashes match, triangle counts and embedded texture agree with the manifest. |
| `ruff check --no-cache`, `ruff format --check --line-length 110 --no-cache` on the new scripts and `git diff --check` | Exit 0. Nine scripts. |
| `pnpm --dir <scratch frontend> run` with `lint`, `typecheck`, `build`, `test:schema`, `test` | Final exits 0. Five existing generated-file lint warnings and a bundle size warning. Schema checks 17 + 3 + 4 passed. Frontend tests 350 passed, zero failures. All tracked frontend files compared equal to the checkout. |

### Deviations

The desktop restart interrupted renders. I inspected the clean worktree, pushed the pending commits and resumed the missing views. Earlier scratch test attempts failed on missing repository inputs outside the frontend. I copied the tracked backend fixtures, content, Blender references and RQ-02 evidence and report into scratch and reran the affected checks. The design elevations use the rig's studio with extra orthographic directions for the brief only. Critique is in the report next to links to each trial to keep the evidence directory WebP-only. The original X media were inaccessible, so the research distinguishes secondary observations from inspected material.

The owner directed that all measurements during concurrent rendering remain **CONTENDED**. The coordinator owns idle timing. There is no performance acceptance claim. Backend, contract generation, integration in Watch and an idle benchmark are NOT_RUN for this art task.

### Open questions

Does the owner prefer the more articulated roof and closed red entrance in Copper Cove? Should phase two test the Mid design as the default with full geometry reserved for inspection? Gate 2, the owner choice and coordinator timing are pending.

### Required fields

1. `base_commit` / `result_commit` — `a12a390d0c193558deb9e62701faab466da05f1b` / `ce391a670466c513f55fbd3eec8452c56a9f109a` (complete result before this handoff-only commit).
2. `status` — READY_FOR_REVIEW.
3. `scope_changed` — no. The owner clarified how to treat shared-GPU timings.
4. `human_interventions` — 1. Owner restart notification and timing direction.
5. `rework_rounds` — five Close revisions after the first assembly for roof joints, joinery, bevel profile, surface and fittings. Two further Mid passes replaced strips and corrected subpixel gaps.
6. `verification` — Gate 1 results, exit codes, counts and NOT_RUN items above. Independent review and aesthetic acceptance pending.
7. `open_questions` — owner preference on the entrance and Mid construction, then idle grid cost and a mixed-scene budget.

## Gate 2 (Claude Opus, 2026-12-12)

Verdict: **PASS**, no blocking items. Reviewed at `f13942c`.

- Scope: 16 files arrived through the HQ-00 merges and equal the rig at `4e7ba97`; the
  other 76 are in the allowed hq01a paths. No production, Watch, world or protocol change;
  no `.blend` or EXR. GLBs 4.73 MB, WebP 12.42 MB (within caps).
- Reproducibility: all three stops and the manifest rebuild SHA-256 identical.
- Manifest: 153,432 / 8,344 / 620 triangles confirmed; footprint 3 x 2; ground at y = 0.
  Close is 6 primitives (one per finish), so 48 copies reach 292 draw calls against 52
  for the baseline; clones share buffers but there is no cross-house instancing (declared).
  Mid and Map are scripted simplifications, not decimation.
- Evidence: matching camera, light and resolution across the checked pairs; the forced-Mid
  and joint-gap studies change one factor; a fresh Three.js re-capture matched the
  executor's frame hashes; timings labelled CONTENDED; all ten plan items present.
- Frontend CI: lint 0 errors, typecheck, build, test:schema 24, test 350/350;
  `quality-capture.py --candidate hq01a` exits 0 with no console errors.
- The "closed red entrance" is the executor's own design change (the baseline door
  stands open), raised as an open question for the owner, not an owner decision.
- Nits: the manifest lists `tooth.png` although it is embedded in `close.glb`; the new
  scripts were formatted at line length 110 (tools/ is outside CI); round critiques live
  in the report (declared).

Merge waits for the HQ-00 rig's own Gate 2. Gate 3 (owner's choice) is pending.

### Merge note (coordinator, 2026-12-13)

This branch now carries the fixed HQ-00 rig (Gate 2 PASS at `c3df133`). The Three.js
pairs in this task's evidence were captured before that fix, when the baseline subject was
drawn with its glTF material instead of Watch's `clayMaterial()`. Their baseline halves
look plainer than Watch, so surface comparisons are overstated. Geometry, silhouette and
roof structure comparisons are unaffected. The HQ-00 Handoff ("Gate 2 fixes") lists the
affected images. The owner chose the hybrid direction (HQ-04), which re-captures against
the fixed baseline.
