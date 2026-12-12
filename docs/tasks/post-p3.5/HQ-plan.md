# HQ: Art quality study, phase 1 (one house)

Owner request, 2026-12-12. The owner accepts the Soft Clay Diorama direction but not
its precision. They report that shapes read as blurred and edges between parts are unclear.
Some forms look over-rounded or smeared. Roofs read as soft ripples rather than laid tiles.
Some pieces look like cheap plastic, and there is little to discover up close. The target
is a miniature that a master craftsperson built by hand over many hours and a
professional photographer shot. It should keep the warmth of clay and gain the precision
of a fine scale model, rewarding the viewer at Close and staying structured at Map.

This is a study. It replaces no production asset, changes no world logic, frozen
protocol or default build, and does not touch Watch's default look. The owner picks the
art direction and quality level (Gate 3). Phase 1 builds **one house**: the VIS-10
Copper Cove `shore_cottage`, kept unchanged as the baseline.

## Core question

With no performance budget, how fine can this cottage get with the best AI and Blender
workflow we have? After the owner likes a result, how much of it survives in Three.js,
and at what cost in a full game scene?

## Coordinator's first diagnosis (to be verified, not assumed)

Read on `main` at the start of HQ:

- `tools/blender/village/cottage.py` builds the roof from `roofs.slope("tile", ...)` in
  `tools/blender/town/roofs.py`. A tile slope is one continuous surface whose rows are
  pigment and small displacement. No tile has its own thickness, gap or overlap, so the
  roof reads as a soft corrugation.
- Windows are pellets and beams pressed onto a board wall. Frames have little depth,
  and every part shares one clay material, so roughness and response are the same
  everywhere.
- `_mid` and `_map` copies come from automatic decimation within street/building limits
  (`shore_cottage` 5,634 / 1,622 / 146 triangles). A 29 percent Mid has to lose tile rows
  and frame depth. Mid is where the observer spends most time.
- The Watch lens (`frontend/src/render3d/lens.ts`) blurs by screen height, not depth, at
  Mid and Close. RQ-01 kept the band lens and rejected depth focus, but no controlled
  test has measured how much sharpness it removes from a building.
- Reference work reviewed: a GPT-6.3 Astra + Blender space-elevator shot and a
  Qingming riverside town (X, `@Khazix0918`, 2026-12-12). What makes them read as
  precise: every tile, plank and panel is separate geometry. Small bevels catch light on
  every edge. Contact shadow darkens every seam. Detail sits at three scales (mass, parts,
  surface). Atmospheric depth separates planes. Path-traced lighting and volumetrics are
  offline-only; their real-time cost is part of what HQ must measure.

## Three quality levels, accepted separately

- **A. Art ceiling.** The best Blender result, offline (Cycles), with no budget.
- **B. Real-time ceiling.** The same asset in Three.js, as faithful as possible. Record
  the gap from A and the technical reason for each loss.
- **C. Game delivery.** The asset at game scale (many houses, trees, residents, map) with
  measured triangles, draw calls, fps and frame time, GPU time where available, memory,
  file size and load time per tier. Old budgets are re-evaluated from measurements, not
  assumed.

## Tasks and lanes

| Task | Executor | Depends on | What |
|---|---|---|---|
| HQ-00 | astra, xhigh | — | Comparison rig: fixed Blender render rig, baseline set, Three.js comparison page, capture and measurement scripts. Defines nothing about the art. |
| HQ-01A | astra, ultra | HQ-00 for final evidence | Candidate A, "built like a scale model": discrete construction. |
| HQ-01B | astra, ultra | HQ-00 for final evidence | Candidate B, "sculpt and bake": high-resolution sculpt baked to a game mesh. |
| HQ-01C | astra, ultra | HQ-00 for final evidence | Candidate C, "stylised game art": designed silhouette, trim sheets, texture-led detail. |
| HQ-02 | astra, xhigh | MT-02 on main | Real-time render study behind dev flags: lens, DPR, AA, shadows, AO, environment light, tone mapping, material models. |
| HQ-03 | astra, high | — | Reference and workflow survey, including AI + Blender cases and Blender MCP. |
| Gate 2 | Claude Opus | each task | Independent review per task. |
| Gate 3 | Owner | HQ-00, HQ-01x, HQ-02 | Aesthetic choice of direction and quality level. |

The three candidates must differ in structure, form logic and production method, not
just parameters. Each starts from scratch and may use any native Blender feature
(modifiers, geometry nodes, sculpt, multiresolution, remesh, bake, shader nodes), may use
astra sub-agents on gpt-6.3-astra, and must iterate (render, critique, change) at least
three times with the evidence kept.

## Shared contract (all HQ tasks)

- Baseline: `shore_cottage` built from `main` by the existing village build; never edited.
- Candidate files live only in new folders:
  - `tools/blender/quality/<task>/` — build scripts (Blender 5.2.5 headless,
    `E:\Tools\blender-5.2.5-windows-x64\blender.exe`). Builds are deterministic from a seed.
  - `frontend/specimens/quality/<task>/` — `manifest.json` plus GLB files. The
    manifest lists `id`, `title`, `approach`, `stops` (`close`, `mid`, `map` → GLB file
    and triangle count), `textures` (file, size, format), the footprint in tiles (3 × 2
    like the baseline), and the anchor (ground at y = 0, footprint centred on the origin,
    +Z towards the street like the baseline). The HQ-00 page discovers manifests with
    `import.meta.glob`; no shared index file exists, so tasks never edit the same file.
  - `docs/tasks/post-p3.5/evidence/<task>/` — WebP evidence only (lossless crops where
    comparing pixels).
  - Repository budget per candidate: at most 40 MB in GLB and textures, and 15 MB of
    WebP evidence. Larger outputs (`.blend`, EXR, high-resolution renders, sculpt caches)
    stay in `F:\li-tmp\hq\<task>\` and are listed in the handoff, never committed.
- Evidence set for each candidate (rig cameras, same resolution, same lights):
  1. grey clay (geometry only); 2. wireframe over grey; 3. full material;
  4. Cycles high-quality offline render; 5. Three.js real-time render;
  6. Close, Mid and Map; 7. day, dusk and night; 8. close-ups of roof, ridge and eaves,
  window, door and step, chimney; 9. beside a resident (Ella) for scale;
  10. placed in Copper Cove. Each candidate image pairs with the baseline image at the
  same camera, light and resolution.
- Controlled variables: when comparing, change one factor (model, material, light,
  LOD, resolution or post-processing) at a time and say which.
- No camera, light, framing or post change may hide a model problem. Final visual
  acceptance includes Three.js runtime captures.
- Environment: remove `DEEPSEEK_API_KEY` first, never read `.env`, no paid model call.
  `LIVING_WORLD_TMP=F:\li-tmp`, `UV_CACHE_DIR=F:\uv-cache`. Install no new tool,
  add-on or MCP server without the coordinator's approval. Report what you would install
  and why.
- Git: one branch per task from `task/HQ-base`, isolated worktree, push the branch, no
  PR, no merge, no edit outside the task's allowed files.

## Phase 2 (after the owner picks)

Port the chosen approach into Watch at measured cost (level C), then plan an asset
roadmap: residents, plants, terrain, rocks, water, crops, props, village and lighting.
The aim is a reusable asset standard: modelling tools, a material system, an LOD policy
and visual acceptance rules. Phase 2 is planned only after the owner's Gate 3 choice.
