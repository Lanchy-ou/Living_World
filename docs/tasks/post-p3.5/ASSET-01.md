# Task ASSET-01: Production clay assets and asset record

Wave 1 of the [clay viewer plan](../../plans/clay-viewer-plan-v0.1.md). Runs beside FE-00
and FE-01, which own other files.

## Brief

```text
Task ID / title: ASSET-01 — Production Blender scripts, GLB props and residents, asset record
Spec baseline (commit SHA): main after LAND-01 (fill in at start)
Goal / non-goals:
  Goal: move the approved clay models from the studies into a production asset pipeline
  (frontend-design-v0.2 §2, §3.2, §3.3; ADR 0015).
  1. tools/blender/: deterministic Blender 5.2 scripts, ported from the approved studies
     (ENV-01 props in demos/visual-demos/style-slice-clay/blender/build_assets.py; CH-01
     residents and face paint in demos/visual-demos/residents-clay/blender/), plus one
     cross-platform Python entry point that takes the Blender executable as an argument and
     rebuilds every asset. Two builds give the same SHA-256.
  2. Props, not the island ground: fruit tree (one mesh and apple slots for up to 8 apples in
     a fixed spread order), apple, ground pile slots (up to 3), spring, cave, the woods tree,
     rock-field stones, grass tufts, moss mounds, the canteen. Scatter kinds carry a detailed
     and a simplified (map distance) level, as in ENV-01. The island terrain itself is built at
     runtime from map.rows by FE-01 and FE-02, so the baked demo island is not exported.
  3. Residents: Ella, Mia and Ryan as approved in CH-01 (face paint strips with the five
     expressions, Ella's flask and sling, Mia's plait, Ryan's curls), and the D7 neutral clay
     figure whose colour and letter the viewer sets at runtime. Each at most 15,000
     triangles. Hand and head anchors for carried apples, the canteen and cue projection.
  4. Output under frontend/public/clay/ and an asset record (JSON) listing each GLB with its
     script, SHA-256, triangle count and licence (project original). A frontend test checks
     the committed GLB hashes and triangle counts against the record (CV-T20).
  5. tools/blender/README.md: how to rebuild, the Blender version, and the node-name contract
     the viewer relies on (object names, anchors, levels of detail, material slots).
  Non-goals: three.js code, terrain generation, any change to frontend/src/**.
Lane / depends on: clay viewer wave 1; LAND-01 merged. Blender 5.2.5 is installed locally at
  E:\Tools\blender-5.2.5-windows-x64 (pass its path; never hard-code it in scripts).
Executor: Codex CLI, gpt-6.2-astra, reasoning effort high. Gate 2: Claude Code.
Allowed files / forbidden dependencies:
  tools/blender/** (new), frontend/public/clay/** (new)
  frontend/tests/asset-record.test.mjs (new; node built-ins only, no new dependency)
  docs/tasks/post-p3.5/evidence/ASSET-01/** (a few small webp renders)
  this card (Handoff only)
  Forbidden: frontend/package.json, frontend/pnpm-lock.yaml (FE-00 owns them),
  frontend/src/**, demos/** (studies stay as they are), backend/**.
Deliverables: scripts, GLBs, the record, the test, the README, renders comparing each
  production asset with its approved study (front and map pitch).
Acceptance (positive, negative, edge, determinism):
  - Two clean builds produce byte-identical GLBs; the record's hashes match.
  - The test fails when a GLB byte changes or the record lists a missing file.
  - Each resident <= 15,000 triangles; the record states every count.
  - Side-by-side renders show the production assets match the approved CH-01 and ENV-01
    looks (owner-approved art; any visible difference is reported, not silently accepted).
  - The neutral figure reads as the same family as the three residents and has slots for a
    runtime accent colour and letter.
  - No third-party models or textures; no generation services.
Verification commands: the build entry point run twice with hash comparison; the AGENTS.md
  frontend commands (the new test runs under pnpm --dir frontend run test).
Open risks / deferred decisions:
  - Total GLB size: report it; the spec expects about 1-4 MB.
  - If a study asset depends on the fixture island's shape (for example the cave mouth cut
    into a hillside), make it stand on flat ground and report the change with renders.
```

## Handoff

### What changed

### Commands and results

### Deviations

### Open questions

### Required fields

1. `base_commit` / `result_commit`:
2. `status`:
3. `scope_changed`:
4. `human_interventions`:
5. `rework_rounds`:
6. `verification`:
7. `open_questions`:
