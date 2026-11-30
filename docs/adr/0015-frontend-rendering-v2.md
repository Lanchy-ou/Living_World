# ADR 0015: Frontend rendering v2 — Three.js clay diorama

- Status: accepted (owner, Gate 3, 2026-11-30, task SPEC-01). Supersedes ADR 0005 for the
  v2 viewer.
- Date: 2026-11-30
- Task: SPEC-01 (spec: `docs/spec/frontend-design-v0.2.md`)

## Context

ADR 0005 kept the viewer on Canvas 2D with code-drawn pixel art and no dependency, and
said to revisit WebGL if a later phase needed lighting or shaders. The owner reopened the
art direction on 2026-11-29: pixel art was an early cost-saving choice, and the viewer
should show a 45° oblique island with zoom and pan and a miniature feel.

The art studies of 2026-11-29/30 (SL-01, SL-02, CH-00, CH-01, ENV-01) compared two 3D
directions on the real 64 × 64 demo island. The owner chose "soft clay diorama" and
approved the ENV-01 island and the CH-01 residents. The UI studies (UI-01, UI-02A,
UI-02B) settled the interface: UI-02B's card structure with UI-02A's typography and a
font set chosen by the owner. The v2 display envelope (DE-01, DE-02) supplies speech,
agreements, transfers and self-reports, which the old viewer could not show.

## Decisions

- **Render the map with Three.js (WebGL 2).** The scene uses lit, shadowed, smooth
  meshes, a resin water shader, depth-based detail and an optional lens, which Canvas 2D
  cannot provide at the required quality. `three` becomes a frontend dependency.
- **Keep text and controls in the DOM** above the canvas: tags, bubbles, cards and panels
  stay crisp, selectable and accessible, and are never blurred by the lens.
- **Models are project-made GLB files built by deterministic Blender scripts in the
  repository.** Two builds give the same hash. Each asset is recorded with its script,
  hash, triangle count and licence. No third-party models and no generation services,
  as in ADR 0005.
- **Bundle the chosen fonts locally** (Xiaolai SC, Shantell Sans, Noto Serif SC, Courier
  Prime, Noto Sans SC, Nunito, Fraunces; all SIL OFL 1.1) as sliced woff2 files with
  licence files, served from the viewer's own origin. The viewer makes no request to any
  other origin.
- **Scene and drawing stay pure, as in ADR 0005:** for an immutable replay, what is drawn at
  a tick depends only on recorded data up to that tick, the camera and the display
  settings. Motion is presentation only.
- **Performance budget:** at most 400,000 triangles and at least 60 fps for the island view
  at 1600 × 1000 on an integrated GPU while playing a recorded replay at 16 ticks per second
  (spec §3.3, CV-T09).

## Alternatives considered

- **Stay on Canvas 2D (ADR 0005).** Rejected: the owner's direction needs lighting,
  shadows, depth and a 45° view of modelled forms.
- **PixiJS or another 2D WebGL library with pre-rendered sprites.** Rejected: the studies
  showed the material and lighting are the point; pre-rendering every state and angle
  would multiply assets and lose live day and night.
- **Babylon.js or a game engine export.** Rejected: heavier, and fixture evidence suggests
  Three.js can meet the budget: the INT-01 demo drew the island, residents and cards at about
  133 fps and 316,000 triangles on an integrated GPU, at 16 fixture minutes per second. The
  production budget is still to be confirmed on a recorded replay (CV-T09).
- **Third-party asset packs (Kenney, Quaternius) or image-to-3D services.** Rejected for
  now: no fruit trees, cave or matching residents in the packs; services cost money and
  need cleanup; the in-repo Blender scripts reached the approved quality.
- **System fonts.** Rejected: they cannot be bundled and the owner found them too
  ordinary.

## Consequences

- New frontend dependencies: `three` and the seven font packages (or their vendored files).
  The bundle grows by the 3D runtime, the GLB assets (about 1–4 MB) and the font slices
  loaded on demand.
- The asset record is checked against the committed GLB hashes in CI (spec CV-T20).
- A WebGL 2 capable browser is required for the clay view. The pixel-art Canvas renderer
  stays as a flat debug view until the new viewer passes the real-run check CV-T15, and is
  then reconsidered (spec decision D6).
- The asset pipeline adds Blender 5.2 as a tool for asset changes (not for building or
  running the viewer). CI checks the committed GLB hashes, not Blender itself.
- ADR 0005's statements about pure scene data, presentation-only motion and no network
  carry over unchanged.
