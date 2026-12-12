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
