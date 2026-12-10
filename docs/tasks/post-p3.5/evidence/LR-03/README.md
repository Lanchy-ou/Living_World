# LR-03 offline evidence

All results are offline. No provider was called, and no `.env` or key was read. Runs were
written under the ignored `runs/` folder and are not committed. The files here are the
scripts and their outputs.

| File | What it holds |
| --- | --- |
| `diagnose.py`, `diagnosis.json` | Checkpoint diagnosis of the LR-02 and M14 captures (steps 2 and 3). |
| `shadow_requests.py`, `requests-lr02.json` | Every LR-02 decision request rebuilt with the P3.5 and LR-03 versions (F3, F4, F5). |
| `witness_counterfactual.py`, `witness-counterfactual.json` | Consolidation verdicts by reason, and the F2 witness rule before and after. |
| `run_summary.py`, `runs-summary.json` | Survival and eating in the LR-02 and LR-03 fake runs (F6). |

## Replay and byte identity (acceptance 3 and 4)

- **LR-02 fake pilot, re-run with the LR-03 code:** 432 ticks, `status: completed`. The
  Watch display is byte-identical to LR-02's:
  `b2388e5089c4f324cfeed792dd56ca1154f39fa874952a33c9867eafebfe46c4`, 3,080,385 bytes,
  433 frames.
- **LR-02 paid capture, re-run offline:** `shadow_requests.py` drives a copy of
  `runs/lr02-starter-ella` through `continue_offline` for all 432 boundaries. That re-runs
  the agent, day-log, consolidation and binding code with the new source and compares
  every emitted fact byte for byte with the capture. All matched.
- **M14 and LR-02 tests and goldens:** the full backend suite passes (1,722 passed,
  21 skipped). No existing test was changed.
- **`frontend/public/examples/craft-scripted.json`:** unchanged (`git diff --exit-code`).

## F3, F4, F5: LR-02 requests rebuilt with the LR-03 versions

`shadow_requests.py` replays the paid LR-02 capture. Beside it, a shadow day log gets the
same filtered deliveries and adopted outputs with `day-log/0.2`. At each of the 319 model
decisions the request is assembled twice from the same inputs and framed with the harness
counter (`calls/wire.frame`, the guard's counted total).

| Measure (counted, framed) | P3.5 versions | LR-03 versions | Change |
| --- | ---: | ---: | ---: |
| Largest decision request (tick 199, `p:ella:1`) | 140,150 | 109,981 | −21.5% |
| Mean decision request | 73,720 | 57,980 | −21.4% |
| `own_response` entries at tick 199 (158 entries, part tokens) | 41,911 | 21,729 | −48.2% |

The recorded counted total at tick 199 is 140,175. The rebuild without the pressure line
gives 140,150, so the rebuild matches the recording.

Text excerpts at tick 416, when Ella stood next to `fruit_04` with full hands (all four
sampled ticks are in `requests-lr02.json` under `texts`):

| Part | P3.5 | LR-03 |
| --- | --- | --- |
| Inventory head | `Carrying: e:046cf0e93acfa63d (sharp_flake, …), quantity 4` | `Carrying 10 things:` then one line per stack |
| Sight | `feature fruit_04 (fruit_tree, wood, …) at (52,27)` | `fruit_04: feature (fruit_tree, wood, …) at (52,27), next to you` |
| Map | spring line only | adds `Explored fruit tree tiles: (52,27)` |
| Last own response | the raw JSON (keys, empty arrays, `cite`, `mute`) | `You chose: gather e:fruit_04. Reason: …` |
| Own results | `Your gather ended: failed, invalid target.` | `… invalid target. (you at 52,28)` |

The same fruit-tree line is present at ticks 344, 372 and 410. On day 3 Ella read the
grid's `F` as (47,17).

## F1: skill evidence

Tested in `backend/tests/v2/consolidation/test_lr03_change_set.py`:

- `test_f1_a_schema_valid_skill_counts_lr02_knap_feedback_as_matched`. A skill written to
  the 0.6 schema (`strike`, flint nodule target, stone instrument, `expected: ["splits"]`)
  gets `matched_expected` 2 from LR-02's tick-60 and tick-62 strike feedback. The same
  skill with LR-02's prose (`"flint splits"`) gets `other_outcomes` 2, and the 0.6
  contract flags it.
- `test_change_set_0_6_gives_an_off_vocabulary_skill_its_own_format_verdict`. Through
  the real workflow, a 0.6 change set with one valid skill, one prose skill and one
  unknown verb commits the valid one and drops the other two with `format`. The 0.5
  contract commits all three.

## F2: verdicts by reason and the place witness

Recorded consolidation verdicts (owner: report counts by reason):

| Capture | Period | Committed | `provenance` | `source_kind` |
| --- | --- | ---: | ---: | ---: |
| LR-02 | `p:ella:1` | 6 | 6 | 0 |
| M14 | `p:ella:1` | 2 | 11 | 1 |

For the 17 `provenance` drops, memory formation's `bind_sources` was re-run on each
operation's observed sources. It ran first with the recorded witness keys, then with the
keys `day-log/0.2` adds, taken from the recorded packets. Before: 0 of 17 bind. After:
**8 of 17** bind.

- LR-02: `remember_knapping`, `remember_fire_smoke`.
- M14: `remember_spring_drink`, `remember_fruit_regrew`, `remember_sleep_spring`,
  `remember_southern_grass`, `belief_fruit_tree`, `belief_sea_undrinkable`.

The checkpoint estimated 9. LR-02 `remember_fruit` still fails: it also cites a sighting of
the tree's own tile (52,27) for an episode placed at (52,28). The unit test
`test_f2_own_results_witness_their_place_from_day_log_0_2` shows the rule on LR-02's
knapping result. An episode and a place belief at (38,31) fail with `day-log/0.1` and bind
with `day-log/0.2`.

## F6: companions in a fake run longer than three days

| Run | Ticks | Resident | Alive at end | Lowest satiety | Ticks below urgent (3000) | Eats |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| LR-02 fake (P3.5, scripted) | 432 | ella | yes | 5,360 | 0 | 3 |
| | | mia | yes, satiety 0 | 0 | 250 | 0 |
| | | ryan | yes, satiety 0 | 0 | 250 | 0 |
| LR-03 fake (`resident_fixes`) | 720 | ella | yes | 5,010 | 0 | 5 |
| | | mia | yes | 1,395 | 76 | 7 |
| | | ryan | yes | 3,070 | 0 | 7 |

- In the LR-02 fake, both companions reach satiety 0 by tick 432 and would die at about
  tick 445.
- In the LR-03 fake, they eat during waiting turns and all three residents live through
  five days.
- The LR-03 capture replays with `provider_calls: 0` (`world_sha256 7ce8ef15…`,
  `store_sha256 50cf6a87…`). Its display has 721 frames,
  `315291a6468de77e7606931ed1a10d54392fd78a7ce256b15fcccb108ffea1f8`.

## Commands

```sh
uv run --directory backend python -m living_island.sim.v2.harness.starter_resident run --out ../runs/lr02-fake-recheck
uv run --directory backend python -m living_island.sim.v2.harness.starter_resident display --out ../runs/lr02-fake-recheck --destination ../runs/lr02-fake-recheck-display.json
uv run --directory backend python -m living_island.sim.v2.harness.resident_fixes run --out ../runs/lr03-fake
uv run --directory backend python -m living_island.sim.v2.harness.resident_fixes replay --out ../runs/lr03-fake
uv run --directory backend python -m living_island.sim.v2.harness.resident_fixes display --out ../runs/lr03-fake --destination ../runs/lr03-fake-display.json
uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-03/shadow_requests.py ../runs/lr02-capture-copy ../docs/tasks/post-p3.5/evidence/LR-03/requests-lr02.json
uv run --directory backend python ../docs/tasks/post-p3.5/evidence/LR-03/witness_counterfactual.py <lr02 capture> <m14 576-tick capture> ../docs/tasks/post-p3.5/evidence/LR-03/witness-counterfactual.json
python docs/tasks/post-p3.5/evidence/LR-03/run_summary.py runs/lr02-fake-recheck-display.json runs/lr03-fake-display.json docs/tasks/post-p3.5/evidence/LR-03/runs-summary.json
```

`witness_counterfactual.py` imports `diagnose.py`, so run it from this folder or with this
folder on `sys.path`.
