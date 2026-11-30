# ART-01: Wave-3 base and the two UI direction studies

## State

`task/ART-01-wave3-base` merges `task/ART-00-direction-b` with the accepted wave-2
branches: CH-01 (clay residents, chestnut follow-up), ENV-01 (clay island after the
boundary rework), UI-01 (first UI study) and DE-01 (display envelope proposal with the
owner's decisions).

## Owner decisions (2026-11-30)

- DE-01 D1 to D5 as recommended (see [DE-01](DE-01.md#owner-decisions-2026-11-30)).
- A resident card may show an expression derived from recorded needs by a fixed,
  documented display rule, labelled as based on needs, never as the resident's feeling.
- The map style (ENV-01 island, CH-01 residents) is approved.
- UI-01's look is not adopted. It is the generic default an agent produces without a
  concrete visual reference. The owner reviewed five reference directions and chose to
  study two combinations side by side:
  - **UI-02A "Observation desk"**: B (UI as physical objects on the observer's desk)
    with E (storybook speech and lettering).
  - **UI-02B "Tabletop cards"**: C (board-game cards and tokens) with D (map-native
    minimal cues).

## Reference images

Private reference images (Steam store screenshots of other studios' games) are kept
outside every repository at `F:/p35-w1/ui-refs/desk/` and `F:/p35-w1/ui-refs/cards/`.
Executors look at them; nobody copies, traces or commits them. The repository is
public.

## Wave 3

| Card | Work | Port | Worktree |
| --- | --- | --- | --- |
| [UI-02A](UI-02A.md) | Observation desk UI study | 5196 | `F:/p35-w1/ui02a` |
| [UI-02B](UI-02B.md) | Tabletop cards UI study | 5197 | `F:/p35-w1/ui02b` |

Both studies use the same three screens, the same data and the same map plates so the
owner can compare them image for image. Their allowed files do not overlap. Shared rules
from [ART-00](ART-00.md) still apply (Codex CLI, gpt-6.2 astra, reasoning effort high;
commit on your own branch, no push, no PR; no downloads, no paid or online generation,
no new npm dependencies).

Integration (INT-01), the production UI specification (SPEC-01) and the display envelope
implementation (DE-02) follow once the owner picks a UI direction.

## Owner decisions after the UI studies (2026-11-30)

- UI-02A and UI-02B passed Gate 2 and are merged into this base.
- **UI direction: UI-02B "Tabletop cards" is the base, with UI-02A's typography**:
  residents' own words in a handwritten face; world records (templates, requests,
  agreements, deliveries, values) in a printed or typed face with stamp and receipt
  treatments.
- **Font set ③** (all SIL OFL 1.1, bundled locally, never loaded from the network):

  | Role | Chinese | Latin |
  | --- | --- | --- |
  | Residents' own words (speech, self-report) | Xiaolai SC (小赖字体) | Shantell Sans |
  | World records | Noto Serif SC (思源宋体) | Courier Prime |
  | Interface | Noto Sans SC (思源黑体) | Nunito |
  | Headings | Noto Serif SC (bold) | Fraunces |

- Not yet decided by the owner, defaulted in INT-01 and to be confirmed in SPEC-01:
  detail views use a light backdrop that matches Watch (UI-02B used a dark one); the
  resident card keeps UI-02B's card anatomy with softer game styling.

## Wave 4

| Card | Work | Port | Worktree |
| --- | --- | --- | --- |
| [INT-01](INT-01.md) | Integrated viewer demo: live clay island, clay residents, chosen UI and fonts, driven by the fixture timeline | 5198 | `F:/p35-w1/int01` |

SPEC-01 (production UI specification and the ADR that supersedes ADR 0005) is drafted by
Claude Code in parallel. DE-02 runs separately from main.
