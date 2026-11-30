# Task SPEC-01R: Independent review of frontend-design v0.2 and ADR 0015

## Brief

```text
Task ID / title: SPEC-01R — Independent review of the SPEC-01 drafts
Spec baseline (commit SHA): tip of task/SPEC-01-frontend-design-v0.2
Goal: an independent reviewer (who did not write the drafts) checks
  docs/spec/frontend-design-v0.2.md and docs/adr/0015-frontend-rendering-v2.md against
  their sources and reports concrete problems, so the owner can sign them at Gate 3.
Non-goals: rewriting the documents; changing decisions the owner made; code.
Executor: Codex CLI, gpt-6.2 astra, reasoning effort high. The drafts were written by
  Claude Code, so Codex is the independent reviewer.
Allowed files: docs/tasks/post-p3.5/SPEC-01R.md (the Review section below) only.

Sources to check against:
  - Owner decisions: docs/tasks/post-p3.5/ART-00.md, ART-01.md (including "Owner
    decisions after the UI studies"), DE-01.md ("Owner decisions (2026-11-30)"), and the
    D1–D8 table in the spec's section 14.
  - Accepted studies and their Gate 2 notes: SL-02, CH-00, CH-01, ENV-01, UI-01, UI-02A,
    UI-02B, INT-01 (cards under docs/tasks/post-p3.5/, design notes under
    demos/visual-demos/*/DESIGN.md).
  - Existing specs and ADRs: docs/spec/frontend-design-v0.1.md, p1-replay-frontend-v0.1.md,
    interface-contract-v0.1.md, starter-content-v0.1.md, docs/adr/0005-frontend-rendering.md,
    AGENTS.md principles and module boundaries.
  - The display envelope: docs/tasks/post-p3.5/DE-01-proposal.md, and on branch
    task/DE-02-display-envelope (PR #75) docs/spec/display-envelope-v0.2.md and
    backend/src/living_island/contract/display_v2.py. Read them with
    `git show task/DE-02-display-envelope:<path>`.

Check in particular:
  1. Every owner decision appears in the spec or ADR with the right meaning; nothing
     contradicts one.
  2. Every field the spec says the viewer shows exists in display/0.2 (or is explicitly
     marked as waiting for DE-03), with the right meaning (objective record vs resident
     words), and the spec's field names match the DE-02 contract.
  3. Nothing in the spec adds a world rule, predicts, or invents a fact; the display rules of
     section 8 are labelled and justified; the v2 need scale (0–10000) is handled.
  4. Where the spec departs from v0.1, P1 or ADR 0005, it says so and names the change path.
  5. Acceptance checks in section 12 are testable and cover the requirements.
  6. Numbers (budgets, thresholds, sizes, measurements) match the evidence they cite.
  7. Ambiguities a production implementer would trip over.

Deliverable: a Review section in this card: a verdict (PASS, PASS WITH CHANGES, or
  CHANGES REQUIRED), then a numbered list of findings, each with the document, section,
  the problem, the source that shows it, and a suggested fix. Separate blocking findings
  from suggestions. Commit on your own branch (no push, no PR) and report the commit.
```

## Review

**CHANGES REQUIRED.** The clay direction, card layout, font roles and D1–D8 decisions are present.
Gate 3 should wait for corrections to the public-record mapping and for a feasible terrain-clearance
requirement. The existing DE-02 dialogue fixture already exercises several cases the draft would
render incorrectly.

Reviewed the SPEC-01 drafts at `79ce851`, both DE-02 sources named in the brief via
`git show task/DE-02-display-envelope:<path>` at `5348888`, and the accepted INT-01 card, design
notes and measurements at `724ce2c`. The INT-01 card on the SPEC-01 branch contains only the brief.
The review also covered ART-00, ART-01, DE-01 and its proposal, the seven preceding study cards and
their Gate 2 notes, the UI design notes, the four earlier specs, ADR 0005 and the repository
boundaries.

### Blocking findings

1. **Frontend spec §§4.5, 5.4, 7 — speech attribution.** The table covers only nonempty model speech
   and empty rule speech. In DE-02's `frontend/tests/fixtures/display-v2/dialogue.json`, Ryan emits
   an empty model statement and an empty fallback refusal, and rule-controlled Ella says “Another
   request”. Applying the draft would lose recorded words or supply words the speaker never said.
   Use the event's `speech_origin` and `payload.text` for each line, preserve nonempty text verbatim
   across languages, leave model-authored empty text empty, and label an empty rule or fallback
   rendering as a template. Keep act and terms outside the quote, including in reply previews. Read
   the speaker and addressee from the spoken row, and actual listeners only from hearings joined by
   utterance ID. An addressed line can have zero listeners. Show each pair's first and last public
   line ticks and keep same-tick lines in sequence order. Exercise these cases in CV-T05. See DE-02
   “Public events” and DE-01 proposal “Speech, promises and delivery”.

2. **Frontend spec §5.4 — obligations and delivery.** “Giver → receiver, item and quantity” cannot
   represent a promise to be at a tile by a specified tick. Even an item request can put the
   addressee in the promisor role. A standing “promise, not yet done” stamp would also assert a
   fulfillment status the export never evaluates. DE-02 `AgreementPayload` and `SpokenPayload` use
   WAP `Terms`. Render `promisor_id`, `promisee_id`, `due_tick` when present, and the recorded
   `what` variant (give an exact item or an archetype and quantity, return an item, be at a
   position, or contribute work). Label the acceptance as a dated promise. For a separate give
   receipt, read the parties from `payload.from.id` and `payload.to.id` on the two held endpoints.
   Test a non-item proposal, a request in the reverse direction, and an acceptance followed by an
   independent transfer. See DE-01 D4 and DE-02 “Public events”.

3. **Frontend spec §§5.3–5.4 — self-report lifetime.** “Latest self-report” conflates two fields
   with different lifetimes. In the same DE-02 fixture Ryan sets an intention and gives a reason,
   then clears the intention on a continue turn. A reason-only row can also leave an older intention
   in place. Apply `intention.set`, `intention.clear` and null as set, end and no update. Show
   `reason` only at its decision tick, preserve the author's words, and date the intention. Test
   seeking in both directions across set, clear and public emission. A report at decision tick *t*
   does not put speech on the map before its settlement at *t+1*. See DE-02 “Dated self-reports” and
   `SelfReport` in `display_v2.py`.

4. **Frontend spec §§4, 5.4–5.5, 12 — Watch and inspection inputs.** Section 4 assigns all values to
   the public envelope, while the failed-speech row names “IA feedback records” as a source under a
   display/0.2 heading. Feedback alone has no attempted wording. State DE-01 D2, D3 and D5
   explicitly. Watch opens one portable file with the compatibility island's physical projection.
   Debug can attach a separate optional IA directory matched to that replay. Reference DE-02
   “Publication and optional inspection” for the join from committed submission to the same
   speaker's next-boundary feedback with a failure code and null utterance ID. Missing evidence
   stays unresolved. Likewise, attribute a cited fragment to the resident using the adopted attempt
   and verified sent part. Exercise absent and mismatched IA and a private-only sentinel in CV-T06.
   A legitimate public quote can also occur in IA, so string equality with private data alone cannot
   establish a leak.

5. **Frontend spec §§4.1, 4.3–4.4, CV-T04 — impossible clearance.** A disc of radius 0.75 tile
   around *every* land-tile centre covers the entire interior of contiguous land. Even a tile corner
   is only √0.5 ≈ 0.707 tile from its centre. There is nowhere to put the required woodland scatter.
   INT-01 measured clearance along specific occupied poses and paths. Its test never established
   clearance on every tile simultaneously. The draft also centres a sleeper where the landmark rule
   requires an offset. Specify and demonstrate a feasible drawing rule, for example fading
   intersecting decorative meshes for the displayed pose while keeping terrain and landmark anchors
   fixed. Define placement when a sleeper or two residents share a landmark tile. Check those cases
   and an actual recorded movement segment while preserving the recorded coordinates.

6. **Frontend spec §§4.1, 9, CV-T01–02 — invalid map input.** Section 4.1 requires a marker for an
   unknown symbol. DE-02 `DisplayReplay.map` reuses `ReplayMap`, whose `MapRow` admits only the nine
   terrain symbols and whose legend is fixed. An unknown symbol must fail import before rendering.
   Route it to CV-T01 and verify that the loaded replay and tick survive. Run CV-T02 on admitted
   maps. This preserves AGENTS.md's single validation boundary.

7. **Frontend spec §§4.3, 4.6, 5.1, 9, 13 — time and recorded evidence.** DE-02 supplies tile
   displacements, emissions and hearings, and a clock with day-start and day-end hours. It has no
   recorded social heading, sustained listening pose or dusk interval. INT-01 supplied these from
   fixture functions. Map direction to recorded displacement and social cues to the recorded event
   and its tick, including speech during another action. Specify dusk as a visual transition
   relative to the run's clock, keep the day/night text on the recorded interval, and list the
   departure from v0.1 §3.4's binary tint. Also settle whether later public marks may appear on the
   seek bar. UI-01's ruler indexes future seek targets, whereas §9 restricts everything shown to
   tick *t*. State the navigation rule and test that seeking back hides later words, hearings,
   reports and transfers from the scene and cards.

8. **Frontend spec §§3.3, 5.1, 11–13 and ADR 0015 “Alternatives considered” — playback and benchmark
   units.** INT-01 measured 133.28 fps, 48 draw calls and 316,125 triangles at 16 *fixture minutes*
   per second on Iris Xe. P1 §4.2 specifies 1, 2, 4, 8 and 16 *recorded ticks* per second. With a
   ten-minute tick, the fastest production speed is 160 world minutes per second. Name the
   production speeds, step and seek units, and retain or explicitly amend P1 §4.2. Describe INT-01
   as fixture evidence in the ADR. Run CV-T09 at the specified production speed with a named replay,
   viewport, DPR and sampling interval. Verify that playback visits the recorded ticks as well as
   meeting the rendering budget.

9. **Frontend spec introduction, §§5.3, 5.5, 12–13 — inherited behavior and change path.** The
   introduction omits v0.1 §5 from the replacements listed in §13. P1 §4.3 still calls for raw needs
   and bars, previous-tick changes and action timing, while the new card lists four values and an
   action footer. P1 §4.4's failure filter also names the retired `action_interrupted`; DE-02 emits
   `action_stopped`. State where each retained diagnostic is accessible and map event filters to the
   v2 fields. Align the introduction and change table, identify DE-02 as the replacement for
   interface-contract §5a and affected P1 fixture/validation rules, and name any deliberate
   interaction changes for Gate 3. Add checks for the surviving FE-02 debugging functions and the
   shared-tile, corpse and dropped-item cases claimed from PF-T03.

### Suggestions

10. **Frontend spec §§8.1–8.3, CV-T08 — threshold edges.** The 0–10000 scale, interim 30%/40%
    cutoffs and absence of a health urgency threshold agree with INT-01, DE-02's `condition_bounds`
    and starter-content §§4.1, 5.1. Specify the comparator at equality for future recorded
    thresholds. WAP §5.3 counts a downward crossing at or below the threshold, while the fixture
    display rule says “below”. Add values just below, at and above each cutoff, the precedence case
    with two low needs, and a health-only case on each side of DE-03. Apply the interim rule by
    envelope capability so earlier display/0.2 files stay readable.

11. **Frontend spec §§2.2, 4.2, CV-T03–04a — visual caps.** The fruit checks reference an unnamed
    tree maximum and hand cap. DE-02's `stock` and `fruit_count` are recorded counts. INT-01
    attached two hand apples for its fixture, while v0.1 §9 capped the canopy at eight. Name the
    presentation capacities or derive them from documented model slots. Test zero, cap and
    cap-plus-one, with the visible count capped and the numeric count exact. Also test the same
    canteen moving between two different holders, including zero servings.

12. **Frontend spec §§5.2, 6.3, 11–12 — reproducible visual checks.** INT-01 reserves 0.30 tile from
    the projected head centre to *each edge* of the square. “A square of 0.30 tile” can halve that
    clearance. Give the half-extent, state how preferred sides work for an unfamiliar roster, and
    require expected pins to remain visible in the busy-window test so hiding them all cannot pass.
    Name the greyscale treatments to check (§5.4 lists eight rows, §6.3 says seven) and the minimum
    supported viewport or its pending owner decision. INT-01 verified two sizes and did not
    establish a smaller minimum.

13. **Frontend spec §§1–3, 6.3, 10, 12 and ADR 0015 “Consequences” — evidence for the production
    port.** Pin the INT-01 design and token source to its accepted revision until available beside
    the spec. Extend acceptance to cover the criteria that a generic end-to-end playback can miss.
    Check landmark and resident recognition at real viewing sizes by day and night (SL-02, CH-00,
    CH-01 and ENV-01 Gate 2), unchanged camera and playback on selection, D6's flat Debug view, D7's
    unfamiliar resident, D8's distance-dependent lens and reduced motion. Check GLB hashes and asset
    records as the ADR promises. For CV-T12, distinguish bundled same-origin font loads from
    external requests. INT-01 counted zero *external* requests while loading local font slices.

## Author response (Claude Code, 2026-11-30)

All thirteen findings were accepted and addressed in `frontend-design-v0.2.md` and ADR 0015:

1. §4.5, §5.4, §7: text by origin and emptiness; act and terms outside the quote; listeners only
   from hearings; zero-listener lines; pair first/last ticks; `seq_in_tick` order; CV-T05 cases.
2. §5.4: terms with roles, due tick and every `what` variant; agreements as "promise made at
   tick t" without status; deliveries from held endpoints; other transfers not marked; CV-T05.
3. §5.3: intention as dated set/clear state, reason only at its tick; CV-T05a.
4. §4, §5.5: D2, D3, D5 stated; optional bound IA; failed-speech join and unresolved case;
   cited-fragment attribution; CV-T06 by field with sentinels and absent/mismatched IA.
5. §4.1, §4.3: feasible rule — decorative scatter fades on intersection with the displayed pose;
   landmark stand points; sleeper and shared landmark tile; CV-T04.
6. §4.1, CV-T01/02: unknown symbols fail import; CV-T02 on admitted maps.
7. §4.3, §4.6, §9, §13: facing from displacement; social turn only on recorded speech ticks;
   transition relative to the recorded day hours; binary tint departure listed; seek-bar marks
   raised to the owner as D9.
8. §3.3, §5.1, §13, ADR: production speeds in recorded ticks (P1 §4.2 kept); INT-01 labelled
   fixture evidence; CV-T09 at 16 ticks per second on a named replay.
9. Intro, §5.3, §5.5, §13: replacements aligned; P1 §4.3 diagnostics in Debug; failure filter
   on `action_failed` and `action_stopped`; interface-contract replacement named; CV-T04b,
   CV-T19.
10. §8.3: "at or below" for recorded thresholds; edge, precedence and health cases in CV-T08; no
    capability switch because DE-03 amends the unreleased format.
11. §4.2, §4.3: caps named (canopy 8, hand 2, pile 3) with tests at 0, cap, cap + 1; canteen holder
    change and zero servings.
12. §5.2, §6.3, §11: half-extent 0.30; side preference by roster parity; all expected pins must be
    visible; nine greyscale treatments; supported sizes limited to the verified two.
13. Intro, §6.3, §12, ADR: INT-01 pinned at `724ce2c`; CV-T16 to CV-T20 cover recognition,
    interaction, D6–D8, reduced motion and asset hashes; CV-T12 by origin.
