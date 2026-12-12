# Task MT-01S: Spec amendment text for CR-MT-01 (mountain travel)

MT-01 (`task/MT-01-mountain-travel`, `193887f`) implements CR-MT-01, which the owner
approved on 2026-12-12 (see `docs/spec/open-questions.md`, "CR-MT-01", including the
owner disposition). The frozen spec text was not amended. Under the source-of-truth order
(spec > ADR > product > code) the code now disagrees with the spec, so MT-01 cannot merge
until the spec says what the code does. This task writes that amendment, as a proposal
the owner signs. It changes no code.

## Brief

```text
Task ID / title: MT-01S — Spec amendment text for CR-MT-01
Spec baseline (commit SHA): 193887f (MT-01 result, on main 69a9ea8).
Executor: Codex CLI, gpt-6.3-astra, effort high. No sub-agents.
Gate 2: Claude Opus (reviews MT-01 and this amendment together). Gate 3: the owner signs
  the amended spec text.
Goal:
  1. Read CR-MT-01 and its owner disposition, the MT-01 card and Handoff, and the MT-01
     code (backend/src/living_island/world/v2/engine/relief.py and the other files in
     `git diff 69a9ea8...193887f`).
  2. Amend exactly the sections CR-MT-01 names: docs/spec/world-rules-v0.1.md §4.2 and §5,
     docs/spec/world-engine-v0.1.md §4 and §9, docs/spec/world-agent-protocol-v0.1.md §4.
     Plus any other spec line the MT-01 code contradicts (find them; for example the
     snapshot or map-identity sections, the starter-content spec if spring-ridge is a new
     content file, the decision-loop spec if move_to now picks a route by stamina band).
     Each amendment is the smallest text that states what MT-01 does: the elevation
     field bound to the static map and its identity, the uphill charge (positive
     elevation difference x map-supplied rate) in phase 5 on top of the moving tick, no
     refund downhill, the navigator choice by stamina band (low and critical economical;
     moderate, good, strong unchanged; frontier priced as level grass), the
     provisional demonstration rate of 40, and that worlds without an elevation layer
     keep the original costs and snapshot bytes. Mark each amended block
     "Amended by CR-MT-01 (2026-12-12), pending owner signature" and keep the old
     text's meaning for worlds without elevation.
  3. Mark CR-MT-01 in open-questions.md "Spec text drafted in MT-01S; awaiting owner
     signature" (do not mark it resolved).
  4. Handoff in this card: a table of every amended section with the old and new
     sentence(s), and every place you checked and left unchanged, with the reason.
Non-goals: no code or test change, no change to other CRs, no new rule beyond what
  MT-01's code and the owner disposition already state. If the code and the owner
  disposition disagree, do not pick: list it as an open question in the Handoff.
Allowed files: docs/spec/world-rules-v0.1.md, docs/spec/world-engine-v0.1.md,
  docs/spec/world-agent-protocol-v0.1.md, and only if the code contradicts them
  docs/spec/starter-content-v0.1.md and docs/spec/decision-loop-v0.1.md;
  docs/spec/open-questions.md (CR-MT-01 status line only); this card.
Acceptance:
  - Every amended sentence is traceable to a line of MT-01 code or the owner disposition
    (cite file:line in the Handoff table).
  - Behaviour for worlds without an elevation layer reads exactly as before.
  - Backend checks still pass unchanged (run ruff check, mypy src and pytest through
    `uv run --directory backend python ../scripts/pytest_run.py` to confirm nothing
    reads the spec files).
Open risks / deferred decisions:
  - Environment: remove DEEPSEEK_API_KEY first; never read .env; no live or paid call.
    LIVING_WORLD_TMP is F:\li-tmp.
  - Do not touch the MT-01, MT-02 or any other branch or worktree. Commit on
    task/MT-01S-spec-amendment and push it. No PR, no merge.
```

## Handoff

### What changed

Drafted the opt-in v2 amendment for joint review with MT-01. The table quotes
the affected text or the retained clause an addition qualifies. New text omits
the repeated pending-signature marker. Line numbers refer to `193887f`,
including those in `docs/spec/open-questions.md`. Bare Python filenames
are under `backend/src/living_island/world/v2/engine/`. Paths starting with
`sim/` or `world/` are relative to `backend/src/living_island/`, and
`tests/` is relative to `backend/`.

| Section | Previous text | Proposed text | Evidence at MT-01 |
| --- | --- | --- | --- |
| World rules, opening | Tunable values are in TOML | Opt-in v2 mountain travel has one exception to the TOML convention. The map's JSON elevation layer supplies the uphill stamina rate (world engine §2). | `sim/v2/scenarios/starter.py:27–36`, `relief.py:8–14`, `state.py:369–374` |
| World rules §4.2 | world plans through explored passable terrain | On v2 maps with elevation and stamina enabled, the world chooses the `move_to` route at the start of the walk using the resident's stamina band (§5.3). Climbing adds stamina cost in phase 5 (world engine §9.2) without changing terrain entry units. Worlds without elevation keep the original route and costs. | `kernel.py:143–164,175–201`, `physiology.py:116–121`, `open-questions.md:1812–1818` |
| World rules §5.3, band | Use **Dijkstra shortest path** on four cardinal neighbors. | On v2 maps with elevation, the minimum terrain-cost path above remains the ordinary route. Keep it for `moderate`, `good` or `strong` stamina and for packs without stamina. For `low` or `critical` stamina, choose the route with the lowest whole-trip stamina cost, keeping the ordinary route on a tie. | `kernel.py:81–118,145–161`, `physiology.py:22,53–56`, `navigation.py:18–21,74–82`, `open-questions.md:1812–1816` |
| World rules §5.3, cost | For path search, a permitted unexplored final frontier tile is tentatively assigned `map.step_cost_grass` without revealing its terrain. | Count awake decay and the movement extra once per moving tick, plus each climb (world engine §9.2). Start a fresh tick for the first step and whenever the next entry exceeds the remaining budget, discarding unused units. Price climbs only between tiles the resident has explored. Both searches treat an allowed unknown final tile as level grass until the physical attempt. | `kernel.py:66–78,153–158,179–189`, `navigation.py:23–46`, `open-questions.md:1815–1816` |
| World rules §5.3, ties | Priority queue keyed by `(total_integer_cost, y, x)` of the node | To find a strictly cheaper route, run Dijkstra on `(tile, remaining budget)` in the same cardinal order. Pop the smallest `(stamina spent, terrain units, y, x, remaining budget)` first. For each state keep the first predecessor unless the pair `(stamina spent, terrain units)` improves. | `kernel.py:55–78`, `navigation.py:53–82` |
| World engine, opening | Sight, hearing, pathfinding and movement (§5.1–§5.3) are kept unchanged. | Sight and hearing (§5.1–§5.2) stay unchanged. Pathfinding and movement (§5.3) keep the v1 rules except for opt-in elevation maps (§§2, 4 and 9). | `kernel.py:143–164,175–201`, `validate.py:65–80`, `open-questions.md:1790–1801,1812–1818` |
| World engine §0.2 | Every value: rates, durations, thresholds, limits, fatigue coefficients | For mountain travel the active map supplies the uphill rate (§2). Starter content §5.8 gives the demonstration value. | `state.py:369–374`, `content/worlds/spring-ridge.json:2`, `open-questions.md:1816–1817` |
| World engine §2, layer | tick, clock, hashes, map | The static map may carry `relief` with one integer `elevations[y][x]` per tile and a positive integer `stamina_per_level`. Setup and snapshot restore reject grids that do not match the rectangular terrain. | `relief.py:8–14`, `validate.py:65–76,160–168`, `state.py:345–351,369–374`, `snapshot.py:71–73` |
| World engine §2, identity | A snapshot holds everything above (ADR 0009 D4). | With relief, the island setup computes `map_hash` as SHA-256 of the canonical JSON object with `base` equal to the pinned map hash and `relief` equal to the parsed layer including its rate. The generated run ID includes this hash. The snapshot stores `static_map.relief` and any active route for replay. Without the layer, setup keeps the original map hash and run ID, and snapshots omit `relief` to preserve the original bytes. | `sim/v2/cli.py:151–166`, `world/v2/rules/schema.py:130–139`, `state.py:283–285,316,449–451`, `snapshot.py:30–41,54–73`, `sim/v2/scenarios/mountain.py:89–101`, `tests/v2/sim/test_mountain_travel.py:24–55`, `open-questions.md:1817–1818` |
| World engine §4.1 | Kernel actions run their start checks (protocol §4.2). | At `move_to` start, store the route selected under world rules §5.3. On an elevation map only `low` and `critical` stamina trigger the whole-trip comparison. | `tick.py:464–466,537–546`, `kernel.py:143–164`, `open-questions.md:1812–1815` |
| World engine §4.2 | Completed steps stay. | Accumulate climb costs for phase 5 only on steps actually entered, using the actual elevations even on a frontier step. | `kernel.py:175–191,208`, `tick.py:532–562`, `tests/v2/engine/test_mountain_movement.py:93–120` |
| World engine §6 | Sight and paths read static terrain only, as v1. | Elevation changes neither sight nor passability. Paths still use static terrain and may also use explored elevations and the actor's stamina band (§4.1). | `validate.py:65–80`, `kernel.py:66–78,145–164,179–201`, `navigation.py:27–30`, `open-questions.md:1797–1801` |
| World engine §9.2 | Stamina: an awake resident loses the awake rate. A resident that moved at least one tile this tick loses the movement extra cost once. | With stamina enabled, an awake resident loses the awake rate. If the resident entered any tiles this tick, deduct the movement extra once plus the sum of the tick's climb costs. With relief, use the map's rate (§2) to charge `max(0, destination elevation − origin elevation) × stamina_per_level` per entered step. Level and downhill steps never refund stamina. Without relief the climb cost is zero. The phase 6 exhaustion check for unfinished walks stays unchanged (§10.1). | `state.py:369–374`, `physiology.py:103–121,272–285`, `tick.py:354–360`, `tests/v2/engine/test_mountain_movement.py:64–90,124–138`, `open-questions.md:1797–1801,1817–1818` |
| World–agent protocol §4.2 | Tile by tile as v1 | On elevation maps with stamina enabled the world selects the route at `move_to` start (world rules §5.3) and charges climbs in phase 5 (world engine §9.2). The tile target, empty parameters, start checks and hard stops stay unchanged. | `world/v2/protocol.py:135`, `kernel.py:143–164,179–189`, `physiology.py:116–121`, `tests/v2/engine/test_mountain_movement.py:34–56,124–138`, `open-questions.md:1790–1792,1812–1816` |
| Starter content §5.8 | The map is unchanged (ADR 0010 Q4; owner, CT-D6). | The base map is unchanged (ADR 0010 Q4, owner CT-D6). An optional elevation layer changes the effective map hash (world engine §2). The demonstration layer `content/worlds/spring-ridge.json` uses a provisional rate of 40 stamina per uphill level. | `sim/v2/scenarios/starter.py:27–37`, `sim/v2/scenarios/mountain.py:24,113–120`, `tests/v2/sim/test_mountain_travel.py:31–55`, `content/worlds/spring-ridge.json:2`, `open-questions.md:1816–1817` |
| Open questions, CR-MT-01 | No draft status | Spec text drafted in MT-01S; awaiting owner signature | `MT-01S.md:36–37`, goal 3. Owner disposition preserved at `open-questions.md:1812–1818`. |

### Checked and left unchanged

| Place checked | Reason |
| --- | --- |
| World rules §§0–2, 5.1–5.2, 8 | The base `.map` grammar, tile types, cardinal steps, entry budget, opacity, hearing, exploration and terrain-only perception remain valid. The separate layer belongs to the v2 static map. |
| World rules §§3, 4.1, 4.3–4.4, 5.4–5.6 | The engine specification supersedes v1 physiology and settlement for v2. The ordinary moving charge, interrupt rules and RNG order require no change. |
| World rules §5.3 original search and test vectors, §§7, 9 and balance notes §2 | The original search still supplies the ordinary route. The geometry examples, save requirements and default-map balance figures still apply to their original inputs. |
| World engine §§2–3, 5–6, 10–11 | Existing active actions already store routes. Phase order, completion on entry, the success effect, stop priority and event shapes hold. `resident_moved` records terrain units and physiology reports the need change. |
| World engine §§9.1, 9.3–9.6, 12–15 | No changes to awareness, fatigue, limits, library pins or replay order. The layer travels in the snapshot. The compatibility checks retain their registered inputs. |
| WAP §§1–3, 4.2 table, 4.4, 5, 9–10 | The resident still submits a tile. The world selects the route. No new packet fields, failure codes, stop timing, event types or model schema are required. The existing initialization event carries the effective hash. |
| WAP §§11–13 | The adapter keeps the same target. The supported profile still pins the base inputs, and replay uses the same recorded submissions. |
| Starter content opening, §§1, 4.1, 4.7, 5.1, 5.5, 5.10, 9–12 and rule representation §5.5 | The optional JSON is separate from the pack and registered layout. CT-D6 concerns deposit placement on the base island. Pack costs, bounds on authored rule effects, exact TOML and historical calibration stay intact. |
| Decision loop §§4.4, 8.3, 10.4, 11 and DL-D4 | The model's terrain grid and the fallback's visible feedback are unchanged. The engine reads the resident's band when a walk starts. No agent routing, memory or checkpoint change. |
| Interface contract §§2.1, 3, 5, 6, P1 replay, P2 experiments, agent interface, rule policy, LLM decision and P3 evaluation | Their v1 path, manifest, target and hash references retain their original scope. No change to the v1 archive. |
| Evaluation map replay and display envelopes 0.2 header and 0.3 scope | MT-01 replays world state offline. The viewer still verifies a terrain-row digest (`backend/src/living_island/contract/display_v2.py:289–290`). The effective relief hash is outside that display contract. |
| CR-MT-01 body and owner disposition | These record the request and decision. Only the draft status was added. |

### Commands and results

Ran from this worktree with `DEEPSEEK_API_KEY` unset, `LIVING_WORLD_TMP=F:\li-tmp`,
`UV_CACHE_DIR=F:\uv-cache` and offline dependencies. No provider call or
credential file access. The wrapper kept its isolated base.

| Command | Exit | Result |
| --- | ---: | --- |
| `git diff 69a9ea8...193887f` by path, `git grep` and numbered source reads | 0 | Checked the MT-01 changes, CR and affected contracts. |
| `uv sync --directory backend --locked --offline` | 0 | Locked backend installed. |
| `uv run --directory backend ruff check .` | 0 | Clean. |
| `uv run --directory backend ruff format --check .` | 0 | 380 files already formatted. |
| `uv run --directory backend mypy src` | 0 | 227 source files clean. |
| `uv run --directory backend lint-imports --no-cache` | 0 | 14 contracts kept. |
| `uv run --directory backend python ../scripts/pytest_run.py --keep -q --tb=short` | 0 | 1,803 passed, 21 skipped in 871.43 s. The skips need archived P3 evidence (`backend/tests/p3/test_provider.py:685–690,721–722`). |
| `uv run --directory backend python ../scripts/pytest_run.py --keep --collect-only -p no:cacheprovider -q` | 0 | 1,824 collected. |
| Python checks against `git show`, `git diff --check bc5fb70` and `git diff --quiet 193887f -- backend` | 0 | Six allowed files, 12 markers, 16 evidence rows with matching text and valid line ranges, CR status only, clean whitespace and unchanged backend. |

### Deviations

One test reads a spec file. `backend/tests/v2/m13/pack/test_starter.py:123–143`
parses the TOML in starter content §5.10. That section and all following
bytes match `193887f`. The only starter edit qualifies §5.8 because the
effective map changes even though its base rows do not.

The first `git add` exited 128 when the sandbox denied the worktree index
lock. The authorized retry and spec commit exited 0.

### Open questions

No discrepancy between the implementation and owner disposition. The rate
of 40 remains provisional. Gate 2 reviews MT-01 and MT-01S together, and
the amendment awaits the owner's signature.

### Required fields

1. `base_commit` / `result_commit` — `bc5fb70311a99043cfdb787b8e3113ce6f067578` (card on `193887f`) / `dde502c41267ebe06a3f7381d192b813396e1609` (spec proposal before this handoff).
2. `status` — READY_FOR_REVIEW.
3. `scope_changed` — No. Documentation only.
4. `human_interventions` — 0 during execution. The owner disposition predates this task.
5. `rework_rounds` — 0 review rounds.
6. `verification` — Gate 1 backend and document checks above passed. Gate 2, Gate 3 and live runs NOT_RUN.
7. `open_questions` — None for the draft. Owner signature pending.

## Gate 3 (owner, 2026-12-12)

The owner signed the amended spec text on 2026-12-12. The coordinator replaced
each "pending owner signature" marker with "signed by the owner 2026-12-12" and
updated the CR-MT-01 status line in `docs/spec/open-questions.md`. No other spec
text changed.
