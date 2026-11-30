# ART-00: Art direction decision and the wave-2 batch

## Decision

- **2026-11-30, owner: the viewer adopts direction B, "soft clay diorama"** as studied
  in [SL-02](SL-02.md). Direction A ([SL-01](SL-01.md)) stays as a record only.
- The [CH-00](CH-00.md) sheets are the identity reference for Ella, Mia and Ryan.

The owner did not rule on four points raised in the CH-00 Gate 2 review. Wave-2 cards
use these defaults; the owner may override any of them before CH-01 starts.

| Point | Default used by CH-01 |
| --- | --- |
| Age read (head about 1/3 of height) | Keep the sheet proportions as drawn. |
| Mia's braid | Hangs in front of her right shoulder; hidden from behind, partly visible from her right side only. |
| Ryan's height | About 5% taller than Ella and Mia, as the brief asked. |
| "Hungry" face | Draw a weak, droopy hungry face (inner brows up, eyes half open, small open mouth), not licking lips. |

## Base branch

`task/ART-00-direction-b` merges `task/SL-01-style-slice` (slice A, reference notes),
`task/SL-02-clay-slice` (slice B, Gate 2 pass) and `task/CH-00-resident-sheets`
(sheets, Gate 2 pass). Every wave-2 task branches from its tip.

## Wave 2

All four run at the same time. Their allowed files do not overlap.

| Card | Work | Port | Worktree |
| --- | --- | --- | --- |
| [CH-01](CH-01.md) | Model the three residents in clay from the sheets | 5194 | `F:/p35-w1/ch01` |
| [ENV-01](ENV-01.md) | Environment pass on the clay island | 5193 | `F:/p35-w1/env01` |
| [UI-01](UI-01.md) | Five-view UI study in the clay direction | 5195 | `F:/p35-w1/ui01` |
| [DE-01](DE-01.md) | v2 display envelope proposal (documents only) | none | `F:/p35-w1/de01` |

Shared rules for every wave-2 executor:

- Read `AGENTS.md`, [art-references.md](art-references.md), this file and your card.
- Executor: Codex CLI, gpt-6.2 astra, reasoning effort high (owner, 2026-11-30).
  Gate 2: Claude Code. Gate 3: the owner.
- Commit on your own branch. No push, no PR, no merge.
- No downloads, no online or paid generation services, no new npm dependencies.
  Blender is `E:/Tools/blender-5.2.5-windows-x64/blender.exe`.
- Four tasks share one laptop. Keep Blender and browser capture runs short, and stop
  any dev server you started before you hand off.
- Use your card's port for any dev server; ports 5190 and 5192 may be in use.

A later integration task (INT-01) brings CH-01's residents and ENV-01's environment into
one scene, and UI-01's design into the production plan.
