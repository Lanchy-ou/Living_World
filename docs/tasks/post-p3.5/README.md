# Post-P3.5 card index

Every task card in this folder, as of `main` at `2e43f55` (2026-12-11). Each status comes
from the card's own Gate 2, Gate 3 or Handoff section, and each merge from
`git log --merges --first-parent main`. A card's "Required fields" often still say
`READY_FOR_REVIEW`; a later Gate 2 or Gate 3 section on the same card records the outcome,
and that is the status given here.

All the work below is merged except where a row says otherwise. Cards written during the
viewer studies landed on `main` together, as one squashed commit, in
[LAND-01](LAND-01.md) (#76).

## Plans

| Plan | On `main` |
| --- | --- |
| [Clay viewer plan](../../plans/clay-viewer-plan-v0.1.md) | #76 (`1105398`, 2026-11-30), with LAND-01 |
| [Asset library plan](../../plans/asset-library-plan-v0.1.md) | #88 (`081fb96`, 2026-12-08) |
| [Starter display plan](../../plans/starter-display-plan-v0.1.md) | #91 (`6e4e36e`, 2026-12-09) |
| [Asset expansion plan](../../plans/asset-expansion-plan-v0.1.md) | #92 (`0c7e36a`, 2026-12-09) |

## Cleanup and documentation

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [CL-01](CL-01.md) | Remove the v1 engine from `main` | Accepted at Gate 2 (Codex recheck GATE2_PASS) | #74, `98d0451` (2026-11-29); v1 kept at the `v1-archive` tag |
| [DOC-01](DOC-01.md) | Overview docs refresh after the post-P3.5 work | Accepted (Gate 2 pass; owner signed Gate 3, 2026-12-11) | #107, `66f9a19` (2026-12-11) |
| [OPS-01](OPS-01.md) | Configurable temp root and cleanup for tests and heavy runs | Accepted at Gate 2 (Claude Code, 2026-12-11) | Lands with this card's PR |

## Display envelope and specification

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [DE-01](DE-01.md) | v2 display envelope proposal | Gate 2 PASS, accepted; owner decisions D1–D5 (2026-11-30). Supporting file: [DE-01-proposal.md](DE-01-proposal.md) | #75, `14d67c6` (2026-11-30), with DE-02 |
| [DE-02](DE-02.md) | Implement the v2 display envelope | Gate 3 signed by the owner (2026-11-30) | #75, `14d67c6` (2026-11-30) |
| [SPEC-01](SPEC-01.md) | Production UI specification v0.2 and ADR 0015 | Accepted, owner Gate 3 (2026-11-30) | #76, `1105398` (2026-11-30), with LAND-01 |
| [SPEC-01R](SPEC-01R.md) | Independent review of frontend-design v0.2 and ADR 0015 | Review done; all thirteen findings accepted and addressed by the author | #76, `1105398`, with LAND-01 |
| [LAND-01](LAND-01.md) | Land the signed viewer design on `main` | Handoff READY_FOR_REVIEW (the owner reviews the pull request) | #76, `1105398` (2026-11-30) |
| [DE-03](DE-03.md) | Carry the run's need thresholds in the display envelope | Gate 2 PASS | #77, `1408c6f` (2026-11-30) |
| [DE-04a](DE-04a.md) | Specify the `display/0.3` envelope for pack entities | Gate 3 signed by the owner (2026-12-09, "Sign as proposed"). Supporting file: [DE-04a-inventory.md](DE-04a-inventory.md) | #93, `51a4de4` (2026-12-09) |
| [DE-04b](DE-04b.md) | Export `display/0.3` and bundle the scripted craft run | Gate 2 PASS (the plan sets no Gate 3) | #94, `ad55b24` (2026-12-09) |

## Viewer and UI

Studies first (wave 1 to wave 4 of the studies, run from [ART-00](ART-00.md) and
[ART-01](ART-01.md)), then the [clay viewer plan](../../plans/clay-viewer-plan-v0.1.md)
tasks.

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [SL-01](SL-01.md) | Style slice A, gradient atlas and chiselled low poly | Handoff READY_FOR_REVIEW; the owner chose direction B, so slice A stays as a record only ([ART-00](ART-00.md)) | #76, `1105398`, with LAND-01 |
| [SL-02](SL-02.md) | Style slice B, soft clay diorama | Gate 2 PASS, accepted as a study; adopted by the owner as the art direction (2026-11-30) | #76, `1105398`, with LAND-01 |
| [ART-00](ART-00.md) | Art direction decision and the wave-2 batch | Decision record (owner, 2026-11-30). Supporting file: [art-references.md](art-references.md) | #76, `1105398`, with LAND-01 |
| [ART-01](ART-01.md) | Wave-3 base and the two UI direction studies | Decision record (owner, 2026-11-30): UI-02B as the base with UI-02A's typography, font set ③ | #76, `1105398`, with LAND-01 |
| [ENV-01](ENV-01.md) | Environment pass on the clay island | Gate 2 re-review PASS, accepted; map style approved by the owner ([ART-01](ART-01.md)) | #76, `1105398`, with LAND-01 |
| [UI-01](UI-01.md) | Five-view UI study in the clay direction | Gate 2 PASS, accepted as a study; its look was not adopted ([ART-01](ART-01.md)) | #76, `1105398`, with LAND-01 |
| [UI-02A](UI-02A.md) | UI study "Observation desk" (B + E) | Gate 2 PASS, accepted as a direction study; its typography was adopted | #76, `1105398`, with LAND-01 |
| [UI-02B](UI-02B.md) | UI study "Tabletop cards" (C + D) | Gate 2 PASS, accepted as a direction study; chosen as the UI base | #76, `1105398`, with LAND-01 |
| [INT-01](INT-01.md) | Integrated viewer demo | Gate 2 PASS, accepted as the integration reference for SPEC-01 | #76, `1105398`, with LAND-01 |
| [FE-01](FE-01.md) | Viewer core and island scene | Gate 2 PASS, three items carried to FE-04 | #79, `5a1f763` (2026-11-30) |
| [FE-02](FE-02.md) | Clay residents: assets and resident model | Gate 2 re-review PASS | #80, `ce964b6` (2026-11-30) |
| [FE-03](FE-03.md) | Watch models, theme and languages | Gate 2 PASS, one item carried to FE-04 | #78, `db4c196` (2026-11-30) |
| [FE-05](FE-05.md) | Debug mode | Gate 2 PASS, accepted | #81, `8e97813` (2026-12-07) |
| [FE-04](FE-04.md) | Watch integration | Gate 2 PASS, accepted | #83, `be0076e` (2026-12-08) |
| [ACC-01](ACC-01.md) | Showcase run and viewer acceptance | Gate 2 PASS; the owner signed Gate 3 for the clay viewer plan (2026-12-08) | #86, `cafc4df` (2026-12-08) |

## Art and asset library

The resident art of the studies, then the [asset library plan](../../plans/asset-library-plan-v0.1.md).

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [CH-00](CH-00.md) | Resident design sheets | Gate 2 PASS as a modelling and decal reference; the owner made the sheets the identity reference ([ART-00](ART-00.md)) | #76, `1105398`, with LAND-01 |
| [CH-01](CH-01.md) | Clay residents from the design sheets | Gate 2 PASS, accepted as the resident reference for direction B | #76, `1105398`, with LAND-01 |
| [ART-02](ART-02.md) | Component quality pass | Gate 2 PASS after one rework round | #82, `282cc72` (2026-12-08) |
| [CH-02](CH-02.md) | Design sheets for two new residents | Gate 3 signed by the owner (2026-12-08): the sheets and the names Leo and Hana | #84, `c2ae6bb` (2026-12-08) |
| [ART-03](ART-03.md) | Asset library: catalogue, gallery, deposits and items | Gate 2 PASS | #85, `fefedd9` (2026-12-08) |
| [CH-03](CH-03.md) | Leo and Hana in clay | Gate 2 PASS | #87, `886950f` (2026-12-08) |
| [ART-04](ART-04.md) | Asset library: structures and starter-verb poses | Owner verdict at the checkpoint (2026-12-08); Gate 2 PASS | #89, `2b1fbfc` (2026-12-09) |
| [LIB-01](LIB-01.md) | Keep the asset library's dev-only files out of the production build | Gate 2 PASS | #90, `5ece39d` (2026-12-09) |

## Asset expansion

The [asset expansion plan](../../plans/asset-expansion-plan-v0.1.md): round 1 (ART-05,
ART-06), the follow-ups and round 2 (ART-07 to ART-09). The kits stay dev-only; see
[MAP-01 and FE-07](#map-and-watch) for where they are used.

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [ART-06](ART-06.md) | Town kit, round 1 (pre-industrial small town) | Gate 3 PASS (owner, 2026-12-09) | #96, `e632916` (2026-12-09) |
| [ART-05](ART-05.md) | Landform kit, round 1 (temperate and snow) | Owner decisions at Gate 3 (2026-12-09), rework, Gate 2 re-check PASS | #97, `fe29f62` (2026-12-09) |
| [ART-07](ART-07.md) | Town kit follow-ups and the Blender README | Gate 3 signed by the owner (2026-12-10) | #99, `a0c4759` (2026-12-10) |
| [ART-09](ART-09.md) | Town kit, round 2 (bridges, workshops and a market) | Gate 3 signed by the owner (2026-12-10) | #103, `04af08c` (2026-12-10) |
| [ART-08](ART-08.md) | Landform kit, round 2 (desert and wetland) | Gate 3 signed by the owner (2026-12-10) | #104, `875be62` (2026-12-11) |

## Map and Watch

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [FE-06](FE-06.md) | Watch draws `starter-v1` entities and work poses ([starter display plan](../../plans/starter-display-plan-v0.1.md)) | Gate 3 PASS (owner, 2026-12-09) | #95, `a942a79` (2026-12-09) |
| [MAP-01](MAP-01.md) | A generated large map from the kits (dev-only demo) | Gate 3 signed by the owner (2026-12-10) | #101, `11afc82` (2026-12-10) |
| [FE-07](FE-07.md) | The island in Watch drawn with the landform kit | Gate 3 signed by the owner (2026-12-10): the look and four amendments | #102, `4d03632` (2026-12-10) |

## Residents and pilots

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [LR-02](LR-02.md) | One model resident lives in `starter-v1` | Gate 3 signed by the owner (2026-12-09); paid pilot CNY 0.89 of CNY 5 | #98, `34e83fa` (2026-12-09) |
| [LR-03](LR-03.md) | Fix the resident findings offline before a multi-resident pilot | Gate 3 signed by the owner (2026-12-10) | #100, `3e6ee4b` (2026-12-10) |
| [LR-04](LR-04.md) | Five model residents, one game day, memory on and off (paid pilot) | Gate 3 signed by the owner (2026-12-11); paid pilot CNY 4.83 of CNY 20; findings in OQ-LR04-1 | #105, `375b0fe` (2026-12-11) |

## Quality

| Card | Title | Status | Where it ended |
| --- | --- | --- | --- |
| [QX-01](QX-01.md) | Render quality study (Watch, two GPUs) | Gate 3 signed by the owner (2026-12-11): both tiers, no ambient occlusion yet, the 400,000-triangle limit stays. Supporting file: [QX-01-report.md](QX-01-report.md) | #106, `2e43f55` (2026-12-11): card, report and evidence only. The study code is not merged; it stays on `task/QX-01-render-quality-study` as the report's reference |

## Evidence

[evidence/](evidence/) holds one folder per card that produced evidence, named by the card
ID. The [evidence README](evidence/README.md) explains why the viewer studies' screenshots
are not on `main` (LAND-01 left them out).
