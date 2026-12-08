# Task ART-03: Asset library — catalogue, gallery, deposits and items

First task of the [asset library plan](../../plans/asset-library-plan-v0.1.md) (accepted by
the owner on 2026-12-08). It builds the library's catalogue and specimen gallery, and the
Tier A deposits and items of the frozen starter pack.

## Brief

```text
Task ID / title: ART-03 — Asset library: catalogue, gallery, deposits and items
Spec baseline (commit SHA): be0076e (main after FE-04)
Executor: Claude Code session on Claude Fable 5.2 (coordinator choice, 2026-12-08).
Goal / non-goals:
  Goal: a clay library of the starter-v1 deposits and items, with a catalogue and a
  gallery to review them, in the look of the present island. Sources:
  asset-library-plan-v0.1 §2–§4; starter-content-v0.1 §5.3, §5.4, §5.8, §5.9;
  frontend-design-v0.2 §2.1, §3.2, §3.3; tools/blender/README.md; ART-02's handoff for
  the clay kit and material.
  1. Catalogue. `frontend/public/clay/library.record.json`: one row per specimen with the
     world id it stands for (pack, archetype or instance kind, state), the GLB file, the
     node name, the script, triangle count at each distance copy and the licence (project
     original). The file's SHA-256 is recorded as the present records do, and a test
     checks the committed GLB against it (extend the asset record test).
  2. Library family. `tools/blender/library/` (registered with `tools/blender/build.py`
     like props and residents) builds `frontend/public/clay/library.glb`, a specimen
     library in tile units, Y up, origins at ground contact, `_glaze` attribute as in
     props, with `_mid` and `_map` copies where the scatter rules ask for them. Reuse the
     props clay kit (`props/clay.py`) rather than copying it. Two builds give the same
     SHA-256.
  3. Deposits: the 6 kinds of starter-content §5.8 (clay bank, grass patch, stone
     outcrop, flint scatter, deadwood, vine tangle), each in three states: full, partly
     gathered, empty. Grass and deadwood regrow, so their empty state must read as
     "will come back" (stubble, a fallen trunk), not as gone. Each reads as what it holds
     at Mid, without a label, and stays apart from the present rocks, tufts and woods
     scatter (a stone outcrop is not a rock_a).
  4. Items: the 12 of starter-content §5.4 (stone, flint nodule, sharp flake, branch,
     vine, grass tuft, cord — grass and vine told apart —, clay lump, unfired pot, clay
     pot, stone axe, rotten fruit). Each has a ground specimen and a small ground pile
     (up to three, as `ground_pile`), and is shown carried at a resident's hand anchor
     (`<asset>-apples-hand` in residents.glb) in the gallery. Unfired and fired pot,
     rotten and fresh fruit, grass and vine cord must be told apart in greyscale.
  5. Gallery. A page not linked from the app, `frontend/specimens.html` with code under
     `frontend/src/specimens/**`, served by the dev server. It uses the production stage
     clay material and lighting (`render3d/material.ts`, the stage light rig), and shows
     each catalogue row alone at the Island, Mid and Close stops, by day and at night,
     with its states side by side, on a plain ground tile and beside the existing props
     for scale (a fruit tree, a rock, a resident). The production build must not include
     it.
  6. Library is not scene (plan §2.1). Watch never loads `library.glb`: no module under
     `frontend/src/` outside `specimens/` references it, pinned by a test.
  7. Budgets (plan §2.5): an item at most 1,500 triangles at Close, a deposit at most
     6,000; `_map` copies simplified like the present scatter. Record the numbers.
  Non-goals: structures and new poses (ART-04); residents (CH-02/CH-03); any change to
  the Watch scene, props.glb, residents.glb or their scripts; display envelope or
  replay changes; Tier C studies.
Lane / depends on: asset library, wave 1. Runs beside ACC-01 (disjoint files) and later
  CH-02.
Allowed files / forbidden dependencies:
  - tools/blender/library/**, tools/blender/build.py (registration only),
    tools/blender/README.md (a Library section).
  - frontend/public/clay/library.glb and library.record.json (built by the script only).
  - frontend/specimens.html, frontend/src/specimens/**.
  - frontend/tests/asset-record.test.mjs (extend), new frontend/tests/library*.test.mjs
    and capture scripts.
  - docs/tasks/post-p3.5/ART-03.md, docs/tasks/post-p3.5/evidence/ART-03/**.
  - Read-only: everything else, including frontend/src/render3d/** (import from it, do
    not edit it) and frontend/vite.config.ts. If the gallery cannot be kept out of the
    production build without editing a read-only file, stop and report.
  - No new dependencies. No third-party models, textures or generation services.
  - Do not edit docs/spec/, docs/adr/, docs/product/ or docs/spec/open-questions.md;
    write spec gaps as open questions in the handoff.
Deliverables: the library family, GLB and catalogue; the gallery; tests; evidence sheets
  (webp) of every specimen and state from the gallery; the handoff.
Acceptance (positive, negative, edge, determinism):
  - Positive: every deposit and item of §3 and §4 has its catalogue row and gallery
    view; each is named by a reviewer from the Mid sheet without labels.
  - Negative: Watch and Debug are unchanged (their tests pass untouched; the production
    build has no specimen page and does not fetch library.glb).
  - Edge: the empty states; the smallest items (sharp flake, cord) at Island read as a
    simple mark, not noise; a carried pot or axe does not cross the resident's body.
  - Determinism: two builds give the committed SHA-256; the catalogue test passes.
Verification commands: AGENTS.md frontend and contract commands; two Blender builds and
  their SHA-256; the gallery captures.
Open risks / deferred decisions:
  - The starter spec says what each thing is, not how it looks. Where a look choice
    implies a rule (for example a pot that looks able to hold more than one serving),
    choose the plainer form and write it down as an open question.
  - Fruit and rotten fruit share the apple shape language of props; rotten fruit must
    not change the present apple.
```

## Working rules

- One mandatory checkpoint: when the six deposits (full state) and six of the items have
  first sheets, stop and report with the gallery sheets. The coordinator shows them to the
  owner and relays the verdict before the rest.
- Blender: `E:\Tools\blender-5.2.5-windows-x64\blender.exe`. Chrome:
  `C:\Program Files\Google\Chrome\Application\chrome.exe` (it defaults to the NVIDIA
  adapter; `--force_low_power_gpu` selects the Intel Iris Xe).
- Preview port 5206 for the dev server.
- Commit on `task/ART-03-asset-library`; push; do not open a PR or merge.
- Append the Handoff with the seven required fields when done.
