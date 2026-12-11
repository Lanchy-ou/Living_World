# Asset library plan v0.1

Status: accepted by the owner on 2026-12-08 ("都同意你的，执行吧": all of §6 as proposed).
Proposed by Claude Code the same day, at the owner's request. The owner decided that the
world asset library is built ahead of need, not only when a run needs it. Nothing here
changes a frozen spec.

Progress (2026-12-11): the Tier A and Tier B tasks of §5 are merged: CH-02 (#84), ART-03 (#85),
CH-03 (#87), ART-04 (#89) and the follow-up LIB-01 (#90). The "later" row of §5 became the
[starter display plan](starter-display-plan-v0.1.md) (DE-04a, DE-04b and FE-06, merged).
No Tier C study card has been written under this plan; the
[asset expansion plan](asset-expansion-plan-v0.1.md) took up new landforms and towns as
dev-only kits. See the [post-P3.5 card index](../tasks/post-p3.5/README.md).

## 1. Goal

Build a clay asset library for everything the world can already contain but the viewer
cannot draw yet, and for the residents the next runs need. The work stays ahead of the
viewer, so content that lands in the world later has its look ready.

## 2. Rules

1. **Library is not scene.** frontend-design-v0.2 §2.1 ("No implied rules") stays in force
   for what Watch shows. An asset may be built, reviewed and committed to the library
   before the world uses it. It enters the Watch scene only when the recorded data carries
   the matching thing. A library asset is never placed on the map as decoration.
2. **Pipeline as §3.2.** Each asset comes from a deterministic Blender 5.2 script in the
   repository, exported as GLB; two builds give the same SHA-256. Project-original only:
   no third-party models, no generation services.
3. **One catalogue.** Every asset has one catalogue row: the world id it stands for (pack,
   archetype or instance, state), its script, file, SHA-256, triangle count, distance
   detail and licence. A test checks the committed files against the catalogue, as the
   present asset records do.
4. **Same material family.** Assets use the stage clay material and its lighting
   (ART-02), so a new piece sits in the scene without restyling.
5. **Budgets.** A ground item at most 1,500 triangles at Close; a deposit or structure at
   most 6,000; a resident at most 15,000 (§3.3). Island detail is simplified as for the
   present scatter. The Island scene budget (400,000) holds with every new piece placed.
6. **Review in isolation.** A specimen gallery page shows each asset alone, at the three
   camera stops, by day and at night, with its states side by side. Gate 2 judges assets
   there, not on the map.

## 3. What the world already contains

The viewer draws the compatibility island (`compat-v1`): fruit trees, fruit, the canteen,
the spring, the cave, rocks, woods and the coast. The frozen starter pack `starter-v1`
(starter-content-v0.1 §5) adds content that no viewer can draw today, because
display/0.2 represents the compatibility island only.

| Group | World ids (starter-content-v0.1) | States the look needs |
|---|---|---|
| Deposits (6 kinds, 10 placements, §5.8) | `deposit` holding `clay_lump`, `grass_tuft`, `stone`, `flint_nodule`, `branch`, `vine` | full, partly gathered, empty; grass and deadwood regrow |
| Raw items (6) | `stone`, `flint_nodule`, `branch`, `vine`, `grass_tuft`, `clay_lump` | carried in the hand, lying on the ground, a small pile |
| Made items (5) | `sharp_flake`, `cord` (grass and vine), `unfired_pot`, `clay_pot`, `stone_axe` | carried, on the ground; the pot unfired and fired |
| Spoilage (1) | `rotten_fruit` | on the ground, beside fresh fruit |
| Structures (3) | `campfire`, `shelter_site`, `shelter` | fire unlit, burning, burnt out; site at its work stages; shelter built, occupied at night |

The v2 resident profiles are five: `explorer`, `cautious`, `cooperative`, `bold` and
`maker` (`content/characters/v2/`). Only Ella, Mia and Ryan have designs and expression
art; any other resident is the neutral figure (D7).

## 4. Library tiers

**Tier A: world-backed, build now.** Everything in §3: the 6 deposit kinds, the 12 items
and the 3 structures with their states. Also new action poses for the starter verbs that
the present poses cannot show: gathering, striking, crafting, building and tending a fire.

**Tier B: residents, build now.** Two new residents for the `bold` and `maker` profiles.
They follow the CH-00 → CH-01 → FE-02 route: an owner-approved design sheet (silhouette,
outfit, colours, five expressions), then the clay model and face atlas, then production
in `residents.glb`. With them a five-resident run has five distinct residents.

**Tier C: look studies only.** Ideas the world does not contain: terrain relief, new
landforms, weather, seasons, animals, boats. They may be explored as studies under
`demos/visual-demos/` (like SL-01 to INT-01), never in the production library, until a
world or spec change makes them real. Terrain relief is a frontend-design-v0.2 change and
needs the owner.

## 5. Proposed tasks

ACC-01's changes (as of `68cc001`) touch no file ART-03 owns and remove nothing under
`frontend/public/`, so ART-03 starts beside it from `be0076e`.

| Order | Task | Scope | Depends on |
|---|---|---|---|
| 1 | ART-03 | Catalogue and specimen gallery; the 6 deposit kinds and the 12 items (Tier A) | none (disjoint from ACC-01) |
| 1 | CH-02 | Design sheets for the `bold` and `maker` residents, for owner approval | none (sheets only) |
| 2 | ART-04 | The 3 structures with their states, and the starter-verb poses | ART-03 (catalogue) |
| 2 | CH-03 | The two new residents in clay, face atlases, into `residents.glb` | CH-02 approved |
| later | DE-04, FE-06 | A display envelope that carries starter-v1 content, and Watch drawing it | a starter-v1 run worth showing; owner |

ART-03 and CH-02 own disjoint files, so they can run at the same time. Until DE-04 and
FE-06 exist, Tier A assets are seen only in the specimen gallery.

## 6. Owner decisions (2026-12-08)

1. The rule "library is not scene" (§2.1): accepted.
2. The order in §5: accepted.
3. New residents' names: proposed with the CH-02 sheets and approved with them.
4. Tier C studies: not started now; they wait until Tier A and B are in the library.
5. Executors: Claude Code sessions; Fable 5.2 for look work (as ART-02 and FE-04), Opus 5.5
   for catalogue and tooling.

Open: CH-00 made its sheets with Codex's built-in image generation (owner decision,
2026-11-30). Claude Code sessions cannot generate images, so CH-02 needs the owner to
choose how its sheets are made.
