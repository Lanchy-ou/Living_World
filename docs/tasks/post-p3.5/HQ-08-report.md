# HQ-08 · Costs on RTX 3070 Laptop and Iris Xe

[Task](HQ-08.md) · [Quality plan](HQ-plan.md) · [Capture rig](../../../tools/blender/quality/README.md)

[Time and triangle budgets](#recommended-budgets) · [Session audit](#session-audit) · [Reproduction files](#reproduction-files)

## Rollout recommendation

**Keep both switches opt-in and promote individual foreground lots.** The
tested Watch views fit both devices' proposed budgets. Forcing the nearest
level across a whole street would spend the geometry allowance first.

| Decision | Evidence on the merged build |
| --- | --- |
| Keep the 400,000-triangle limit with shadows. | One Close lot in the final Cove submits 265,644 triangles against 647,932 with the whole street at Close. It saves 1.926 ms on RTX and 3.038 ms on Iris. |
| Use a 12.3 ms RTX and 12.2 ms Iris median GPU budget as a planning guide. | The slowest measured native Watch medians at DPR 1.25 were 2.120 ms and 10.666 ms. All four render combinations fit in these poses. |
| Limit the number of extra Mid houses in a dense view. | At a 304,638-triangle starting point, 12 additional shadow-casting buildings have room for 3,973 triangles each. Thirteen lots exceed that share. All 17 timed examples fit their per-lot time shares. |
| Offer High independently. | On Iris it adds 0.902–2.064 ms at Mid and Close with separate draws. The extra render targets cost about 52.87 MiB at DPR 1.25. |
| Keep instancing available for heavy repetition. | At standard quality it cuts Island calls from 97 to 79 or 141 to 103, with zero repeatable GPU savings in twelve cases per device. |
| Retain the shipping assets during review. | With the HQ-09 structures already in place, the HQ-11 props lower the Craft Island submission by 11,372 triangles yet add 0.531–0.852 ms on Iris. |

**Scope.** Two confirmed hardware adapters, 390 conditions each, five
randomized repeats and **3,900 retained GPU windows**. The additional
80 normal-refresh playback samples used the shipping art. All met both
targets, with a minimum of 131.8 fps on Iris and 162.7 fps on RTX.
Each hardware study includes an expandable table with ranges, counters
and paired differences.
Sustained RTX thermal throttling and the change of monitor configuration make
within-study comparisons particularly important.

## Measurement build

The timing-only branch starts at `468304207a360c9ead140238c34ffb238ba6f59e` on
`origin/main`, with HQ-04 included. The [card](HQ-08.md) landed at
`58d136d39491ae2a3aef0d35a6d80daad1a73969`. The six merges below preserve the
requested tips in order. The last merge is the code under test. Later
commits add evidence and documentation only. Each session used frontend
tree `d79541875eec6ccfffc5e53f027545369fb67ded`.

| Study | Source branch | Source commit | Merge commit |
| --- | --- | --- | --- |
| [HQ-05](HQ-05-report.md) | `task/HQ-05-village-kit` | `97785ce7f020ad88912b931a53ee2fe612dee08a` | `f2292278efc4c4ce29a78811374ea51acf0442a7` |
| [HQ-07](HQ-07-report.md) | `task/HQ-07-rollout-batch1` | `1f0b6e9253bec80ecba93fe6c54520b83fee25bf` | `426939e6b8880ded5197db2aed05a3216c70115d` |
| [HQ-09](HQ-09-report.md) | `task/HQ-09-rollout-batch2` | `a993dbb6dc01f2a238fabf180b3fc28e9afdd94a` | `83596f574a3b90b460fe837ff6702b1ff873651f` |
| [HQ-11](HQ-11-report.md) | `task/HQ-11-props` | `20128918f9804cf6618f025e3ff5d9cb2f1741f5` | `1f61b3ebb8766e915cf52e911771fe5438e24848` |
| [HQ-06](HQ-06-report.md) | `task/HQ-06-render-option` | `37d96791e36b2381f4b9f12bb74cffd5fdd2ffb0` | `49ba67648a9b8d790f5323f40b5ec4b5a0df0ed7` |
| [HQ-10](HQ-10-report.md) | `task/HQ-10-instancing` | `4b1d61f7f1a5b87cd6218603d9c7fe80b81c386a` | `0d7da44d15faed2d5bd7d8fd55e01aebf249a096` |

All six branches were on the remote before these measurements. There was no
production asset promotion. The two Watch switches are independent and
opt-in. The locked frontend install, lint, typecheck, build, 24 schema
checks and 364 tests passed on the merged tree. The five unused lint
directives and the large bundle warning remain.

## How to read the numbers

A value in milliseconds is the median of five window means. The brackets
show the smallest and largest **window means**. The time inside one window
comes from hardware queries over all valid draws. A frame's 95th percentile
and throughput are separate measurements. Throughput includes JavaScript,
waiting for completed batches and scheduling. It cannot be inferred by
inverting the GPU mean.

For a comparison, subtract the reference window from the candidate window
in the **same shuffled pass**. Report the median of the five differences.
A positive value costs time. A gain is negative. I used the owner's
approximate 0.05 ms threshold as a practical reporting rule.

| Mark | Interpretation |
| --- | --- |
| `↑` or `↓` | At least four paired changes exceed 0.05 ms in the same direction. |
| `≈` | The absolute median paired difference is at most 0.05 ms. |
| `?` | The median clears the threshold and fewer than four pairs agree beyond it. Repeat before deciding. |

These labels describe repeatability on this laptop. Five windows give a
limited view of variance. Tiny or mixed changes do not establish equivalence.
Paired differences can differ from differences between the two displayed
medians. Decisions use the unrounded data.

## Run conditions

I stopped the other jobs, ran one local Chrome job at a time and ran the
adapters sequentially. No Blender, builds, second browser job or model calls
ran alongside the timer. A first desktop preflight found compositor load
above the limit. Its samples are excluded. A static page in the same
maximized Chrome window brought the desktop to rest. Every timed session
then had its own preflight. I left driver clocks, OS power settings and
other applications alone.

* Windows WDDM `GPU Engine(*)` counters were sampled about once a second.
  Sum per-process percentages for each physical engine and take the maximum
  per adapter. Originally all engines had to stay below 10%. At 09:41
  Singapore time the owner allowed up to, but excluding, 25% on Iris Xe.
  The resumed Watch pass also satisfied the original 10% threshold.
  The split preflight applies to F, H and P. The RTX threshold, including
  independent `nvidia-smi` utilization, remains strictly below 10%.
  Match each WDDM adapter ID to the dominant engine in its verified
  hardware draws. Any other adapter stays under the 10% threshold.
  A failure resets the streak.
  Keep at least 31 consecutive observations with at least 30 seconds between
  the first and last accepted timestamps. Retain the trace and the actual
  WebGL renderer string, including after navigation. The retained hardware
  sessions peaked at 4.555% on Iris, 7.667% on RTX and 9% in the independent
  NVIDIA check during the accepted idle spans.
* Chrome 158.0.8127.108, ANGLE D3D11 and WebGL 2. Select
  `--force_high_performance_gpu` for the RTX 3070 Laptop and
  `--force_low_power_gpu` for Iris Xe. Use `--enable-gpu`,
  `--disable-background-networking`, `--enable-automation`,
  `--disable-gpu-vsync` and `--disable-frame-rate-limit` for GPU queries.
  Confirm both uncapped flags in the running browser. Check the visible canvas, 1600 × 1000 CSS pixels,
  requested DPR, 4 samples on the default framebuffer, adapter
  name and GL status before and after each measurement.
* Use the unchanged [HQ-00 timer](../../../frontend/src/kits/quality/timing.ts)
  with a fresh shadow pass for each draw. Eight warmups and a one-pixel
  drain come first. Query 16 frames at a time, wait for the last result
  and discard disjoint batches. Continue for at least six seconds.
  Both GPUs expose `EXT_disjoint_timer_query_webgl2`. All retained samples
  use it. All asset loading and pose setup happen outside the window.
* Each pass draws a random permutation of the blocks, then a random
  permutation of cases inside each block, with the same sequence on both
  adapters. A block holds the stop, copy count and scene conditions fixed
  so that the choices under test stay close in time. Source files,
  queries, raw JSONL, environment records and logs stay under
  `F:\li-tmp\hq\hq08\`. The public tree is unchanged.

## A · Standard HQ-00 grids

Use [the capture driver](../../../frontend/tests/quality-capture.py) and
[its fixed grid recipe](../../../tools/blender/quality/README.md). The
Map camera stays at 56 tiles for all detail levels. Force the requested
geometry, daytime material, studio floor, Ella, lens off, DPR 1.25 and a
2000 × 1250 buffer. Warm each case with two identical `quality.show`
calls and read `quality.measure()` on `quality.html?bare=1`. Each copy
shares its geometry and materials. The rig preserves separate draws.
The refreshed submission count must be exactly 27,370 plus twice the
per-model triangle count times the number of copies.

The first five entries are the original cottage and the four earlier
studies. The last four manifest entries show **one** model apiece.
HQ-05 uses Cockle House, HQ-07 the rear cottage, HQ-09 the shop and
HQ-11 the quay pier. The standard grids give an identical setup for the
nine individual models. A pier and a cottage serve different purposes.
Use the paired price against baseline as a cost reference only.

The following Python order reproduces the grid schedule. The inner loop
visits all nine entries at the specified detail and count.

```python
import itertools
import random

rng = random.Random(417)
models = "baseline hq01a hq01b hq01c hq04 hq05 hq07 hq09 hq11".split()
blocks = list(itertools.product(("close", "mid", "map"), (1, 12, 48)))
for repeat in range(1, 6):
    for lod, count in rng.sample(blocks, len(blocks)):
        for model in rng.sample(models, len(models)):
            print(repeat, lod, count, model)
```

[![Medians and ranges for 48 copies on the two adapters](evidence/HQ-08/grid-48.webp)](evidence/HQ-08/grid-48.webp)

One Close Cockle adds a paired **0.355 ms on RTX** and **0.229 ms on
Iris** over the original. At 48 copies it reaches 19.439 ms and 13.261 ms,
including the floor and reference figure. The same 48 lots at Map take
2.633 ms and 3.361 ms. All three 48-copy increases over the original
are repeatable on both devices.

Against HQ-04 directly, HQ-05 has 48-copy paired changes of −0.026,
+0.182 and +0.010 ms on RTX, in Close, Mid and Map order. Only Mid clears
the repeat rule. The three corresponding Iris changes are +0.018,
−0.016 and −0.016 ms. They all fall within the small-change band.

**Thermal context.** In A, NVIDIA snapshots between windows ranged from
82.91 to 91.81 °C on the RTX run. One sample just before measurement
reported 1,560 MHz and the next, after nine cases, 330 MHz. These snapshots
cannot establish clocks inside a draw. The first shuffled block, Close × 12,
contains unusually low RTX times. The baseline window there was 0.448 ms,
versus a five-window median of 2.101 ms. I retained the original block.
Iris outperformed this warm RTX on some high-geometry tests. These numbers
describe this laptop under sustained work and should not be generalized
to every 3070 or to a cold start.

<details>
<summary>All standard specimen measurements · 81 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**1× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 38,638 | 7 | 1.513 [1.499, 1.645] | 2.06 | 610.4 | — | 2.160 [2.057, 2.216] | 2.83 | 431.2 | — |
| HQ-01A | 334,234 | 17 | 1.809 [1.781, 2.063] | 2.34 | 512.6 | ↑ +0.304 | 2.420 [2.376, 2.440] | 3.05 | 386.5 | ↑ +0.231 |
| HQ-01B | 158,854 | 7 | 1.745 [1.661, 1.989] | 2.19 | 536.5 | ↑ +0.227 | 2.405 [2.350, 2.539] | 3.08 | 388.9 | ↑ +0.245 |
| HQ-01C | 120,274 | 9 | 1.857 [1.822, 2.075] | 2.44 | 505.6 | ↑ +0.358 | 2.435 [2.398, 2.559] | 3.12 | 384.1 | ↑ +0.252 |
| HQ-04 | 131,714 | 9 | 1.903 [1.820, 2.067] | 2.45 | 495.3 | ↑ +0.356 | 2.409 [2.295, 2.455] | 3.06 | 388.3 | ↑ +0.249 |
| HQ-05 | 131,714 | 9 | 1.861 [1.827, 2.083] | 2.46 | 504.1 | ↑ +0.355 | 2.403 [2.295, 2.473] | 3.07 | 391.1 | ↑ +0.229 |
| HQ-07 | 92,742 | 21 | 1.782 [1.736, 1.997] | 2.25 | 524.2 | ↑ +0.283 | 2.342 [2.293, 2.392] | 2.98 | 399.2 | ↑ +0.183 |
| HQ-09 | 67,074 | 17 | 1.660 [1.649, 1.911] | 2.16 | 558.9 | ↑ +0.161 | 2.259 [2.223, 2.439] | 2.93 | 411.4 | ↑ +0.066 |
| HQ-11 | 42,162 | 13 | 1.542 [1.528, 1.706] | 2.04 | 602.7 | ≈ +0.031 | 2.173 [2.131, 2.243] | 2.85 | 428.6 | ≈ +0.013 |

**12× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 162,586 | 29 | 2.101 [0.448, 2.192] | 2.68 | 451.4 | — | 2.842 [2.530, 2.855] | 3.44 | 332.2 | — |
| HQ-01A | 3,709,738 | 149 | 4.763 [4.715, 6.644] | 6.18 | 204.3 | ↑ +2.663 | 5.266 [5.074, 5.349] | 5.78 | 183.9 | ↑ +2.455 |
| HQ-01B | 1,605,178 | 29 | 4.290 [2.044, 4.578] | 6.11 | 226.2 | ↑ +2.210 | 5.088 [4.719, 5.113] | 5.60 | 190.2 | ↑ +2.240 |
| HQ-01C | 1,142,218 | 53 | 5.706 [3.971, 6.045] | 6.85 | 170.6 | ↑ +3.605 | 4.759 [4.488, 4.792] | 5.27 | 203.3 | ↑ +1.945 |
| HQ-04 | 1,279,498 | 53 | 5.874 [5.785, 6.821] | 7.32 | 166.9 | ↑ +3.803 | 4.889 [4.729, 4.940] | 5.42 | 197.7 | ↑ +2.077 |
| HQ-05 | 1,279,498 | 53 | 5.830 [5.617, 6.385] | 7.26 | 167.8 | ↑ +3.852 | 4.917 [4.637, 5.002] | 5.40 | 196.9 | ↑ +2.106 |
| HQ-07 | 811,834 | 197 | 4.787 [1.397, 5.119] | 5.78 | 201.7 | ↑ +2.734 | 4.274 [3.832, 4.359] | 4.77 | 224.0 | ↑ +1.452 |
| HQ-09 | 503,818 | 149 | 3.513 [1.704, 3.676] | 4.30 | 274.4 | ↑ +1.398 | 3.591 [3.350, 3.657] | 4.12 | 265.5 | ↑ +0.781 |
| HQ-11 | 204,874 | 101 | 2.038 [0.853, 2.136] | 2.63 | 458.4 | ↓ -0.056 | 2.516 [2.315, 2.521] | 3.11 | 371.8 | ↓ -0.325 |

**48× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 568,234 | 101 | 3.782 [3.695, 3.849] | 4.25 | 254.8 | — | 5.001 [4.930, 5.114] | 5.43 | 193.7 | — |
| HQ-01A | 14,756,842 | 581 | 14.607 [14.026, 22.170] | 16.69 | 67.8 | ↑ +10.757 | 14.564 [14.307, 14.763] | 14.94 | 67.6 | ↑ +9.548 |
| HQ-01B | 6,338,602 | 101 | 12.659 [11.507, 18.853] | 15.10 | 78.2 | ↑ +8.877 | 13.803 [13.604, 13.894] | 14.26 | 71.6 | ↑ +8.770 |
| HQ-01C | 4,486,762 | 197 | 18.626 [18.131, 20.151] | 20.71 | 53.3 | ↑ +14.843 | 12.628 [12.593, 12.783] | 13.05 | 78.1 | ↑ +7.646 |
| HQ-04 | 5,035,882 | 197 | 19.499 [19.350, 22.814] | 23.76 | 51.0 | ↑ +15.717 | 13.219 [13.114, 13.306] | 13.64 | 74.5 | ↑ +8.213 |
| HQ-05 | 5,035,882 | 197 | 19.439 [19.060, 22.857] | 23.42 | 51.1 | ↑ +15.658 | 13.261 [13.153, 13.364] | 13.70 | 74.4 | ↑ +8.260 |
| HQ-07 | 3,165,226 | 773 | 14.991 [14.744, 16.358] | 16.77 | 66.0 | ↑ +11.208 | 10.701 [10.576, 10.794] | 11.01 | 91.2 | ↑ +5.657 |
| HQ-09 | 1,933,162 | 581 | 9.967 [9.908, 10.836] | 11.29 | 98.8 | ↑ +6.213 | 7.924 [7.807, 7.964] | 8.18 | 122.4 | ↑ +2.810 |
| HQ-11 | 737,386 | 389 | 3.530 [3.495, 4.777] | 4.69 | 273.2 | ↓ -0.278 | 3.763 [3.665, 3.790] | 4.23 | 251.2 | ↓ -1.265 |

**1× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 30,614 | 7 | 1.485 [1.478, 1.743] | 2.01 | 621.0 | — | 2.179 [2.131, 2.211] | 2.84 | 428.6 | — |
| HQ-01A | 44,058 | 9 | 1.516 [1.497, 1.768] | 1.98 | 609.9 | ≈ +0.028 | 2.179 [2.164, 2.196] | 2.86 | 426.8 | ≈ +0.000 |
| HQ-01B | 45,958 | 7 | 1.560 [1.541, 1.796] | 2.04 | 592.5 | ↑ +0.065 | 2.283 [2.218, 2.305] | 2.96 | 408.0 | ↑ +0.097 |
| HQ-01C | 40,754 | 9 | 1.564 [1.530, 1.801] | 2.07 | 591.6 | ↑ +0.067 | 2.244 [2.219, 2.253] | 2.93 | 414.3 | ? +0.074 |
| HQ-04 | 42,046 | 9 | 1.573 [1.553, 1.802] | 2.07 | 586.4 | ↑ +0.077 | 2.219 [2.206, 2.238] | 2.91 | 419.9 | ? +0.057 |
| HQ-05 | 42,046 | 9 | 1.582 [1.541, 1.798] | 2.02 | 583.3 | ↑ +0.065 | 2.235 [2.150, 2.282] | 2.94 | 416.6 | ? +0.056 |
| HQ-07 | 37,214 | 21 | 1.603 [1.545, 1.799] | 2.07 | 584.5 | ↑ +0.087 | 2.263 [2.171, 2.270] | 2.92 | 410.9 | ? +0.091 |
| HQ-09 | 36,522 | 17 | 1.572 [1.547, 1.805] | 2.05 | 590.5 | ↑ +0.069 | 2.196 [2.154, 2.264] | 2.89 | 423.4 | ≈ +0.009 |
| HQ-11 | 29,634 | 13 | 1.502 [1.454, 1.738] | 2.02 | 621.0 | ≈ -0.010 | 2.163 [2.101, 2.180] | 2.87 | 430.5 | ≈ -0.009 |

**12× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 66,298 | 29 | 1.883 [1.829, 2.068] | 2.41 | 501.6 | — | 2.505 [2.473, 2.587] | 3.15 | 374.8 | — |
| HQ-01A | 227,626 | 53 | 2.100 [2.061, 2.397] | 2.71 | 451.6 | ↑ +0.210 | 2.924 [2.903, 2.994] | 3.53 | 322.6 | ↑ +0.418 |
| HQ-01B | 250,426 | 29 | 2.483 [2.440, 2.740] | 3.18 | 384.9 | ↑ +0.618 | 3.427 [3.354, 3.470] | 4.04 | 278.2 | ↑ +0.881 |
| HQ-01C | 187,978 | 53 | 2.550 [2.488, 2.870] | 3.18 | 374.2 | ↑ +0.661 | 3.154 [3.120, 3.175] | 3.74 | 301.2 | ↑ +0.647 |
| HQ-04 | 203,482 | 53 | 2.501 [2.481, 2.892] | 3.17 | 382.2 | ↑ +0.642 | 3.059 [3.032, 3.115] | 3.65 | 310.5 | ↑ +0.557 |
| HQ-05 | 203,482 | 53 | 2.497 [2.466, 2.826] | 3.20 | 382.3 | ↑ +0.655 | 3.062 [3.003, 3.091] | 3.64 | 309.3 | ↑ +0.555 |
| HQ-07 | 145,498 | 197 | 2.505 [2.454, 2.752] | 3.06 | 378.1 | ↑ +0.637 | 3.120 [3.059, 3.134] | 3.67 | 302.8 | ↑ +0.592 |
| HQ-09 | 137,194 | 149 | 2.318 [2.291, 2.610] | 2.87 | 406.0 | ↑ +0.484 | 2.966 [2.934, 3.030] | 3.53 | 317.6 | ↑ +0.446 |
| HQ-11 | 54,538 | 101 | 1.688 [1.665, 1.812] | 2.17 | 554.0 | ↓ -0.196 | 2.282 [2.275, 2.322] | 2.92 | 407.7 | ↓ -0.206 |

**48× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 183,082 | 101 | 2.921 [2.725, 2.967] | 3.27 | 327.4 | — | 3.686 [3.654, 3.710] | 4.18 | 259.3 | — |
| HQ-01A | 828,394 | 197 | 4.051 [3.906, 4.284] | 4.92 | 239.7 | ↑ +1.155 | 5.351 [5.241, 5.484] | 5.78 | 180.1 | ↑ +1.664 |
| HQ-01B | 919,594 | 101 | 5.452 [5.298, 6.133] | 6.36 | 178.5 | ↑ +2.486 | 7.250 [7.175, 7.460] | 7.62 | 134.7 | ↑ +3.563 |
| HQ-01C | 669,802 | 197 | 5.612 [5.494, 5.928] | 6.85 | 174.0 | ↑ +2.646 | 6.250 [6.231, 6.537] | 6.60 | 154.9 | ↑ +2.577 |
| HQ-04 | 731,818 | 197 | 5.566 [5.469, 5.756] | 6.88 | 175.9 | ↑ +2.683 | 5.920 [5.851, 6.189] | 6.34 | 163.3 | ↑ +2.234 |
| HQ-05 | 731,818 | 197 | 5.763 [5.700, 6.114] | 6.99 | 170.3 | ↑ +2.842 | 5.917 [5.808, 6.024] | 6.29 | 163.8 | ↑ +2.232 |
| HQ-07 | 499,882 | 773 | 5.571 [5.459, 5.681] | 6.26 | 173.9 | ↑ +2.639 | 5.961 [5.932, 6.152] | 6.26 | 160.0 | ↑ +2.278 |
| HQ-09 | 466,666 | 581 | 5.056 [5.023, 5.377] | 5.96 | 191.9 | ↑ +2.126 | 5.465 [5.351, 5.522] | 5.80 | 174.4 | ↑ +1.778 |
| HQ-11 | 136,042 | 389 | 2.207 [2.172, 2.422] | 2.70 | 428.1 | ↓ -0.714 | 2.809 [2.748, 2.890] | 3.33 | 329.8 | ↓ -0.878 |

**1× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 27,662 | 7 | 1.455 [1.437, 1.915] | 1.96 | 632.3 | — | 2.131 [2.096, 2.161] | 2.80 | 437.3 | — |
| HQ-01A | 28,610 | 9 | 1.448 [1.418, 1.930] | 1.94 | 635.9 | ≈ -0.002 | 2.141 [2.133, 2.167] | 2.82 | 432.2 | ≈ +0.010 |
| HQ-01B | 29,826 | 7 | 1.512 [1.468, 1.788] | 2.05 | 613.9 | ≈ +0.012 | 2.166 [2.135, 2.229] | 2.85 | 428.5 | ≈ +0.039 |
| HQ-01C | 28,450 | 9 | 1.463 [1.426, 1.871] | 1.99 | 634.1 | ≈ -0.011 | 2.147 [2.125, 2.194] | 2.83 | 432.5 | ≈ +0.035 |
| HQ-04 | 28,538 | 9 | 1.459 [1.440, 1.877] | 1.98 | 634.7 | ≈ -0.010 | 2.135 [2.123, 2.157] | 2.82 | 434.9 | ≈ +0.016 |
| HQ-05 | 28,538 | 9 | 1.476 [1.453, 1.897] | 1.98 | 623.9 | ≈ +0.001 | 2.161 [2.141, 2.173] | 2.84 | 429.8 | ≈ +0.030 |
| HQ-07 | 28,034 | 9 | 1.483 [1.437, 1.901] | 2.02 | 621.0 | ≈ -0.011 | 2.131 [2.119, 2.202] | 2.82 | 435.9 | ≈ +0.018 |
| HQ-09 | 28,322 | 9 | 1.484 [1.424, 1.841] | 1.93 | 620.9 | ≈ -0.021 | 2.167 [2.118, 2.214] | 2.84 | 428.3 | ≈ +0.022 |
| HQ-11 | 27,662 | 7 | 1.454 [1.431, 1.908] | 1.92 | 636.7 | ≈ -0.007 | 2.121 [2.114, 2.154] | 2.82 | 438.7 | ≈ +0.001 |

**12× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 30,874 | 29 | 1.657 [1.608, 1.787] | 2.18 | 563.2 | — | 2.254 [2.230, 2.270] | 2.90 | 412.5 | — |
| HQ-01A | 42,250 | 53 | 1.680 [1.660, 1.854] | 2.22 | 554.6 | ↑ +0.054 | 2.299 [2.232, 2.342] | 2.94 | 405.6 | ? +0.057 |
| HQ-01B | 56,842 | 29 | 1.886 [1.853, 2.070] | 2.41 | 496.1 | ↑ +0.278 | 2.597 [2.576, 2.621] | 3.21 | 361.9 | ↑ +0.358 |
| HQ-01C | 40,330 | 53 | 1.749 [1.680, 1.898] | 2.24 | 533.5 | ↑ +0.089 | 2.364 [2.337, 2.396] | 2.97 | 395.4 | ↑ +0.098 |
| HQ-04 | 41,386 | 53 | 1.800 [1.734, 1.951] | 2.27 | 522.2 | ↑ +0.140 | 2.414 [2.380, 2.466] | 3.05 | 388.4 | ↑ +0.167 |
| HQ-05 | 41,386 | 53 | 1.808 [1.730, 1.945] | 2.37 | 521.2 | ↑ +0.154 | 2.417 [2.333, 2.447] | 3.04 | 386.9 | ↑ +0.163 |
| HQ-07 | 35,338 | 53 | 1.786 [1.719, 1.886] | 2.24 | 525.2 | ↑ +0.111 | 2.350 [2.327, 2.376] | 2.96 | 397.9 | ↑ +0.114 |
| HQ-09 | 38,794 | 53 | 1.668 [1.648, 1.846] | 2.22 | 563.7 | ? +0.058 | 2.312 [2.257, 2.347] | 2.93 | 403.9 | ↑ +0.066 |
| HQ-11 | 30,874 | 29 | 1.547 [1.523, 1.745] | 2.05 | 595.9 | ↓ -0.074 | 2.165 [2.105, 2.213] | 2.79 | 431.5 | ? -0.105 |

**48× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 41,386 | 101 | 2.007 [1.984, 2.061] | 2.39 | 466.5 | — | 2.678 [2.627, 2.750] | 3.26 | 350.7 | — |
| HQ-01A | 86,890 | 197 | 2.179 [2.161, 2.279] | 2.65 | 435.7 | ↑ +0.177 | 2.832 [2.792, 2.888] | 3.38 | 330.6 | ↑ +0.154 |
| HQ-01B | 145,258 | 101 | 2.967 [2.953, 3.111] | 3.56 | 319.3 | ↑ +0.983 | 4.052 [3.947, 4.083] | 4.55 | 237.1 | ↑ +1.333 |
| HQ-01C | 79,210 | 197 | 2.418 [2.350, 2.490] | 3.03 | 395.4 | ↑ +0.397 | 3.106 [3.057, 3.179] | 3.63 | 302.4 | ↑ +0.428 |
| HQ-04 | 83,434 | 197 | 2.630 [2.590, 2.700] | 3.24 | 365.2 | ↑ +0.596 | 3.380 [3.331, 3.413] | 3.88 | 280.3 | ↑ +0.678 |
| HQ-05 | 83,434 | 197 | 2.633 [2.599, 2.698] | 3.22 | 363.6 | ↑ +0.622 | 3.361 [3.312, 3.414] | 3.91 | 281.9 | ↑ +0.665 |
| HQ-07 | 59,242 | 197 | 2.358 [2.312, 2.448] | 2.87 | 402.9 | ↑ +0.340 | 3.060 [3.020, 3.106] | 3.60 | 306.9 | ↑ +0.382 |
| HQ-09 | 73,066 | 197 | 2.215 [2.176, 2.295] | 2.70 | 429.8 | ↑ +0.193 | 2.921 [2.895, 2.967] | 3.47 | 320.9 | ↑ +0.246 |
| HQ-11 | 41,386 | 101 | 1.681 [1.667, 1.826] | 2.13 | 548.1 | ↓ -0.318 | 2.301 [2.254, 2.324] | 2.93 | 404.2 | ↓ -0.378 |

</details>

## G · Recheck of the first block

I reran all nine 12-copy Close cases five times per GPU with a new order
(seed 423). The later GPU-query suites use the same extra preparation.
After each quiet check, run six consecutive HQ-04 Mid × 48 windows,
then start the randomized schedule. Keep those six setup records separate.
The first RTX preparation went from 1.170 to 3.083 ms on the same view.
The driver's cumulative software thermal slowdown counter advanced across
all 45 RTX recheck windows. The hardware thermal slowdown counter stayed flat.
Each read brackets a complete window including setup and drain. It cannot
assign a particular clock rate to an individual GPU query.

**The sign repeated for every house on both GPUs.** The 12-copy HQ-05
increase over baseline changed from +3.852 to +4.470 ms on RTX and
from +2.106 to +2.218 ms on Iris. The RTX pier difference reversed from
−0.056 to +0.265 ms. Treat that particular comparison as inconclusive
despite its within-run consistency. The Iris pier remained lower than the
cottage in both runs. Preserve both sets of observations independently.

<details>
<summary>All second 12-copy Close measurements · 9 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**12× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 162,586 | 29 | 2.188 [2.153, 2.193] | 2.30 | 428.1 | — | 2.922 [2.880, 3.059] | 3.51 | 324.1 | — |
| HQ-01A | 3,709,738 | 149 | 6.780 [2.714, 6.812] | 7.74 | 143.8 | ↑ +4.590 | 5.471 [5.388, 5.603] | 5.96 | 177.2 | ↑ +2.545 |
| HQ-01B | 1,605,178 | 29 | 6.010 [2.384, 6.030] | 6.96 | 162.0 | ↑ +3.816 | 5.273 [5.160, 5.656] | 5.72 | 183.7 | ↑ +2.319 |
| HQ-01C | 1,142,218 | 53 | 6.361 [4.323, 6.435] | 7.30 | 152.6 | ↑ +4.171 | 4.996 [4.922, 5.051] | 5.55 | 193.8 | ↑ +2.075 |
| HQ-04 | 1,279,498 | 53 | 6.435 [3.298, 7.049] | 7.17 | 151.0 | ↑ +4.241 | 5.094 [5.028, 5.323] | 5.65 | 190.3 | ↑ +2.167 |
| HQ-05 | 1,279,498 | 53 | 6.659 [3.668, 7.065] | 7.34 | 146.4 | ↑ +4.470 | 5.160 [5.056, 5.451] | 5.65 | 187.8 | ↑ +2.218 |
| HQ-07 | 811,834 | 197 | 5.294 [2.820, 5.356] | 5.35 | 182.4 | ↑ +3.101 | 4.426 [4.377, 4.583] | 4.94 | 217.1 | ↑ +1.524 |
| HQ-09 | 503,818 | 149 | 3.992 [2.365, 4.025] | 3.99 | 239.8 | ↑ +1.799 | 3.744 [3.700, 3.883] | 4.31 | 255.1 | ↑ +0.794 |
| HQ-11 | 204,874 | 101 | 2.455 [1.287, 2.472] | 2.48 | 381.0 | ↑ +0.265 | 2.621 [2.585, 2.670] | 3.22 | 359.0 | ↓ -0.299 |

</details>

## B · Complete catalogues

A copy here contains every lot delivered up to that batch. The four
catalogues contain 7, 11, 35 and 89 lots. This includes mutually exclusive
campfire and construction states. This test prices the library and the
reuse of shared parts. It greatly exaggerates the number of active lots
in a replay.

Using the [street reader](../../../frontend/specimens/quality/hq05/street.ts),
open all four kits and restrict its catalogue by batch. Keep HQ-00's
studio floor and Ella and place the repeated catalogue in insertion order.
For N lots use `ceil(sqrt(1.5 N))` columns, 5.35 × 4.25 tile pitch and a
uniform scale capped at one so that the layout diagonal fits 64 tiles.
Call [kit.place](../../../frontend/specimens/quality/hq05/instances.ts)
once over the full list. Batches share geometry, sheets and instance
matrices across copies, with one depth pass. Day, forced LOD, wide Map
camera, DPR 1.25, seed 418. The independent floor and Ella block is the
fixed-cost reference for every row. Match each result to 27,370 plus
twice the sum of all lot triangles, including all copies.

| One of each delivered lot | Close | Mid | Map |
| --- | ---: | ---: | ---: |
| HQ-05 · 7 lots | 404,214 | 96,582 | 32,986 |
| Through HQ-07 · 11 | 685,346 | 138,134 | 35,186 |
| Through HQ-09 · 35 | 1,217,822 | 220,782 | 46,834 |
| Through HQ-11 · 89 | 1,376,836 | 251,674 | 52,326 |

The last row takes 7.566 / 3.421 / 1.981 ms on RTX and
7.658 / 3.951 / 2.526 ms on Iris, in Close, Mid and Map order.
The fixed floor and figure take 1.461 and 2.037 ms respectively.
The 48-copy Close extreme submits **64,801,738 triangles in 225 calls**,
reaching 144.358 ms on RTX and 238.448 ms on Iris. A low call count
alone is a poor budget for dense instanced art.

<details>
<summary>All complete kit measurements · 37 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

Each batch here includes the batches before it. The change is relative to
the floor and Ella alone. Copy counts refer to entire catalogues.

**1× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 404,214 | 33 | 3.263 [3.187, 3.437] | 3.78 | 292.9 | ↑ +1.760 | 3.572 [3.496, 3.602] | 4.12 | 267.1 | ↑ +1.523 |
| HQ-07 | 685,346 | 47 | 4.685 [4.370, 4.871] | 5.30 | 205.9 | ↑ +3.226 | 4.734 [4.681, 4.824] | 5.31 | 203.5 | ↑ +2.700 |
| HQ-09 | 1,217,822 | 111 | 7.224 [6.521, 7.281] | 7.78 | 135.0 | ↑ +5.713 | 6.998 [6.910, 7.163] | 7.51 | 138.0 | ↑ +4.970 |
| HQ-11 | 1,376,836 | 225 | 7.566 [7.470, 7.845] | 8.56 | 128.4 | ↑ +6.130 | 7.658 [7.520, 7.759] | 8.17 | 125.8 | ↑ +5.540 |

**12× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 4,549,498 | 33 | 19.483 [12.267, 21.990] | 22.54 | 50.9 | ↑ +17.980 | 18.764 [18.488, 19.563] | 19.18 | 52.8 | ↑ +16.736 |
| HQ-07 | 7,923,082 | 47 | 33.363 [16.359, 34.843] | 37.86 | 29.9 | ↑ +31.860 | 31.365 [30.744, 32.405] | 31.87 | 31.7 | ↑ +29.317 |
| HQ-09 | 14,312,794 | 111 | 47.023 [22.662, 49.406] | 54.49 | 21.2 | ↑ +45.520 | 55.174 [54.366, 55.349] | 55.78 | 18.1 | ↑ +53.149 |
| HQ-11 | 16,220,962 | 225 | 46.394 [25.161, 48.524] | 54.62 | 21.5 | ↑ +44.933 | 62.196 [61.053, 62.496] | 62.91 | 16.0 | ↑ +60.073 |

**48× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 18,115,882 | 33 | 58.114 [33.373, 77.811] | 64.27 | 17.2 | ↑ +56.653 | 65.523 [65.180, 66.436] | 66.56 | 15.2 | ↑ +63.399 |
| HQ-07 | 31,610,218 | 47 | 102.007 [57.599, 126.344] | 111.57 | 9.8 | ↑ +100.504 | 117.139 [114.457, 118.352] | 118.18 | 8.5 | ↑ +115.015 |
| HQ-09 | 57,169,066 | 111 | 144.451 [92.997, 218.611] | 164.76 | 6.9 | ↑ +142.989 | 210.651 [210.152, 213.751] | 214.32 | 4.7 | ↑ +208.626 |
| HQ-11 | 64,801,738 | 225 | 144.358 [95.696, 219.500] | 163.75 | 6.9 | ↑ +142.897 | 238.448 [237.528, 242.335] | 242.93 | 4.2 | ↑ +236.423 |

**1× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 96,582 | 33 | 2.143 [2.074, 2.202] | 2.52 | 432.9 | ↑ +0.640 | 2.699 [2.600, 2.708] | 3.19 | 346.7 | ↑ +0.651 |
| HQ-07 | 138,134 | 47 | 2.563 [2.529, 2.634] | 3.06 | 364.8 | ↑ +1.085 | 3.110 [3.053, 3.126] | 3.58 | 302.4 | ↑ +1.070 |
| HQ-09 | 220,782 | 111 | 3.271 [3.264, 3.435] | 3.79 | 288.2 | ↑ +1.932 | 3.865 [3.854, 3.894] | 4.28 | 244.5 | ↑ +1.846 |
| HQ-11 | 251,674 | 225 | 3.421 [3.253, 3.447] | 3.84 | 277.4 | ↑ +1.892 | 3.951 [3.898, 3.973] | 4.36 | 236.9 | ↑ +1.918 |

**12× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 857,914 | 33 | 7.447 [7.076, 7.534] | 8.52 | 131.7 | ↑ +5.988 | 8.178 [8.099, 8.235] | 8.47 | 119.8 | ↑ +6.152 |
| HQ-07 | 1,356,538 | 47 | 10.091 [8.865, 10.311] | 10.86 | 97.7 | ↑ +8.629 | 11.305 [11.176, 11.393] | 11.66 | 86.8 | ↑ +9.269 |
| HQ-09 | 2,348,314 | 111 | 11.664 [11.234, 14.289] | 14.49 | 84.6 | ↑ +10.161 | 14.360 [14.237, 14.431] | 14.74 | 68.7 | ↑ +12.308 |
| HQ-11 | 2,719,018 | 225 | 11.090 [10.578, 15.095] | 13.24 | 89.0 | ↑ +9.630 | 14.894 [14.871, 14.966] | 15.24 | 66.0 | ↑ +12.845 |

**48× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 3,349,546 | 33 | 16.950 [8.007, 18.126] | 19.02 | 58.5 | ↑ +15.489 | 19.294 [18.452, 19.473] | 19.71 | 51.4 | ↑ +17.175 |
| HQ-07 | 5,344,042 | 47 | 23.593 [14.145, 24.550] | 28.79 | 42.2 | ↑ +22.113 | 29.425 [27.891, 29.670] | 29.90 | 33.8 | ↑ +27.390 |
| HQ-09 | 9,311,146 | 111 | 30.246 [20.105, 32.343] | 37.39 | 32.9 | ↑ +28.785 | 47.899 [46.235, 48.153] | 48.48 | 20.8 | ↑ +45.841 |
| HQ-11 | 10,793,962 | 225 | 28.789 [13.438, 30.372] | 36.32 | 34.5 | ↑ +27.329 | 52.905 [51.272, 53.703] | 53.81 | 18.8 | ↑ +50.867 |

**1× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 32,986 | 29 | 1.682 [1.614, 2.016] | 2.08 | 547.9 | ↑ +0.179 | 2.182 [2.127, 2.224] | 2.70 | 424.8 | ↑ +0.157 |
| HQ-07 | 35,186 | 43 | 1.779 [1.726, 2.010] | 2.19 | 517.9 | ↑ +0.285 | 2.287 [2.245, 2.352] | 2.81 | 406.8 | ↑ +0.237 |
| HQ-09 | 46,834 | 107 | 1.978 [1.938, 2.294] | 2.29 | 468.7 | ↑ +0.479 | 2.515 [2.499, 2.557] | 3.00 | 367.8 | ↑ +0.477 |
| HQ-11 | 52,326 | 217 | 1.981 [1.939, 2.229] | 2.29 | 464.7 | ↑ +0.481 | 2.526 [2.458, 2.548] | 2.98 | 360.0 | ↑ +0.461 |

**12× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 94,762 | 29 | 2.702 [2.658, 2.883] | 3.17 | 353.1 | ↑ +1.242 | 3.473 [3.339, 3.492] | 3.90 | 273.7 | ↑ +1.444 |
| HQ-07 | 121,162 | 43 | 3.150 [2.934, 3.240] | 3.65 | 302.7 | ↑ +1.673 | 3.829 [3.736, 3.907] | 4.21 | 248.4 | ↑ +1.793 |
| HQ-09 | 260,938 | 107 | 3.086 [2.009, 3.206] | 3.55 | 308.5 | ↑ +1.606 | 3.931 [3.793, 3.972] | 4.33 | 242.1 | ↑ +1.868 |
| HQ-11 | 326,842 | 217 | 2.927 [2.737, 3.077] | 3.21 | 320.3 | ↑ +1.484 | 3.647 [3.535, 3.691] | 4.03 | 256.2 | ↑ +1.602 |

**48× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| HQ-05 | 296,938 | 29 | 3.587 [3.276, 3.729] | 4.18 | 269.9 | ↑ +2.127 | 4.590 [4.530, 4.654] | 5.00 | 209.6 | ↑ +2.547 |
| HQ-07 | 402,538 | 43 | 4.194 [3.992, 4.296] | 4.92 | 231.3 | ↑ +2.735 | 5.380 [5.304, 5.473] | 5.76 | 180.1 | ↑ +3.343 |
| HQ-09 | 961,642 | 107 | 4.801 [4.768, 5.285] | 5.83 | 201.6 | ↑ +3.307 | 7.146 [7.003, 7.227] | 7.54 | 136.2 | ↑ +5.103 |
| HQ-11 | 1,225,258 | 217 | 4.633 [4.546, 5.943] | 5.89 | 209.3 | ↑ +3.120 | 6.458 [6.411, 6.643] | 6.90 | 149.2 | ↑ +4.428 |

**1× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor + Ella | 27,370 | 5 | 1.461 [1.053, 1.568] | 1.92 | 627.9 | — | 2.037 [1.983, 2.124] | 2.64 | 456.7 | — |

</details>

## C and J · Copies of the installed layouts

[12 Copper Coves](evidence/HQ-08/stress-cove-12.webp) ·
[48 Craft islands](evidence/HQ-08/stress-island-48.webp)

These tests keep the neighbours, terrain, residents, props, groupings
and separate Map casters. The Copper Cove source is the seeded board with
its original buildings, pilot, completed buildings or full kit. The island
source is the validated Craft replay at tick 126 with its built shelter.
Compare the original, structure swap and structure plus scenery swap. A
wide camera forces the selected level across the *entire* layout. The real
cameras are measured separately.

Prepare each source once per case. Freeze the visible world matrices and
instance lists and place 1, 12 or 48 complete copies on the HQ-00 day studio
grid. Retain each source mesh's geometry, materials and cast/receive flags.
Use 1, 4 or 8 columns, 42-tile Cove spacing or 70-tile island spacing.
Scale by `min(1, 66 / (pitch × hypot(columns, rows) + 6))`. Keep the
studio floor and reference Ella. The real water plane is 356 tiles wide.
For the repeated islands the fixture keeps its two triangles and limits
it to a 68-tile square. The vertex shader passes local water coordinates
to the original depth lookup so each tile gets its own coast. Recorded
materials retain their time of day. The rig light is daylight. These are
submission and shading stress cases. Use the real replay for appearance
and frame budgets.

The grid has no lens or camera culling. Check actual submitted colour
triangles against 14,082 plus copies × source colour triangles, subtracting
the source's one lens triangle from each Mid or Close island. Check shadows
against 13,288 plus copies × source shadow triangles. Each copy preserves
the source's grouping. Distinct copies issue separate draws. The normal
schedule uses seed 419 at DPR 1.25.

**What the full layout adds.** A single forced Mid island goes from
726,563 to 525,302 triangles. Its GPU time rises from 5.132 to 6.752 ms
on RTX and from 6.742 to 7.348 ms on Iris. The reduction in submitted
geometry did not make the dressed scene cheaper. At Map the same comparison
costs 3.981 to 4.283 ms and 5.441 to 5.823 ms, including the reference pair.
Even one whole island forced to Mid exceeds 400,000 submissions.

**48 islands at Close.** The Iris context was lost twice with HQ-11 at
71,832,586 triangles. For a fair comparison I set aside all 15 ordinary
RTX windows and the five completed Iris windows for this block. I repeated
all three variants on both adapters as J (seed 426). J uses the same
HQ-00 timer with a one-pixel readback immediately *after* each
`endQuery`. This limits work in flight. Its time is outside the hardware
query and inside the throughput interval. One Iris J window lost its
context and resumed in a fresh, verified idle session. There are five
complete matched observations per case. Compare within J only.

<details>
<summary>All copied layout measurements · 60 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**1× · Close · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 849,580 | 272 | 7.860 [4.988, 7.896] | 8.43 | 124.0 | — | 13.358 [13.208, 13.666] | 13.67 | 73.5 | — |
| HQ-05 | 980,788 | 280 | 8.562 [6.677, 8.738] | 9.51 | 114.2 | ↑ +0.714 | 14.137 [14.047, 14.670] | 14.42 | 69.3 | ↑ +0.834 |
| HQ-07 | 1,034,892 | 284 | 8.872 [5.530, 8.951] | 9.84 | 110.2 | ↑ +1.013 | 14.487 [14.198, 14.760] | 14.74 | 67.8 | ↑ +1.074 |
| HQ-11 | 1,045,350 | 288 | 9.557 [5.319, 9.575] | 10.48 | 102.5 | ↑ +1.679 | 14.918 [14.871, 15.164] | 15.26 | 65.9 | ↑ +1.610 |

**12× · Close · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 9,893,890 | 3,209 | 26.362 [15.803, 34.897] | 31.35 | 37.6 | — | 37.897 [37.526, 38.262] | 38.59 | 25.6 | — |
| HQ-05 | 11,468,386 | 3,305 | 32.203 [16.922, 41.719] | 37.59 | 30.8 | ↑ +5.841 | 43.559 [43.369, 44.599] | 44.21 | 22.3 | ↑ +5.829 |
| HQ-07 | 12,117,634 | 3,353 | 35.174 [15.001, 44.693] | 41.77 | 28.2 | ↑ +8.813 | 46.272 [45.821, 46.346] | 47.02 | 21.0 | ↑ +8.317 |
| HQ-11 | 12,243,130 | 3,401 | 38.372 [16.645, 51.307] | 48.40 | 25.8 | ↑ +12.010 | 53.579 [52.903, 54.078] | 54.40 | 18.3 | ↑ +15.729 |

**48× · Close · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 39,493,450 | 12,821 | 99.864 [55.796, 99.870] | 99.88 | 9.9 | — | 48.993 [48.713, 49.157] | 50.24 | 18.5 | — |
| HQ-05 | 45,791,434 | 13,205 | 123.227 [58.250, 123.780] | 123.80 | 8.0 | ↑ +23.359 | 73.328 [71.946, 74.548] | 74.30 | 12.9 | ↑ +24.335 |
| HQ-07 | 48,388,426 | 13,397 | 133.147 [68.948, 133.384] | 133.45 | 7.5 | ↑ +33.283 | 84.657 [84.010, 85.482] | 85.59 | 11.3 | ↑ +35.815 |
| HQ-11 | 48,890,410 | 13,589 | 152.617 [99.480, 153.699] | 153.99 | 6.5 | ↑ +52.753 | 114.767 [114.526, 116.016] | 116.76 | 8.4 | ↑ +66.019 |

**1× · Mid · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 291,900 | 272 | 4.256 [4.249, 4.453] | 4.72 | 224.2 | — | 6.046 [5.948, 6.101] | 6.28 | 158.1 | — |
| HQ-05 | 314,122 | 280 | 4.482 [4.036, 4.671] | 4.92 | 213.9 | ↑ +0.219 | 6.240 [6.152, 6.302] | 6.50 | 153.4 | ↑ +0.204 |
| HQ-07 | 320,722 | 284 | 4.559 [4.515, 4.712] | 5.05 | 210.5 | ↑ +0.293 | 6.329 [6.263, 6.352] | 6.57 | 151.5 | ↑ +0.279 |
| HQ-11 | 295,858 | 288 | 4.645 [4.284, 4.857] | 5.04 | 206.3 | ↑ +0.388 | 6.388 [6.344, 6.512] | 6.65 | 149.7 | ↑ +0.374 |

**12× · Mid · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 3,201,730 | 3,209 | 20.300 [10.751, 20.352] | 21.28 | 48.4 | — | 27.389 [26.720, 27.588] | 27.97 | 35.0 | — |
| HQ-05 | 3,468,394 | 3,305 | 22.094 [12.137, 22.139] | 23.05 | 44.6 | ↑ +1.780 | 28.781 [28.196, 29.097] | 29.37 | 33.3 | ↑ +1.476 |
| HQ-07 | 3,547,594 | 3,353 | 22.706 [12.055, 22.815] | 23.30 | 43.4 | ↑ +2.406 | 29.442 [28.669, 29.922] | 30.13 | 32.6 | ↑ +2.109 |
| HQ-11 | 3,249,226 | 3,401 | 23.845 [14.437, 23.916] | 24.78 | 41.4 | ↑ +3.552 | 30.469 [29.731, 30.814] | 30.97 | 31.5 | ↑ +3.011 |

**48× · Mid · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 12,724,810 | 12,821 | 56.129 [47.082, 71.711] | 61.02 | 17.5 | — | 39.458 [39.411, 39.846] | 40.00 | 18.7 | — |
| HQ-05 | 13,791,466 | 13,205 | 56.896 [55.312, 67.198] | 62.73 | 17.3 | ↑ +2.538 | 45.400 [45.198, 45.841] | 45.93 | 17.7 | ↑ +5.953 |
| HQ-07 | 14,108,266 | 13,397 | 62.047 [55.020, 68.906] | 67.36 | 15.9 | ? +7.939 | 47.729 [47.594, 48.349] | 48.24 | 17.3 | ↑ +8.271 |
| HQ-11 | 12,914,794 | 13,589 | 74.840 [60.666, 83.482] | 82.01 | 13.2 | ↑ +13.585 | 52.791 [52.165, 53.153] | 53.46 | 16.3 | ↑ +13.240 |

**1× · Map · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 111,120 | 76 | 2.917 [2.909, 3.122] | 2.95 | 322.1 | — | 3.728 [3.642, 3.774] | 4.13 | 254.1 | — |
| HQ-05 | 112,892 | 82 | 2.964 [2.790, 3.180] | 3.00 | 317.4 | ≈ +0.049 | 3.734 [3.701, 3.827] | 4.09 | 253.8 | ≈ +0.032 |
| HQ-07 | 113,264 | 84 | 2.970 [1.992, 3.190] | 3.00 | 315.4 | ↑ +0.054 | 3.779 [3.636, 3.810] | 4.16 | 251.5 | ≈ +0.036 |
| HQ-11 | 114,750 | 86 | 3.002 [2.991, 3.199] | 3.03 | 312.4 | ↑ +0.082 | 3.802 [3.719, 3.900] | 4.16 | 249.4 | ↑ +0.111 |

**12× · Map · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1,032,370 | 857 | 6.980 [6.631, 6.985] | 7.77 | 139.3 | — | 9.074 [9.005, 9.128] | 9.43 | 105.4 | — |
| HQ-05 | 1,053,634 | 929 | 7.173 [6.892, 7.190] | 8.08 | 135.5 | ↑ +0.199 | 9.290 [9.189, 9.360] | 9.59 | 102.7 | ↑ +0.211 |
| HQ-07 | 1,058,098 | 953 | 7.174 [6.777, 7.772] | 7.90 | 135.6 | ↑ +0.196 | 9.241 [9.163, 9.409] | 9.48 | 103.3 | ↑ +0.165 |
| HQ-11 | 1,075,930 | 977 | 7.617 [7.008, 7.955] | 8.69 | 127.9 | ↑ +0.637 | 9.672 [9.566, 9.713] | 9.93 | 98.2 | ↑ +0.587 |

**48× · Map · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 4,047,370 | 3,413 | 18.675 [13.956, 20.640] | 19.62 | 52.8 | — | 22.713 [22.583, 22.950] | 23.27 | 42.0 | — |
| HQ-05 | 4,132,426 | 3,701 | 19.232 [14.214, 20.166] | 20.22 | 51.3 | ? +0.259 | 23.357 [23.201, 23.706] | 23.88 | 40.7 | ↑ +0.639 |
| HQ-07 | 4,150,282 | 3,797 | 19.445 [14.847, 20.941] | 20.71 | 50.7 | ↑ +0.695 | 23.309 [23.227, 23.689] | 23.94 | 40.8 | ↑ +0.644 |
| HQ-11 | 4,221,610 | 3,893 | 26.779 [22.283, 29.539] | 29.87 | 36.9 | ↑ +8.715 | 24.724 [24.536, 25.083] | 25.34 | 37.8 | ↑ +2.097 |

**1× · Close · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1,514,767 | 146 | 6.861 [3.783, 7.308] | 7.61 | 141.4 | — | 8.856 [8.768, 9.226] | 9.13 | 110.3 | — |
| HQ-09 | 1,530,107 | 146 | 6.959 [5.192, 7.364] | 7.80 | 139.8 | ↑ +0.101 | 8.982 [8.878, 9.445] | 9.22 | 108.9 | ↑ +0.155 |
| HQ-11 | 1,523,312 | 146 | 14.147 [6.356, 14.631] | 15.55 | 69.6 | ↑ +6.839 | 11.648 [11.431, 11.924] | 11.93 | 84.3 | ↑ +2.698 |

**12× · Close · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 17,876,134 | 1,697 | 37.756 [20.000, 37.762] | 38.65 | 26.3 | — | 31.006 [30.878, 31.141] | 31.63 | 31.7 | — |
| HQ-09 | 18,060,214 | 1,697 | 38.475 [20.423, 38.487] | 39.38 | 25.9 | ↑ +0.713 | 32.012 [31.915, 32.248] | 32.67 | 30.7 | ↑ +1.037 |
| HQ-11 | 17,978,674 | 1,697 | 110.594 [44.371, 110.688] | 110.73 | 9.0 | ↑ +72.836 | 73.289 [73.065, 73.732] | 74.89 | 13.5 | ↑ +42.352 |

**1× · Mid · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 726,563 | 146 | 5.132 [5.080, 5.153] | 5.19 | 187.4 | — | 6.742 [6.674, 6.850] | 7.04 | 144.1 | — |
| HQ-09 | 726,091 | 146 | 5.160 [5.154, 5.199] | 5.41 | 186.9 | ? +0.064 | 6.789 [6.706, 6.812] | 7.08 | 142.8 | ≈ -0.010 |
| HQ-11 | 525,302 | 146 | 6.752 [6.664, 7.064] | 7.26 | 143.8 | ↑ +1.620 | 7.348 [7.313, 7.412] | 7.63 | 131.9 | ↑ +0.627 |

**12× · Mid · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 8,417,686 | 1,697 | 27.372 [15.552, 27.421] | 28.26 | 36.2 | — | 25.225 [24.946, 25.728] | 25.83 | 38.8 | — |
| HQ-09 | 8,412,022 | 1,697 | 27.499 [24.059, 27.623] | 28.40 | 36.1 | ↑ +0.081 | 25.550 [25.071, 25.857] | 26.09 | 38.4 | ↑ +0.219 |
| HQ-11 | 6,002,554 | 1,697 | 38.545 [29.166, 38.897] | 39.31 | 25.8 | ↑ +11.223 | 29.769 [29.367, 30.017] | 30.49 | 33.0 | ↑ +4.421 |

**48× · Mid · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 33,588,634 | 6,773 | 82.567 [52.385, 82.637] | 83.78 | 12.1 | — | 62.513 [62.014, 63.572] | 63.33 | 15.6 | — |
| HQ-09 | 33,565,978 | 6,773 | 83.041 [52.721, 83.169] | 84.78 | 12.0 | ↑ +0.411 | 62.860 [62.543, 64.392] | 63.86 | 15.5 | ↑ +0.562 |
| HQ-11 | 23,928,106 | 6,773 | 115.193 [66.207, 115.293] | 115.35 | 8.7 | ↑ +32.626 | 75.135 [74.293, 76.472] | 77.05 | 13.0 | ↑ +12.623 |

**1× · Map · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 303,472 | 146 | 3.981 [3.966, 4.007] | 4.00 | 239.6 | — | 5.441 [5.345, 5.461] | 5.77 | 176.8 | — |
| HQ-09 | 302,456 | 146 | 4.001 [1.971, 4.013] | 4.31 | 239.0 | ≈ +0.012 | 5.406 [5.337, 5.495] | 5.71 | 178.0 | ≈ -0.009 |
| HQ-11 | 291,084 | 146 | 4.283 [3.735, 4.308] | 4.30 | 223.9 | ↑ +0.302 | 5.823 [5.745, 5.894] | 6.15 | 166.1 | ↑ +0.400 |

**12× · Map · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 3,340,594 | 1,697 | 17.496 [14.578, 17.580] | 18.45 | 56.5 | — | 18.296 [17.914, 18.949] | 18.75 | 53.2 | — |
| HQ-09 | 3,328,402 | 1,697 | 17.534 [14.609, 17.569] | 18.54 | 56.4 | ≈ +0.031 | 18.317 [17.830, 19.059] | 18.72 | 53.1 | ? +0.083 |
| HQ-11 | 3,191,938 | 1,697 | 19.308 [15.762, 19.401] | 20.27 | 51.3 | ↑ +1.781 | 20.643 [20.289, 20.979] | 21.15 | 47.3 | ↑ +2.347 |

**48× · Map · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 13,280,266 | 6,773 | 45.384 [22.919, 45.554] | 49.48 | 21.9 | — | 33.481 [33.115, 34.436] | 34.30 | 28.6 | — |
| HQ-09 | 13,231,498 | 6,773 | 45.488 [25.455, 45.624] | 50.91 | 21.8 | ↑ +0.104 | 33.859 [33.502, 34.514] | 34.65 | 28.1 | ↑ +0.387 |
| HQ-11 | 12,685,642 | 6,773 | 48.642 [25.707, 48.747] | 51.70 | 20.4 | ↑ +3.193 | 36.537 [36.261, 37.325] | 37.41 | 26.2 | ↑ +3.057 |

</details>

<details>
<summary>All individually drained 48-island Close measurements · 3 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

Each timed draw is followed by a separate one-pixel readback **after**
closing its hardware query. The fps column includes this extra drain.

**48× · Close · Craft · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 71,422,426 | 6,773 | 36.297 [35.116, 41.014] | 39.73 | 24.1 | — | 83.110 [82.321, 84.899] | 83.77 | 9.7 | — |
| HQ-09 | 72,158,746 | 6,773 | 37.760 [35.321, 42.332] | 43.81 | 23.4 | ? +0.862 | 88.137 [86.342, 88.766] | 88.96 | 9.2 | ↑ +4.021 |
| HQ-11 | 71,832,586 | 6,773 | 86.208 [80.769, 99.076] | 88.57 | 10.9 | ↑ +47.852 | 250.648 [244.380, 255.311] | 253.45 | 3.7 | ↑ +167.591 |

</details>

### Integrity checks and retests

A hardware timer can return an impossible value even without a disjoint
flag. Require `gpuMs × validSamples ≤ elapsedMs` for the sequential,
non-overlapping queries. Two Iris windows failed this check. One reported
649.522 ms across 1,488 valid samples in a 6.026 s window (B, HQ-09 Map ×
12). The other reported 30,266.013 ms across 32 samples in 8.640 s (J,
HQ-11 Close × 48). Retain the original records for audit and replace each
**entire** affected comparison in its original shuffled order, including
the controls. All seven replacement windows passed under a new idle check
(R1). The B table supersedes the interim version. No hardware-query
disjoint flag explained the anomalies. Failed attempts, superseded rows
and conditioning draws are excluded from totals.

## D · Actual board cameras and selective Close

[![Fresh shadows and GPU price at actual viewpoints](evidence/HQ-08/street-cost.webp)](evidence/HQ-08/street-cost.webp)

Use the [seeded board placements](../../../frontend/specimens/quality/hq05/boards.ts)
and native Close, Mid and Map cameras in the [street study](../../../frontend/specimens/quality/hq05/street.ts).
Open the four kits and limit the catalogue to the indicated cumulative
batch. Call `show` with the board, detail, variant and light. On every
draw set `rig.renderer.shadowMap.needsUpdate = true` and call
`rig.paint()`. Record both counters, then an adjacent cached redraw for
colour. Use seed 420, DPR 1.25 and day unless the row specifies night.
One extra Close block sets `focus` to `shore_cottage`. All other lots
use Mid geometry in that Close camera.

* **Copper Cove.** The full kit at Close submits 647,932 triangles. With
  only Cockle at Close, the same camera submits 265,644. That saves
  382,288 triangles and a paired median of 1.926 ms on RTX and 3.038 ms
  on Iris. All five passes agree. At Mid the final kit is faster by day
  than at night by 1.488 and 2.892 ms respectively, with identical
  triangle counts. The night board includes point lights.
* **Village and town.** With all lots at Close the final boards reach
  1,086,264 and 865,080 triangles. The Iris medians reach 16.398 and
  17.192 ms. At Mid, 362,474 and 332,160 triangles fit the count limit.
  The village leaves room for only 37,526 more submissions in this view.
  A local promotion must account for the surrounding scene.
* **Old art also has limits.** The original Cove and village already exceed
  the cap when forced to Close. The original town street at Close has only
  976 triangles to spare. These fixtures test rollout choices. They are
  separate from the production replays.

<details>
<summary>All native board measurements · 44 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**Close · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 452,162 | 142 | 5.843 [3.796, 5.847] | 6.77 | 166.2 | — | 7.802 [7.331, 7.892] | 8.06 | 124.0 | — |
| HQ-05 | 583,370 | 150 | 8.323 [7.909, 8.719] | 9.32 | 117.5 | ↑ +2.868 | 11.263 [10.645, 11.402] | 11.59 | 86.5 | ↑ +3.425 |
| HQ-07 | 637,474 | 154 | 9.008 [8.577, 9.625] | 9.74 | 108.5 | ↑ +3.719 | 12.459 [11.683, 12.612] | 12.88 | 78.6 | ↑ +4.653 |
| HQ-11 | 647,932 | 158 | 9.962 [9.774, 10.073] | 10.85 | 98.1 | ↑ +4.118 | 13.657 [13.031, 13.836] | 14.01 | 71.9 | ↑ +5.855 |

**Mid · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 232,680 | 213 | 5.465 [5.462, 5.475] | 5.64 | 176.3 | — | 7.364 [7.158, 7.377] | 7.59 | 131.1 | — |
| HQ-05 | 254,902 | 221 | 6.014 [5.525, 6.021] | 6.25 | 160.5 | ↑ +0.546 | 8.006 [7.811, 8.113] | 8.27 | 120.8 | ↑ +0.658 |
| HQ-07 | 261,502 | 225 | 6.193 [6.108, 6.255] | 6.44 | 156.0 | ↑ +0.731 | 8.265 [8.165, 8.339] | 8.51 | 117.2 | ↑ +0.962 |
| HQ-11 | 236,638 | 229 | 6.503 [6.403, 6.537] | 6.93 | 148.8 | ↑ +1.031 | 8.553 [8.453, 8.583] | 8.82 | 112.9 | ↑ +1.214 |

**Map · Cove · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 83,750 | 71 | 1.796 [1.784, 1.820] | 2.10 | 510.3 | — | 2.330 [2.308, 2.381] | 2.90 | 394.4 | — |
| HQ-05 | 85,522 | 77 | 1.847 [1.839, 1.855] | 2.16 | 499.8 | ≈ +0.043 | 2.379 [2.354, 2.424] | 2.95 | 386.3 | ≈ +0.045 |
| HQ-07 | 85,894 | 79 | 1.854 [1.836, 1.860] | 2.16 | 496.0 | ? +0.058 | 2.430 [2.364, 2.439] | 2.98 | 379.0 | ? +0.055 |
| HQ-11 | 87,380 | 81 | 1.883 [1.862, 1.898] | 2.19 | 486.1 | ↑ +0.078 | 2.463 [2.435, 2.514] | 3.01 | 371.7 | ↑ +0.155 |

**Close · Village · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 453,898 | 126 | 5.683 [5.666, 5.696] | 5.95 | 170.2 | — | 7.393 [7.340, 7.474] | 7.67 | 130.5 | — |
| HQ-05 | 615,514 | 134 | 8.848 [8.102, 8.887] | 9.84 | 110.7 | ↑ +3.152 | 11.192 [11.143, 11.251] | 11.54 | 87.1 | ↑ +3.795 |
| HQ-07 | 782,242 | 137 | 10.818 [9.998, 10.859] | 11.91 | 90.8 | ↑ +5.143 | 13.534 [13.462, 13.758] | 13.87 | 72.5 | ↑ +6.194 |
| HQ-09 | 974,832 | 146 | 11.883 [11.456, 12.496] | 12.71 | 83.0 | ↑ +6.210 | 15.510 [15.236, 15.753] | 15.87 | 63.2 | ↑ +8.127 |
| HQ-11 | 1,086,264 | 150 | 12.550 [12.335, 12.820] | 13.55 | 78.4 | ↑ +6.878 | 16.398 [16.317, 16.795] | 16.87 | 60.0 | ↑ +9.022 |

**Mid · Village · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 279,420 | 204 | 5.014 [4.724, 5.047] | 5.23 | 191.7 | — | 6.664 [6.563, 6.740] | 6.90 | 144.0 | — |
| HQ-05 | 303,176 | 212 | 6.094 [5.501, 6.109] | 6.83 | 159.0 | ↑ +1.063 | 8.062 [7.930, 8.148] | 8.34 | 120.1 | ↑ +1.398 |
| HQ-07 | 320,302 | 216 | 7.022 [6.799, 7.195] | 7.68 | 138.3 | ↑ +2.066 | 9.547 [9.257, 9.797] | 9.92 | 101.6 | ↑ +2.813 |
| HQ-09 | 342,124 | 226 | 7.565 [7.500, 7.806] | 8.24 | 128.6 | ↑ +2.552 | 10.528 [10.354, 10.730] | 10.91 | 92.5 | ↑ +3.832 |
| HQ-11 | 362,474 | 230 | 7.881 [7.586, 8.082] | 8.61 | 123.7 | ↑ +2.868 | 10.691 [10.558, 10.947] | 11.12 | 90.8 | ↑ +4.038 |

**Map · Village · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 163,110 | 90 | 1.961 [1.698, 1.969] | 2.25 | 473.6 | — | 2.495 [2.355, 2.499] | 3.03 | 370.0 | — |
| HQ-05 | 164,042 | 96 | 2.015 [1.751, 2.023] | 2.31 | 461.8 | ≈ +0.050 | 2.585 [2.472, 2.630] | 3.11 | 354.3 | ↑ +0.117 |
| HQ-07 | 164,406 | 100 | 2.067 [1.808, 2.088] | 2.34 | 448.9 | ↑ +0.110 | 2.599 [2.467, 2.686] | 3.10 | 353.7 | ↑ +0.132 |
| HQ-09 | 167,814 | 110 | 2.098 [1.871, 2.116] | 2.38 | 441.6 | ↑ +0.146 | 2.712 [2.561, 2.727] | 3.22 | 341.0 | ↑ +0.217 |
| HQ-11 | 169,474 | 112 | 2.135 [1.893, 2.140] | 2.41 | 435.1 | ↑ +0.175 | 2.786 [2.684, 2.796] | 3.29 | 330.5 | ↑ +0.299 |

**Close · Street · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 399,024 | 100 | 5.571 [5.545, 5.577] | 6.50 | 173.9 | — | 7.324 [7.236, 7.376] | 7.57 | 132.2 | — |
| HQ-09 | 661,780 | 110 | 10.558 [10.448, 11.686] | 11.79 | 93.0 | ↑ +4.990 | 14.791 [14.498, 15.107] | 15.25 | 66.4 | ↑ +7.523 |
| HQ-11 | 865,080 | 114 | 12.441 [12.312, 12.855] | 13.73 | 79.0 | ↑ +6.868 | 17.192 [17.013, 17.423] | 17.69 | 57.4 | ↑ +9.924 |

**Mid · Street · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 261,782 | 165 | 4.612 [4.610, 4.632] | 4.80 | 208.1 | — | 6.294 [6.058, 6.341] | 6.58 | 152.4 | — |
| HQ-09 | 291,654 | 175 | 5.952 [5.527, 6.175] | 6.77 | 163.2 | ↑ +1.340 | 8.312 [7.976, 8.419] | 8.64 | 116.7 | ↑ +2.018 |
| HQ-11 | 332,160 | 179 | 6.305 [6.024, 6.668] | 7.06 | 153.7 | ↑ +1.693 | 8.844 [8.610, 9.025] | 9.18 | 109.5 | ↑ +2.550 |

**Map · Street · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 160,602 | 80 | 1.958 [1.877, 1.963] | 2.25 | 474.3 | — | 2.492 [2.408, 2.514] | 3.02 | 370.7 | — |
| HQ-09 | 162,986 | 88 | 2.053 [1.930, 2.056] | 2.31 | 455.0 | ↑ +0.093 | 2.574 [2.541, 2.612] | 3.08 | 358.7 | ↑ +0.109 |
| HQ-11 | 165,402 | 90 | 2.058 [2.055, 2.079] | 2.34 | 448.5 | ↑ +0.102 | 2.672 [2.659, 2.707] | 3.16 | 344.9 | ↑ +0.203 |

**Close · Cove · DPR 1.25 · one Close lot**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 180,042 | 144 | 4.910 [4.900, 4.917] | 5.20 | 196.2 | — | 6.426 [6.259, 6.476] | 6.67 | 149.6 | — |
| HQ-05 | 283,908 | 150 | 7.387 [6.881, 7.402] | 8.31 | 131.6 | ↑ +2.478 | 9.342 [9.199, 9.388] | 9.63 | 104.2 | ↑ +2.911 |
| HQ-07 | 290,508 | 154 | 7.351 [7.147, 7.899] | 8.03 | 131.7 | ↑ +2.438 | 9.972 [9.896, 10.276] | 10.31 | 97.4 | ↑ +3.558 |
| HQ-11 | 265,644 | 158 | 7.979 [7.779, 8.241] | 8.62 | 122.1 | ↑ +3.069 | 10.687 [10.403, 10.736] | 11.03 | 91.1 | ↑ +4.259 |

**Mid · Cove · DPR 1.25 · night**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 232,680 | 213 | 7.163 [7.114, 7.233] | 7.73 | 135.6 | — | 10.524 [10.424, 10.855] | 10.84 | 92.5 | — |
| HQ-05 | 254,902 | 221 | 7.466 [6.936, 7.594] | 8.11 | 130.2 | ? +0.323 | 11.124 [11.052, 11.501] | 11.48 | 87.6 | ↑ +0.607 |
| HQ-07 | 261,502 | 225 | 7.789 [7.668, 7.846] | 8.81 | 124.9 | ↑ +0.614 | 11.333 [11.266, 11.508] | 11.68 | 85.8 | ↑ +0.790 |
| HQ-11 | 236,638 | 229 | 7.982 [7.665, 8.136] | 8.99 | 122.4 | ↑ +0.839 | 11.435 [11.256, 11.684] | 11.81 | 85.2 | ↑ +0.853 |

</details>

## E · Watch render options

[![Paired GPU changes from enabling each switch](evidence/HQ-08/watch-options.webp)](evidence/HQ-08/watch-options.webp)

The controlled matrix uses [the actual Watch renderer](../../../frontend/src/render3d/watch.ts)
and the project's two validated recordings at Showcase tick 36 (day) and
Craft tick 126 (night). The second scene has a built shelter. Each of the
four URL combinations opens the real stage. Test Island, Mid and Close at
DPR 1 and 1.25. For Mid and Close focus on (16.5, 36.5) in Showcase and
(39.5, 31.5) in Craft, the [HQ-10 test positions](../../../frontend/tests/hq10-scene.mjs).
Seed 421. The 1600 × 1000 canvas here fills the test viewport. Menu layout
and playback are separate costs.

Use `ReplayStore.load` with the validated bundle. Pass the stored bundle
to `openWatch`, seek once, set the stop and focus, and drain the paused
[frame queue](../../../frontend/specimens/quality/hq09/island.ts). Each
query invalidates shadows and steps the queue once at the same time stamp.
Check one frame per step, frozen replay and camera, and matching actual
draw counts before and after the window. Use normal motion preference.
The lens strengths at Island, Mid and Close are 0, 1.5 and 2 on Standard
and 0, 0.57 and 0.76 on High. Check triangle equality in **each pass**
between separate draws and instances at the same quality.

* **High.** With separate draws, the eight Iris Mid and Close pairs add
  0.902–2.064 ms. All eight clear the repeat rule. On RTX, six of those
  eight pairs are repeatable increases. The largest paired median increase
  is 0.253 ms. Island has no lens. No standalone High penalty at Island
  is repeatable across four windows on either device. The [extra target
  storage](HQ-06-report.md) still matters.
* **Instancing.** At the default quality the Showcase Island falls from
  97 calls to 79, Craft from 141 to 103. Zero of the 12 conditions per GPU
  show a repeatable GPU saving. Iris Craft Mid at DPR 1.25 gets **slower**
  by 0.238 ms. With High enabled that same case gets faster by 0.262 ms.
  The other repeatable Iris saving with High is 0.109 ms at Showcase Island
  DPR 1.25. Other pairs move in the opposite direction or lack support.
  These results do not justify promising a frame-rate improvement from
  [the draw-count reduction](HQ-10-report.md).
* **Display change.** A second monitor appeared after the first two RTX
  passes. The in-flight window was rejected when the native display changed.
  The first two pass medians were 4.236 and 4.264 ms. The next three were
  1.170, 1.228 and 1.229 ms. The revised setup keeps the rendering tab on
  the original panel, with a static progress page on the other display in
  the same browser job. I reran **both entire earlier passes** at their
  original positions in the test order (R2). An Iris window that changed
  camera was rejected and repeated. The test canvas ignores pointer input
  for fixed poses. The viewer itself is unchanged.
* **Comparability.** A–D, G and J describe the earlier single-display setup.
  E, F and the individual lot study use the later dual-display setup. The
  visible display change coincided with a large change in sustained RTX
  throughput. The source of the speed change is not isolated. Compare
  choices within the same group. Do not subtract an earlier grid price
  from a later Watch view.

### Separate option effects

The four contrasts change one switch at a time. Negative changes are
savings in GPU milliseconds. Each contrast reports the paired median,
with the same repeat rule used for the grids. The last column gives
the original and batched calls with the default render quality.

| Replay | DPR | Stop | GPU | High on separate draws | High on batches | Batch at default | Batch at High | Calls |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Showcase | 1 | Close | RTX | ≈ +0.023 | ↑ +0.175 | ? -0.063 | ? +0.123 | 28 → 28 |
| Showcase | 1 | Close | Iris | ↑ +0.902 | ↑ +0.926 | ≈ -0.029 | ≈ -0.008 | 28 → 28 |
| Showcase | 1 | Mid | RTX | ↑ +0.155 | ≈ +0.047 | ≈ +0.046 | ? -0.057 | 58 → 55 |
| Showcase | 1 | Mid | Iris | ↑ +1.038 | ↑ +0.989 | ? -0.067 | ? -0.090 | 58 → 55 |
| Showcase | 1 | Island | RTX | ≈ -0.025 | ≈ +0.022 | ≈ +0.026 | ≈ +0.027 | 97 → 79 |
| Showcase | 1 | Island | Iris | ? +0.064 | ? +0.104 | ? +0.062 | ↑ +0.098 | 97 → 79 |
| Showcase | 1.25 | Close | RTX | ↑ +0.091 | ≈ +0.019 | ≈ -0.018 | ≈ -0.029 | 28 → 28 |
| Showcase | 1.25 | Close | Iris | ↑ +1.416 | ↑ +1.371 | ? -0.084 | ? -0.074 | 28 → 28 |
| Showcase | 1.25 | Mid | RTX | ↑ +0.185 | ↑ +0.245 | ? -0.079 | ≈ +0.043 | 58 → 55 |
| Showcase | 1.25 | Mid | Iris | ↑ +1.520 | ↑ +1.649 | ≈ +0.032 | ? +0.083 | 58 → 55 |
| Showcase | 1.25 | Island | RTX | ≈ +0.004 | ≈ -0.016 | ≈ +0.028 | ≈ +0.029 | 97 → 79 |
| Showcase | 1.25 | Island | Iris | ? +0.056 | ≈ +0.010 | ≈ +0.014 | ↓ -0.109 | 97 → 79 |
| Craft | 1 | Close | RTX | ? +0.054 | ≈ +0.025 | ≈ -0.005 | ≈ -0.003 | 72 → 70 |
| Craft | 1 | Close | Iris | ↑ +0.905 | ↑ +1.277 | ≈ -0.024 | ↑ +0.383 | 72 → 70 |
| Craft | 1 | Mid | RTX | ↑ +0.111 | ↑ +0.248 | ≈ -0.039 | ? +0.095 | 113 → 95 |
| Craft | 1 | Mid | Iris | ↑ +1.140 | ↑ +1.256 | ? -0.111 | ≈ +0.035 | 113 → 95 |
| Craft | 1 | Island | RTX | ≈ +0.030 | ≈ -0.011 | ≈ -0.029 | ≈ -0.029 | 141 → 103 |
| Craft | 1 | Island | Iris | ? +0.062 | ≈ +0.023 | ≈ +0.025 | ≈ -0.048 | 141 → 103 |
| Craft | 1.25 | Close | RTX | ↑ +0.129 | ↑ +0.137 | ≈ -0.035 | ? -0.066 | 72 → 70 |
| Craft | 1.25 | Close | Iris | ↑ +1.657 | ↑ +1.618 | ? +0.064 | ≈ +0.039 | 72 → 70 |
| Craft | 1.25 | Mid | RTX | ↑ +0.253 | ↑ +0.169 | ? +0.077 | ≈ -0.011 | 113 → 95 |
| Craft | 1.25 | Mid | Iris | ↑ +2.064 | ↑ +1.418 | ↑ +0.238 | ↓ -0.262 | 113 → 95 |
| Craft | 1.25 | Island | RTX | ≈ +0.018 | ≈ +0.008 | ≈ +0.019 | ? +0.088 | 141 → 103 |
| Craft | 1.25 | Island | Iris | ? +0.196 | ≈ -0.033 | ? +0.233 | ? -0.078 | 141 → 103 |

<details>
<summary>All Watch option measurements · 48 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**Close · Showcase · 36 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 122,406 | 28 | 0.755 [0.590, 0.772] | 2.04 | 1130.0 | — | 4.678 [4.591, 4.800] | 5.58 | 204.1 | — |
| Instances | 122,406 | 28 | 0.695 [0.631, 0.704] | 1.23 | 1239.9 | ? -0.063 | 4.649 [4.559, 4.722] | 5.65 | 205.3 | ≈ -0.029 |
| High | 122,406 | 28 | 0.748 [0.707, 2.559] | 1.41 | 1152.7 | ≈ +0.023 | 5.588 [5.521, 5.857] | 6.73 | 172.7 | ↑ +0.902 |
| Both | 122,406 | 28 | 0.869 [0.723, 0.919] | 2.52 | 1010.5 | ↑ +0.108 | 5.526 [5.466, 5.734] | 6.55 | 174.2 | ↑ +0.894 |

**Mid · Showcase · 36 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 191,784 | 58 | 0.987 [0.964, 1.022] | 2.48 | 890.2 | — | 5.539 [5.384, 5.667] | 6.38 | 173.6 | — |
| Instances | 191,784 | 55 | 1.030 [1.011, 1.086] | 2.65 | 867.4 | ≈ +0.046 | 5.491 [5.360, 5.517] | 6.30 | 175.3 | ? -0.067 |
| High | 184,446 | 55 | 1.174 [1.045, 1.223] | 3.14 | 767.7 | ↑ +0.155 | 6.623 [6.377, 6.903] | 7.58 | 146.3 | ↑ +1.038 |
| Both | 184,446 | 54 | 1.068 [1.001, 1.203] | 1.92 | 834.5 | ? +0.104 | 6.468 [6.349, 6.777] | 7.48 | 150.0 | ↑ +0.893 |

**Map · Showcase · 36 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 262,220 | 97 | 1.072 [0.710, 1.154] | 1.73 | 831.5 | — | 4.664 [4.379, 4.896] | 5.23 | 204.9 | — |
| Instances | 262,220 | 79 | 1.109 [0.736, 1.137] | 1.85 | 802.5 | ≈ +0.026 | 4.676 [4.498, 5.006] | 5.26 | 204.7 | ? +0.062 |
| High | 262,220 | 97 | 1.096 [0.685, 1.173] | 1.93 | 806.9 | ≈ -0.025 | 4.728 [4.372, 4.929] | 5.29 | 202.8 | ? +0.064 |
| Both | 262,220 | 79 | 1.116 [0.952, 1.297] | 1.91 | 806.6 | ? +0.060 | 4.826 [4.448, 4.987] | 5.30 | 198.8 | ↑ +0.068 |

**Close · Showcase · 36 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 122,406 | 28 | 1.027 [0.882, 1.129] | 2.55 | 865.7 | — | 6.959 [6.785, 7.208] | 7.96 | 139.3 | — |
| Instances | 122,406 | 28 | 1.033 [0.934, 1.271] | 1.78 | 858.5 | ≈ -0.018 | 6.893 [6.863, 7.127] | 7.97 | 140.8 | ? -0.084 |
| High | 122,406 | 28 | 1.142 [1.062, 3.155] | 2.23 | 782.1 | ↑ +0.091 | 8.377 [8.248, 8.450] | 9.72 | 116.3 | ↑ +1.416 |
| Both | 122,406 | 28 | 1.165 [1.021, 1.186] | 3.23 | 776.5 | ≈ +0.047 | 8.308 [8.220, 8.391] | 9.55 | 117.5 | ↑ +1.397 |

**Mid · Showcase · 36 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 191,784 | 58 | 1.484 [1.288, 1.575] | 3.72 | 617.1 | — | 7.802 [7.662, 7.921] | 8.78 | 124.7 | — |
| Instances | 191,784 | 55 | 1.380 [1.287, 1.497] | 3.61 | 665.7 | ? -0.079 | 7.903 [7.676, 8.062] | 8.89 | 123.1 | ≈ +0.032 |
| High | 184,446 | 55 | 1.621 [1.436, 1.869] | 4.47 | 568.4 | ↑ +0.185 | 9.376 [9.322, 9.481] | 10.65 | 104.4 | ↑ +1.520 |
| Both | 184,446 | 54 | 1.619 [1.509, 1.845] | 4.31 | 569.8 | ? +0.180 | 9.405 [9.322, 9.797] | 10.62 | 103.9 | ↑ +1.663 |

**Map · Showcase · 36 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 262,220 | 97 | 1.509 [1.366, 1.576] | 2.56 | 602.0 | — | 6.047 [5.425, 6.382] | 6.89 | 159.6 | — |
| Instances | 262,220 | 79 | 1.584 [1.358, 1.607] | 2.57 | 579.8 | ≈ +0.028 | 6.061 [5.489, 6.414] | 6.76 | 159.2 | ≈ +0.014 |
| High | 262,220 | 97 | 1.467 [1.348, 1.560] | 2.60 | 622.2 | ≈ +0.004 | 6.052 [5.645, 6.610] | 6.83 | 159.1 | ? +0.056 |
| Both | 262,220 | 79 | 1.562 [1.342, 1.599] | 2.61 | 586.4 | ≈ +0.023 | 5.987 [5.537, 6.292] | 6.74 | 160.0 | ? -0.053 |

**Close · Craft · 126 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 263,956 | 72 | 0.912 [0.904, 0.920] | 2.10 | 955.3 | — | 5.530 [5.443, 5.801] | 6.25 | 173.7 | — |
| Instances | 263,956 | 70 | 0.899 [0.846, 0.993] | 2.03 | 959.2 | ≈ -0.005 | 5.506 [5.448, 5.578] | 6.26 | 174.2 | ≈ -0.024 |
| High | 250,954 | 69 | 0.968 [0.920, 1.019] | 2.42 | 902.6 | ? +0.054 | 6.452 [6.400, 6.832] | 7.18 | 149.9 | ↑ +0.905 |
| Both | 250,954 | 68 | 0.961 [0.924, 0.981] | 2.40 | 907.5 | ? +0.051 | 6.783 [6.446, 6.859] | 7.66 | 141.9 | ↑ +1.245 |

**Mid · Craft · 126 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 352,554 | 113 | 1.113 [0.895, 1.238] | 2.51 | 796.3 | — | 6.261 [6.033, 6.457] | 6.95 | 153.8 | — |
| Instances | 352,554 | 95 | 1.094 [0.856, 1.120] | 1.44 | 813.3 | ≈ -0.039 | 6.188 [5.975, 7.204] | 6.84 | 155.9 | ? -0.111 |
| High | 343,556 | 108 | 1.264 [0.945, 1.420] | 3.41 | 701.1 | ↑ +0.111 | 7.396 [7.214, 7.797] | 8.05 | 130.9 | ↑ +1.140 |
| Both | 343,556 | 94 | 1.316 [1.040, 1.376] | 3.50 | 690.0 | ↑ +0.210 | 7.455 [7.262, 7.495] | 8.20 | 130.2 | ↑ +1.175 |

**Map · Craft · 126 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 276,102 | 141 | 1.198 [1.180, 1.420] | 1.96 | 748.9 | — | 5.304 [4.940, 5.734] | 5.92 | 180.3 | — |
| Instances | 276,102 | 103 | 1.211 [1.169, 1.254] | 1.95 | 737.6 | ≈ -0.029 | 5.372 [4.966, 5.624] | 5.91 | 178.9 | ≈ +0.025 |
| High | 276,102 | 141 | 1.228 [1.185, 1.391] | 1.99 | 730.0 | ≈ +0.030 | 5.303 [5.011, 5.437] | 5.97 | 180.7 | ? +0.062 |
| Both | 276,102 | 103 | 1.210 [1.157, 1.247] | 1.95 | 741.9 | ≈ +0.012 | 5.302 [4.994, 5.398] | 5.82 | 181.0 | ≈ -0.002 |

**Close · Craft · 126 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 263,956 | 72 | 1.268 [1.065, 3.315] | 2.86 | 703.3 | — | 7.866 [7.721, 7.890] | 8.69 | 123.2 | — |
| Instances | 263,956 | 70 | 1.231 [1.044, 1.233] | 1.39 | 729.5 | ≈ -0.035 | 7.895 [7.784, 8.296] | 8.79 | 122.6 | ? +0.064 |
| High | 250,954 | 69 | 1.466 [1.171, 1.502] | 3.47 | 622.9 | ↑ +0.129 | 9.547 [9.292, 9.647] | 10.44 | 102.0 | ↑ +1.657 |
| Both | 250,954 | 68 | 1.302 [1.137, 1.654] | 1.52 | 685.0 | ? +0.071 | 9.586 [9.345, 9.626] | 10.59 | 101.7 | ↑ +1.730 |

**Mid · Craft · 126 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 352,554 | 113 | 1.554 [1.304, 1.647] | 3.56 | 587.2 | — | 8.702 [8.593, 8.813] | 9.52 | 111.5 | — |
| Instances | 352,554 | 95 | 1.631 [1.159, 1.680] | 3.79 | 563.9 | ? +0.077 | 8.985 [8.678, 9.301] | 9.80 | 107.7 | ↑ +0.238 |
| High | 343,556 | 108 | 1.807 [1.492, 1.963] | 4.41 | 506.3 | ↑ +0.253 | 10.666 [10.598, 10.896] | 11.78 | 91.7 | ↑ +2.064 |
| Both | 343,556 | 94 | 1.849 [1.316, 2.114] | 4.82 | 497.9 | ↑ +0.202 | 10.404 [10.370, 10.615] | 11.44 | 93.4 | ↑ +1.802 |

**Map · Craft · 126 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 276,102 | 141 | 1.607 [1.534, 1.756] | 2.59 | 565.1 | — | 6.749 [6.690, 7.252] | 7.58 | 142.7 | — |
| Instances | 276,102 | 103 | 1.668 [1.494, 1.739] | 2.58 | 548.4 | ≈ +0.019 | 6.930 [6.748, 7.030] | 7.73 | 139.4 | ? +0.233 |
| High | 276,102 | 141 | 1.556 [1.552, 1.747] | 2.59 | 587.4 | ≈ +0.018 | 6.900 [6.794, 7.248] | 7.68 | 139.9 | ? +0.196 |
| Both | 276,102 | 103 | 1.650 [1.588, 1.686] | 2.64 | 558.1 | ≈ +0.043 | 6.795 [6.716, 7.194] | 7.62 | 142.3 | ≈ -0.015 |

</details>

## F · Craft replay with installed structures and scenery

[![Actual camera loads for structures and scenery](evidence/HQ-08/watch-scenery.webp)](evidence/HQ-08/watch-scenery.webp)

Use the Watch setup in E with both production switches off, seed 422 and
the three Craft ticks below. Compare the original, the [HQ-09 structure
study](../../../frontend/specimens/quality/hq09/island.ts) and the
same setup with the [HQ-11 scenery](../../../frontend/specimens/quality/hq11/scatter.ts).
For each pose preserve the live world matrices and entity list. Hide only
the replaced meshes and restore them before the next setup. The specimens
use the kit's own part instances. The two production switches price the
shipping assets separately in E.

Island uses the normal full view. In Mid and Close focus on the centre
of the first shelter site or, in its absence, the campfire. Each trio
must agree on replay time, light, camera, lens and stop. Check the same
structure list, part counts and cameras across the two substitutes.

| Tick | Light | Active structures | Focus x, z | Apples in scene |
| ---: | --- | --- | --- | ---: |
| 79 | Day | Burning fire | 38.5, 32.5 | 9 |
| 95 | Night | Embers and stocked shelter site | 39.5, 31.5 | 9 |
| 126 | Night | Completed shelter | 39.5, 31.5 | 11 |

The building swap alone gives small or mixed changes in 16 of 18
conditions on RTX and 15 on Iris. The complete swap costs more than the
original in 12 of 18 on RTX and 16 on Iris under the repeat rule. Its
largest paired increase is 0.304 ms on RTX (Island 95, DPR 1) and 0.825 ms
on Iris (Island 126, DPR 1.25).

**Isolate the scenery.** Adding the scenery to HQ-09 preserves the call
count at every pose and lowers the Mid submission by 70,737–72,821
triangles. The six Island cases each submit 11,372 fewer triangles and
each take longer. The paired increase is 0.172–0.244 ms on RTX and
0.531–0.852 ms on Iris. These measurements do not isolate how much comes
from geometry, texture access or shading. Check the material and fill
cost before putting more detail into the distance models.

The first ten windows submitted to the F runner repeated Watch options
because the schedule selected the wrong case family. I archived them as
`F-rtx/additional-watch-only.jsonl`, checked the case family against the
expected matrix and restarted F. None of those ten observations enter
the tables or totals.

### What the HQ-11 props add on top of the HQ-09 structures

Each row keeps the structures and changes only the scenery. The counts
give the whole Watch submission before and after that step. Negative
paired changes save GPU time. The full tables below use the original
scene as their reference for both candidates.

| Tick | DPR | Stop | Triangles | Calls | RTX ms | Iris ms |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 79 | 1 | Close | 269,051 → 255,417 | 80 → 80 | ≈ -0.002 | ≈ -0.002 |
| 79 | 1 | Mid | 349,262 → 278,525 | 123 → 123 | ↑ +0.086 | ↑ +0.266 |
| 79 | 1 | Island | 277,426 → 266,054 | 149 → 149 | ↑ +0.172 | ↑ +0.657 |
| 95 | 1 | Close | 274,612 → 261,017 | 84 → 84 | ↑ +0.130 | ? +0.087 |
| 95 | 1 | Mid | 357,418 → 284,597 | 123 → 123 | ? +0.124 | ↑ +0.318 |
| 95 | 1 | Island | 277,430 → 266,058 | 149 → 149 | ↑ +0.244 | ↑ +0.567 |
| 126 | 1 | Close | 279,296 → 265,701 | 72 → 72 | ? -0.113 | ? +0.109 |
| 126 | 1 | Mid | 352,082 → 279,261 | 113 → 113 | ↑ +0.235 | ? +0.281 |
| 126 | 1 | Island | 275,086 → 263,714 | 141 → 141 | ↑ +0.242 | ↑ +0.531 |
| 79 | 1.25 | Close | 269,051 → 255,417 | 80 → 80 | ↑ +0.234 | ? +0.068 |
| 79 | 1.25 | Mid | 349,262 → 278,525 | 123 → 123 | ≈ -0.036 | ↑ +0.656 |
| 79 | 1.25 | Island | 277,426 → 266,054 | 149 → 149 | ↑ +0.243 | ↑ +0.852 |
| 95 | 1.25 | Close | 274,612 → 261,017 | 84 → 84 | ↑ +0.128 | ↑ +0.258 |
| 95 | 1.25 | Mid | 357,418 → 284,597 | 123 → 123 | ↑ +0.301 | ↑ +0.497 |
| 95 | 1.25 | Island | 277,430 → 266,058 | 149 → 149 | ↑ +0.235 | ↑ +0.752 |
| 126 | 1.25 | Close | 279,296 → 265,701 | 72 → 72 | ? +0.108 | ? +0.312 |
| 126 | 1.25 | Mid | 352,082 → 279,261 | 113 → 113 | ↑ +0.185 | ↑ +0.353 |
| 126 | 1.25 | Island | 275,086 → 263,714 | 141 → 141 | ↑ +0.183 | ↑ +0.720 |

<details>
<summary>All Watch dressing measurements · 54 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**Close · Craft · 79 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 267,299 | 78 | 0.922 [0.851, 1.012] | 2.07 | 939.2 | — | 5.517 [5.419, 5.573] | 6.14 | 173.8 | — |
| HQ-09 | 269,051 | 80 | 1.056 [0.807, 1.153] | 2.39 | 838.7 | ? +0.175 | 5.614 [5.458, 5.856] | 6.25 | 171.0 | ? +0.081 |
| HQ-11 | 255,417 | 80 | 1.032 [0.939, 1.101] | 2.20 | 846.1 | ? +0.136 | 5.649 [5.498, 5.660] | 6.26 | 170.0 | ↑ +0.089 |

**Mid · Craft · 79 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 349,322 | 121 | 1.334 [1.019, 1.466] | 2.85 | 682.4 | — | 6.350 [6.154, 6.488] | 6.93 | 151.9 | — |
| HQ-09 | 349,262 | 123 | 1.287 [1.067, 1.356] | 2.79 | 695.9 | ≈ -0.027 | 6.167 [6.154, 6.363] | 6.82 | 156.1 | ≈ -0.032 |
| HQ-11 | 278,525 | 123 | 1.393 [1.304, 1.434] | 2.79 | 650.5 | ? +0.059 | 6.423 [6.206, 6.444] | 7.05 | 149.8 | ? +0.072 |

**Map · Craft · 79 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 277,598 | 147 | 1.357 [1.206, 1.433] | 1.96 | 666.6 | — | 5.500 [5.360, 5.645] | 5.98 | 174.5 | — |
| HQ-09 | 277,426 | 149 | 1.336 [1.264, 1.466] | 1.95 | 676.7 | ≈ -0.009 | 5.329 [5.315, 5.448] | 5.90 | 180.0 | ? -0.185 |
| HQ-11 | 266,054 | 149 | 1.543 [1.273, 1.639] | 2.09 | 590.6 | ? +0.199 | 5.986 [5.915, 6.230] | 6.55 | 160.9 | ↑ +0.555 |

**Close · Craft · 95 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 275,124 | 82 | 0.961 [0.791, 1.137] | 2.16 | 912.8 | — | 5.458 [5.368, 5.519] | 6.13 | 175.6 | — |
| HQ-09 | 274,612 | 84 | 0.988 [0.868, 1.136] | 2.08 | 876.6 | ≈ -0.001 | 5.523 [5.422, 5.865] | 6.18 | 173.9 | ↑ +0.061 |
| HQ-11 | 261,017 | 84 | 1.123 [1.074, 1.145] | 2.43 | 783.4 | ↑ +0.129 | 5.667 [5.509, 6.063] | 6.34 | 169.6 | ↑ +0.211 |

**Mid · Craft · 95 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 360,386 | 121 | 1.414 [1.229, 1.473] | 2.88 | 641.5 | — | 6.233 [5.976, 6.359] | 6.85 | 154.3 | — |
| HQ-09 | 357,418 | 123 | 1.330 [1.223, 1.411] | 2.86 | 678.9 | ≈ -0.004 | 6.274 [6.212, 6.551] | 6.86 | 153.9 | ≈ +0.008 |
| HQ-11 | 284,597 | 123 | 1.454 [1.212, 1.616] | 2.94 | 625.5 | ↑ +0.067 | 6.616 [6.312, 6.729] | 7.17 | 144.9 | ↑ +0.360 |

**Map · Craft · 95 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 278,390 | 147 | 1.348 [1.298, 1.447] | 1.97 | 672.2 | — | 5.353 [5.248, 5.493] | 5.95 | 179.3 | — |
| HQ-09 | 277,430 | 149 | 1.388 [1.340, 1.435] | 1.98 | 651.8 | ≈ +0.042 | 5.342 [5.009, 5.560] | 5.84 | 179.2 | ≈ -0.043 |
| HQ-11 | 266,058 | 149 | 1.652 [1.370, 1.775] | 2.15 | 556.3 | ↑ +0.304 | 5.901 [5.539, 6.223] | 6.41 | 163.0 | ↑ +0.564 |

**Close · Craft · 126 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 263,956 | 72 | 1.023 [0.986, 1.038] | 2.32 | 855.2 | — | 5.492 [5.386, 5.756] | 6.14 | 175.3 | — |
| HQ-09 | 279,296 | 72 | 1.112 [0.968, 1.175] | 2.42 | 800.5 | ? +0.118 | 5.714 [5.504, 5.848] | 6.31 | 167.3 | ↑ +0.118 |
| HQ-11 | 265,701 | 72 | 1.019 [0.907, 1.149] | 2.38 | 861.3 | ≈ +0.005 | 5.775 [5.692, 6.164] | 6.42 | 166.1 | ↑ +0.231 |

**Mid · Craft · 126 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 352,554 | 113 | 1.301 [1.267, 1.439] | 2.78 | 694.9 | — | 6.285 [5.976, 7.746] | 6.86 | 153.1 | — |
| HQ-09 | 352,082 | 113 | 1.170 [1.152, 1.379] | 2.68 | 759.9 | ? -0.114 | 6.289 [6.082, 9.079] | 6.87 | 153.4 | ↑ +0.105 |
| HQ-11 | 279,261 | 113 | 1.495 [1.327, 1.606] | 2.97 | 606.1 | ↑ +0.167 | 6.878 [6.363, 7.457] | 7.46 | 140.0 | ↑ +0.387 |

**Map · Craft · 126 · DPR 1**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 276,102 | 141 | 1.325 [1.299, 1.402] | 1.95 | 685.0 | — | 5.338 [4.885, 5.642] | 5.82 | 180.1 | — |
| HQ-09 | 275,086 | 141 | 1.363 [1.303, 1.414] | 1.97 | 660.9 | ≈ +0.012 | 5.355 [5.268, 5.622] | 5.90 | 179.1 | ≈ +0.049 |
| HQ-11 | 263,714 | 141 | 1.545 [1.334, 1.691] | 2.13 | 591.0 | ↑ +0.220 | 5.941 [5.498, 6.107] | 6.36 | 161.6 | ↑ +0.603 |

**Close · Craft · 79 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 267,299 | 78 | 1.350 [1.240, 1.623] | 3.42 | 663.5 | — | 7.956 [7.753, 8.084] | 8.76 | 122.2 | — |
| HQ-09 | 269,051 | 80 | 1.281 [1.259, 1.498] | 2.93 | 695.8 | ↓ -0.069 | 7.924 [7.766, 8.082] | 8.80 | 122.6 | ? +0.051 |
| HQ-11 | 255,417 | 80 | 1.590 [1.422, 1.767] | 3.47 | 570.0 | ↑ +0.144 | 8.013 [7.931, 8.099] | 8.84 | 121.1 | ? +0.057 |

**Mid · Craft · 79 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 349,322 | 121 | 1.831 [1.562, 1.894] | 3.92 | 503.4 | — | 8.626 [8.439, 8.727] | 9.45 | 112.5 | — |
| HQ-09 | 349,262 | 123 | 1.903 [1.839, 1.974] | 3.95 | 485.1 | ? +0.123 | 8.583 [8.512, 8.877] | 9.42 | 113.4 | ≈ -0.044 |
| HQ-11 | 278,525 | 123 | 1.938 [1.734, 2.055] | 3.98 | 478.6 | ? +0.107 | 9.168 [8.989, 9.601] | 10.06 | 106.0 | ↑ +0.590 |

**Map · Craft · 79 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 277,598 | 147 | 1.892 [1.602, 2.054] | 2.63 | 486.9 | — | 6.871 [6.270, 7.254] | 7.65 | 140.7 | — |
| HQ-09 | 277,426 | 149 | 1.788 [1.726, 1.929] | 2.63 | 516.4 | ? -0.054 | 6.753 [6.253, 7.145] | 7.41 | 143.0 | ≈ -0.044 |
| HQ-11 | 266,054 | 149 | 2.034 [1.971, 2.114] | 2.76 | 458.0 | ↑ +0.166 | 7.617 [7.092, 7.935] | 8.18 | 127.3 | ↑ +0.808 |

**Close · Craft · 95 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 275,124 | 82 | 1.373 [1.048, 1.530] | 3.27 | 655.7 | — | 7.851 [7.731, 7.998] | 8.75 | 123.9 | — |
| HQ-09 | 274,612 | 84 | 1.555 [1.106, 1.694] | 3.36 | 583.1 | ↑ +0.217 | 7.939 [7.774, 8.260] | 8.82 | 122.1 | ? +0.063 |
| HQ-11 | 261,017 | 84 | 1.683 [1.294, 1.807] | 3.54 | 540.2 | ↑ +0.246 | 8.197 [7.997, 8.433] | 9.04 | 118.6 | ↑ +0.334 |

**Mid · Craft · 95 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 360,386 | 121 | 1.870 [1.720, 1.893] | 3.96 | 497.3 | — | 8.733 [8.625, 9.094] | 9.57 | 111.4 | — |
| HQ-09 | 357,418 | 123 | 1.858 [1.747, 1.925] | 3.93 | 495.6 | ≈ -0.003 | 8.640 [8.560, 8.811] | 9.48 | 112.6 | ? -0.102 |
| HQ-11 | 284,597 | 123 | 2.120 [2.011, 2.245] | 4.08 | 439.3 | ↑ +0.299 | 9.194 [9.116, 9.366] | 10.04 | 105.8 | ↑ +0.474 |

**Map · Craft · 95 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 278,390 | 147 | 1.789 [1.612, 2.040] | 2.65 | 516.0 | — | 6.857 [6.816, 7.154] | 7.61 | 141.1 | — |
| HQ-09 | 277,430 | 149 | 1.841 [1.713, 1.978] | 2.64 | 499.7 | ? +0.086 | 6.857 [6.806, 7.149] | 7.59 | 140.8 | ≈ +0.041 |
| HQ-11 | 266,058 | 149 | 2.085 [1.893, 2.190] | 2.81 | 444.8 | ↑ +0.281 | 7.615 [7.609, 7.740] | 8.20 | 127.1 | ↑ +0.789 |

**Close · Craft · 126 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 263,956 | 72 | 1.482 [1.391, 1.594] | 3.30 | 617.3 | — | 7.949 [7.785, 8.068] | 8.80 | 122.6 | — |
| HQ-09 | 279,296 | 72 | 1.545 [1.305, 1.608] | 3.39 | 591.4 | ≈ +0.039 | 8.090 [7.963, 8.387] | 8.92 | 119.4 | ? +0.169 |
| HQ-11 | 265,701 | 72 | 1.515 [1.329, 1.716] | 3.14 | 599.3 | ≈ +0.042 | 8.324 [8.243, 8.498] | 9.07 | 116.7 | ↑ +0.451 |

**Mid · Craft · 126 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 352,554 | 113 | 1.903 [1.862, 1.941] | 3.95 | 485.0 | — | 8.774 [8.583, 8.988] | 9.57 | 110.4 | — |
| HQ-09 | 352,082 | 113 | 1.943 [1.505, 2.081] | 3.99 | 478.5 | ? +0.061 | 8.884 [8.635, 8.997] | 9.74 | 109.3 | ? +0.109 |
| HQ-11 | 279,261 | 113 | 2.052 [1.983, 2.204] | 4.06 | 452.6 | ↑ +0.170 | 9.152 [9.108, 9.351] | 9.95 | 106.2 | ↑ +0.371 |

**Map · Craft · 126 · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 276,102 | 141 | 1.912 [1.755, 2.076] | 2.65 | 484.8 | — | 6.776 [6.230, 6.861] | 7.56 | 142.2 | — |
| HQ-09 | 275,086 | 141 | 1.902 [1.674, 2.106] | 2.65 | 486.5 | ≈ -0.017 | 6.881 [6.253, 7.127] | 7.60 | 140.7 | ? +0.063 |
| HQ-11 | 263,714 | 141 | 2.040 [1.857, 2.391] | 2.78 | 455.4 | ↑ +0.147 | 7.601 [7.011, 7.830] | 8.17 | 127.2 | ↑ +0.825 |

</details>

## H · Cost of adding a building

Use the [kit studio](../../../frontend/specimens/quality/hq05/street.ts)
at DPR 1.25 and hold the lighting, camera, shadows, floor and Ella fixed.
Each block contains 17 different assets and an empty reference. It covers
the 12 houses and the beacon in the geometry screen, the built
shelter, pier, fruit tree and handcart. Place one Close, twelve Mid or
48 Map copies of one model at a time, using its own part instances. Each
group must contribute exactly twice its exported triangle count across
the colour and shadow passes. Seed 424.

The A grids use separate copies. H measures the part batching intended
for the kit. Both use a wide camera. A foreground building covering half
the screen may cost more to shade. In that case measure the occupied board
again before releasing it.

The barn has the highest additional Close cost on both devices. One
foreground model on this grid adds a paired 0.149 ms on RTX and 0.490 ms
on Iris. With twelve copies at Mid the barn adds 0.540 ms and 1.509 ms
**for the group**. This is enough to measure while the normalized RTX
difference of 0.045 ms per copy is below the single-window threshold.

The outer Chrome window changed size during the 75th RTX window.
I rejected the in-flight result and resumed at the same case after a
fresh quiet interval and the six conditioning windows. The visible canvas,
adapter, render dimensions, display and DPR matched the first session.
The two prior results in that Mid block and the resumed results share
a pass but straddle this restart. The remaining four passes are complete
without a restart.

Iris had the largest concurrent desktop activity in H. All 270 window
readings for the busiest engine outside the test processes match the
**other adapter's** peak to 0.01 percentage point. Its median was 26.98%
while Iris rendered. The preflight just before H on Iris measured peaks
of 1.036% on Iris and 1.863% on RTX. Do not read these lot costs as
single-display measurements.

### Marginal cost of an instanced lot

Subtract the matched empty study for each pass, then divide by the
number of copies. Values below are paired median milliseconds per
additional lot. Each mark tests the **entire group** before division.
A very small per-lot number can still be a repeatable group effect.
The full window ranges are in the expandable ledger.

| Asset | RTX Close × 1 | Iris Close × 1 | RTX Mid ÷ 12 | Iris Mid ÷ 12 | RTX Map ÷ 48 | Iris Map ÷ 48 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `shore_cottage` | ↑ +0.1085 | ↑ +0.4144 | ↑ +0.0295 | ↑ +0.0920 | ↑ +0.0068 | ↑ +0.0238 |
| `harbour_beacon` | ≈ +0.0299 | ↑ +0.1179 | ↑ +0.0169 | ↑ +0.0535 | ↑ +0.0035 | ↑ +0.0110 |
| `house_inn` | ↑ +0.1103 | ↑ +0.4475 | ↑ +0.0404 | ↑ +0.1209 | ↑ +0.0091 | ↑ +0.0255 |
| `house_mill` | ↑ +0.0745 | ↑ +0.3121 | ↑ +0.0319 | ↑ +0.1037 | ↑ +0.0069 | ↑ +0.0195 |
| `house_market_hall` | ? +0.0776 | ↑ +0.1478 | ↑ +0.0212 | ↑ +0.0660 | ↑ +0.0049 | ↑ +0.0148 |
| `rear_cottage` | ↑ +0.0836 | ↑ +0.3039 | ↑ +0.0246 | ↑ +0.0735 | ↑ +0.0060 | ↑ +0.0209 |
| `house_smithy` | ↑ +0.0976 | ↑ +0.3088 | ↑ +0.0249 | ↑ +0.0754 | ↑ +0.0044 | ↑ +0.0185 |
| `house_carpenter` | ? +0.0651 | ↑ +0.2841 | ↑ +0.0266 | ↑ +0.0754 | ↑ +0.0055 | ↑ +0.0193 |
| `house_barn` | ↑ +0.1494 | ↑ +0.4903 | ↑ +0.0450 | ↑ +0.1257 | ↑ +0.0077 | ↑ +0.0261 |
| `house_shop` | ↑ +0.0624 | ↑ +0.1973 | ↑ +0.0224 | ↑ +0.0635 | ↑ +0.0037 | ↑ +0.0148 |
| `house_cottage` | ↑ +0.1251 | ↑ +0.3434 | ↑ +0.0259 | ↑ +0.0729 | ↑ +0.0051 | ↑ +0.0192 |
| `house_townhouse` | ↑ +0.1262 | ↑ +0.4441 | ↑ +0.0343 | ↑ +0.1219 | ↑ +0.0068 | ↑ +0.0215 |
| `house_workshop` | ↑ +0.1225 | ↑ +0.4162 | ↑ +0.0410 | ↑ +0.1150 | ↑ +0.0085 | ↑ +0.0254 |
| `structure_shelter_built` | ≈ +0.0434 | ↑ +0.0939 | ? +0.0066 | ↑ +0.0183 | ? +0.0013 | ↑ +0.0051 |
| `quay_pier` | ≈ +0.0332 | ? +0.0634 | ? +0.0051 | ↑ +0.0117 | ≈ +0.0007 | ↑ +0.0044 |
| `tree_fruit` | ≈ -0.0173 | ≈ -0.0216 | ≈ +0.0028 | ≈ +0.0011 | ≈ +0.0009 | ↑ +0.0037 |
| `handcart` | ≈ +0.0179 | ≈ -0.0195 | ≈ +0.0030 | ? +0.0097 | ≈ +0.0008 | ↑ +0.0036 |

<details>
<summary>All individual lot measurements · 54 conditions on each adapter</summary>

Times are in milliseconds. Each GPU has the median [minimum, maximum] of the
window means, median within-window p95, median completed frames/s and paired
change from the reference. The first two counters give the
combined colour and shadow workload. Island uses Map geometry.

**1× · Close · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor + Ella | 27,370 | 5 | 0.382 [0.373, 0.457] | 0.71 | 2045.2 | — | 1.807 [1.725, 1.821] | 2.61 | 508.6 | — |
| shore_cottage | 131,714 | 9 | 0.493 [0.480, 0.582] | 0.95 | 1645.1 | ↑ +0.108 | 2.169 [2.156, 2.255] | 3.56 | 429.4 | ↑ +0.414 |
| harbour_beacon | 66,642 | 11 | 0.429 [0.394, 0.474] | 0.81 | 1895.9 | ≈ +0.030 | 1.920 [1.906, 2.042] | 3.26 | 478.7 | ↑ +0.118 |
| house_inn | 122,130 | 11 | 0.514 [0.486, 0.546] | 0.94 | 1597.1 | ↑ +0.110 | 2.185 [2.139, 2.270] | 3.53 | 426.4 | ↑ +0.448 |
| house_mill | 100,954 | 11 | 0.475 [0.445, 0.511] | 0.90 | 1709.0 | ↑ +0.075 | 2.115 [2.065, 2.138] | 3.45 | 438.6 | ↑ +0.312 |
| house_market_hall | 75,482 | 9 | 0.456 [0.415, 0.503] | 0.84 | 1780.6 | ? +0.078 | 1.953 [1.931, 2.114] | 3.32 | 475.0 | ↑ +0.148 |
| rear_cottage | 92,742 | 11 | 0.472 [0.446, 0.520] | 0.88 | 1714.6 | ↑ +0.084 | 2.054 [2.028, 2.240] | 3.36 | 450.1 | ↑ +0.304 |
| house_smithy | 93,402 | 11 | 0.505 [0.479, 0.510] | 0.89 | 1619.3 | ↑ +0.098 | 2.043 [2.033, 2.196] | 3.39 | 453.7 | ↑ +0.309 |
| house_carpenter | 77,834 | 11 | 0.448 [0.420, 0.507] | 0.87 | 1811.1 | ? +0.065 | 2.037 [1.989, 2.100] | 3.35 | 453.9 | ↑ +0.284 |
| house_barn | 126,634 | 9 | 0.579 [0.459, 0.623] | 1.00 | 1452.8 | ↑ +0.149 | 2.231 [2.210, 2.405] | 3.57 | 417.6 | ↑ +0.490 |
| house_shop | 67,074 | 11 | 0.435 [0.417, 0.491] | 0.83 | 1840.8 | ↑ +0.062 | 1.992 [1.922, 2.024] | 3.29 | 464.9 | ↑ +0.197 |
| house_cottage | 99,986 | 11 | 0.523 [0.490, 0.539] | 0.92 | 1589.7 | ↑ +0.125 | 2.113 [2.077, 2.197] | 3.43 | 438.7 | ↑ +0.343 |
| house_townhouse | 127,066 | 11 | 0.548 [0.489, 0.563] | 0.95 | 1513.0 | ↑ +0.126 | 2.197 [2.136, 2.341] | 3.55 | 423.6 | ↑ +0.444 |
| house_workshop | 117,490 | 11 | 0.542 [0.472, 0.564] | 0.98 | 1532.4 | ↑ +0.123 | 2.183 [2.169, 2.287] | 3.52 | 425.9 | ↑ +0.416 |
| structure_shelter_built | 53,026 | 7 | 0.431 [0.414, 0.457] | 0.81 | 1851.7 | ≈ +0.043 | 1.900 [1.854, 1.995] | 3.34 | 488.3 | ↑ +0.094 |
| quay_pier | 42,162 | 9 | 0.419 [0.409, 0.453] | 0.78 | 1893.7 | ≈ +0.033 | 1.842 [1.816, 1.949] | 3.20 | 497.4 | ? +0.063 |
| tree_fruit | 30,162 | 7 | 0.392 [0.364, 0.429] | 0.71 | 2016.3 | ≈ -0.017 | 1.785 [1.763, 1.928] | 3.17 | 516.2 | ≈ -0.022 |
| handcart | 35,666 | 9 | 0.406 [0.384, 0.460] | 0.75 | 1949.3 | ≈ +0.018 | 1.787 [1.784, 1.792] | 3.14 | 512.7 | ≈ -0.020 |

**12× · Mid · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor + Ella | 27,370 | 5 | 0.394 [0.384, 0.412] | 0.71 | 1992.9 | — | 1.806 [1.720, 1.898] | 2.60 | 508.8 | — |
| shore_cottage | 203,482 | 9 | 0.739 [0.677, 0.800] | 1.12 | 1177.4 | ↑ +0.354 | 2.859 [2.739, 2.936] | 4.16 | 330.7 | ↑ +1.103 |
| harbour_beacon | 142,186 | 11 | 0.588 [0.551, 0.638] | 0.94 | 1419.3 | ↑ +0.203 | 2.391 [2.371, 2.563] | 3.88 | 392.4 | ↑ +0.642 |
| house_inn | 214,426 | 11 | 0.879 [0.765, 0.934] | 1.40 | 1008.8 | ↑ +0.485 | 3.246 [3.230, 3.257] | 4.59 | 292.9 | ↑ +1.451 |
| house_mill | 176,842 | 11 | 0.768 [0.699, 0.854] | 1.23 | 1129.7 | ↑ +0.383 | 2.965 [2.909, 3.195] | 4.29 | 319.8 | ↑ +1.245 |
| house_market_hall | 155,338 | 9 | 0.640 [0.556, 0.664] | 1.03 | 1328.0 | ↑ +0.254 | 2.637 [2.512, 2.669] | 3.93 | 357.4 | ↑ +0.792 |
| rear_cottage | 145,498 | 11 | 0.680 [0.580, 0.721] | 1.05 | 1259.6 | ↑ +0.295 | 2.677 [2.649, 2.849] | 4.13 | 351.9 | ↑ +0.881 |
| house_smithy | 136,954 | 11 | 0.693 [0.597, 0.710] | 1.04 | 1240.5 | ↑ +0.299 | 2.646 [2.631, 2.763] | 4.03 | 356.3 | ↑ +0.905 |
| house_carpenter | 130,090 | 11 | 0.714 [0.607, 0.762] | 1.07 | 1213.9 | ↑ +0.320 | 2.704 [2.655, 2.777] | 4.08 | 350.0 | ↑ +0.904 |
| house_barn | 195,562 | 9 | 0.930 [0.805, 0.983] | 1.22 | 956.1 | ↑ +0.540 | 3.268 [3.252, 3.406] | 4.65 | 292.6 | ↑ +1.509 |
| house_shop | 137,194 | 11 | 0.669 [0.546, 0.689] | 1.02 | 1277.1 | ↑ +0.269 | 2.568 [2.532, 2.576] | 3.91 | 365.4 | ↑ +0.762 |
| house_cottage | 146,698 | 11 | 0.704 [0.616, 0.737] | 1.08 | 1228.7 | ↑ +0.310 | 2.706 [2.681, 2.935] | 4.05 | 349.1 | ↑ +0.875 |
| house_townhouse | 187,546 | 11 | 0.811 [0.726, 0.857] | 1.30 | 1065.3 | ↑ +0.411 | 3.269 [3.014, 3.337] | 4.54 | 292.2 | ↑ +1.463 |
| house_workshop | 184,138 | 11 | 0.876 [0.664, 0.952] | 1.36 | 1011.9 | ↑ +0.492 | 3.100 [3.081, 3.283] | 4.54 | 305.4 | ↑ +1.380 |
| structure_shelter_built | 77,386 | 7 | 0.467 [0.407, 0.508] | 0.84 | 1740.7 | ? +0.079 | 1.997 [1.985, 2.025] | 3.38 | 463.8 | ↑ +0.219 |
| quay_pier | 54,538 | 9 | 0.446 [0.428, 0.487] | 0.80 | 1800.7 | ? +0.061 | 1.927 [1.900, 2.038] | 3.37 | 479.6 | ↑ +0.140 |
| tree_fruit | 34,282 | 7 | 0.419 [0.367, 0.453] | 0.75 | 1895.1 | ≈ +0.034 | 1.828 [1.818, 1.909] | 3.28 | 504.6 | ≈ +0.013 |
| handcart | 48,490 | 9 | 0.432 [0.422, 0.446] | 0.78 | 1843.7 | ≈ +0.036 | 1.897 [1.856, 1.991] | 3.24 | 488.1 | ? +0.117 |

**48× · Map · DPR 1.25**

| Case | Triangles | Calls | RTX ms | p95 | fps | Δ | Iris ms | p95 | fps | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Floor + Ella | 27,370 | 5 | 0.393 [0.346, 0.449] | 0.71 | 2004.8 | — | 1.731 [1.685, 1.776] | 2.53 | 526.4 | — |
| shore_cottage | 83,434 | 9 | 0.706 [0.529, 0.770] | 1.09 | 1222.1 | ↑ +0.329 | 2.874 [2.787, 2.987] | 4.17 | 328.7 | ↑ +1.143 |
| harbour_beacon | 71,530 | 9 | 0.546 [0.447, 0.611] | 0.88 | 1515.8 | ↑ +0.169 | 2.256 [2.190, 2.291] | 3.59 | 413.1 | ↑ +0.529 |
| house_inn | 83,434 | 9 | 0.844 [0.603, 0.852] | 1.37 | 1042.7 | ↑ +0.436 | 2.956 [2.803, 3.171] | 4.35 | 320.6 | ↑ +1.225 |
| house_mill | 64,234 | 9 | 0.711 [0.592, 0.745] | 1.10 | 1218.1 | ↑ +0.330 | 2.674 [2.662, 2.720] | 4.06 | 353.9 | ↑ +0.936 |
| house_market_hall | 66,538 | 9 | 0.649 [0.571, 0.747] | 1.00 | 1312.3 | ↑ +0.234 | 2.439 [2.422, 2.525] | 3.86 | 383.5 | ↑ +0.711 |
| rear_cottage | 59,242 | 9 | 0.696 [0.515, 0.736] | 0.99 | 1233.2 | ↑ +0.287 | 2.751 [2.567, 2.758] | 3.99 | 343.5 | ↑ +1.003 |
| house_smithy | 55,786 | 9 | 0.624 [0.545, 0.719] | 0.71 | 1362.7 | ↑ +0.209 | 2.617 [2.574, 2.824] | 3.99 | 360.2 | ↑ +0.886 |
| house_carpenter | 52,330 | 9 | 0.681 [0.555, 0.724] | 1.03 | 1257.7 | ↑ +0.266 | 2.658 [2.574, 2.857] | 3.87 | 355.3 | ↑ +0.927 |
| house_barn | 47,722 | 7 | 0.786 [0.612, 0.825] | 1.06 | 1113.9 | ↑ +0.371 | 2.981 [2.933, 3.251] | 4.42 | 320.0 | ↑ +1.254 |
| house_shop | 73,066 | 9 | 0.587 [0.520, 0.682] | 0.91 | 1434.6 | ↑ +0.178 | 2.439 [2.422, 2.593] | 3.82 | 385.1 | ↑ +0.713 |
| house_cottage | 60,394 | 9 | 0.624 [0.550, 0.709] | 0.96 | 1368.6 | ↑ +0.247 | 2.670 [2.558, 2.810] | 3.96 | 352.0 | ↑ +0.921 |
| house_townhouse | 78,826 | 9 | 0.739 [0.636, 0.764] | 1.04 | 1172.0 | ↑ +0.325 | 2.782 [2.758, 3.780] | 4.13 | 341.1 | ↑ +1.034 |
| house_workshop | 60,394 | 9 | 0.821 [0.584, 0.837] | 1.24 | 1074.2 | ↑ +0.406 | 2.967 [2.775, 3.016] | 4.35 | 318.5 | ↑ +1.219 |
| structure_shelter_built | 45,610 | 7 | 0.474 [0.384, 0.480] | 0.80 | 1698.2 | ? +0.061 | 1.986 [1.913, 2.127] | 3.36 | 468.2 | ↑ +0.245 |
| quay_pier | 41,386 | 7 | 0.416 [0.380, 0.468] | 0.79 | 1907.4 | ≈ +0.035 | 1.951 [1.870, 2.017] | 3.36 | 473.9 | ↑ +0.212 |
| tree_fruit | 45,802 | 7 | 0.437 [0.382, 0.502] | 0.78 | 1840.3 | ≈ +0.043 | 1.920 [1.864, 2.012] | 3.35 | 482.2 | ↑ +0.178 |
| handcart | 46,570 | 9 | 0.435 [0.386, 0.464] | 0.78 | 1828.0 | ≈ +0.040 | 1.907 [1.901, 2.579] | 3.33 | 484.7 | ↑ +0.175 |

</details>

## P · End-to-end Island playback

Run the [production-build check](../../../frontend/tests/capture-showcase.py)
with its [viewer actions](../../../frontend/tests/capture-watch.py), at
1600 × 1000 CSS pixels, DPR 1, Island, normal motion and 16 recorded
ticks/s. Serve the locked build on loopback. Load a fresh example for each
sample, reset to the first tick and use the unmodified `SAMPLE` for 6,000 ms.
Select the same two adapters in headed Chrome and remove both uncapped
flags. Use a new idle check before each adapter. Seed 431 shuffles the two
replays and then the four URL combinations independently in each pass.

This measures the frames the app renders under normal presentation pacing,
including its usual shadow caching. The frame counts, refresh estimate and
tick trace are independent of the hardware-query windows. Scope is limited
to these two recordings with the shipping art. Sampled playback cannot
certify the full replay suite or future replacement assets.

**All 80 samples cleared the playback targets.** Each showed every
tick from 0 through 96 in order. At default quality with separate draws,
Iris delivered median rates of **144.3 fps** in Showcase and **139.6 fps**
in Craft. Across all options it ranged from 131.8 to 149.8 fps. On RTX
the range was 162.7–165.0 fps, near display refresh. Equal frame rates
at that ceiling cannot establish equal rendering costs. Peak submissions
were 264,346 in Showcase and 281,498 in Craft across all four combinations.

The stage inside the app occupied 1600 × 924 pixels on each adapter.
FPS is the median [minimum, maximum] of five six-second samples.
The triangle and call columns give peaks over the five samples.
The last two columns count windows meeting both throughput and triangle
targets, then windows with every observed tick in order.

| Replay | Option | Adapter | FPS | Peak triangles | Peak calls | ≥60 fps and ≤400k | In order |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Showcase | Default | RTX | 165.0 [165.0, 165.0] | 264,346 | 101 | 5/5 | 5/5 |
| Showcase | Default | Iris | 144.3 [137.0, 149.6] | 264,346 | 101 | 5/5 | 5/5 |
| Showcase | Instances | RTX | 165.0 [163.7, 165.0] | 264,346 | 81 | 5/5 | 5/5 |
| Showcase | Instances | Iris | 143.5 [139.0, 149.8] | 264,346 | 81 | 5/5 | 5/5 |
| Showcase | High | RTX | 165.0 [165.0, 165.0] | 264,346 | 101 | 5/5 | 5/5 |
| Showcase | High | Iris | 144.1 [131.8, 148.7] | 264,346 | 101 | 5/5 | 5/5 |
| Showcase | Both | RTX | 165.0 [165.0, 165.0] | 264,346 | 81 | 5/5 | 5/5 |
| Showcase | Both | Iris | 145.8 [142.0, 148.7] | 264,346 | 81 | 5/5 | 5/5 |
| Craft | Default | RTX | 165.0 [162.8, 165.0] | 281,498 | 157 | 5/5 | 5/5 |
| Craft | Default | Iris | 139.6 [137.5, 147.7] | 281,498 | 157 | 5/5 | 5/5 |
| Craft | Instances | RTX | 165.0 [164.8, 165.0] | 281,498 | 111 | 5/5 | 5/5 |
| Craft | Instances | Iris | 136.1 [131.9, 147.6] | 281,498 | 111 | 5/5 | 5/5 |
| Craft | High | RTX | 165.0 [164.8, 165.0] | 281,498 | 157 | 5/5 | 5/5 |
| Craft | High | Iris | 139.9 [136.7, 146.0] | 281,498 | 157 | 5/5 | 5/5 |
| Craft | Both | RTX | 165.0 [162.7, 165.0] | 281,498 | 111 | 5/5 | 5/5 |
| Craft | Both | Iris | 139.4 [137.2, 143.9] | 281,498 | 111 | 5/5 | 5/5 |

| Adapter | Quiet time (SGT) | s | Iris | RTX | NV | Windows | Paused refresh Hz |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| RTX | 12:37:05.705–12:37:35.770 | 30.065 | 0.961% | 0.930% | 3% | 40 | 163.9 [163.9, 163.9] |
| Iris | 12:30:17.004–12:30:47.063 | 30.059 | 0.387% | 0.503% | 0% | 40 | 163.9 [163.9, 166.7] |

<details>
<summary>Playback SHA-256 and observed tick spans</summary>

| File | SHA-256 |
| --- | --- |
| `frontend/public/examples/showcase-day1.json` | `eb322c7b3afb5d556497f373d845efbde84572b709695784931d536cd59a8f62` |
| `frontend/public/examples/craft-scripted.json` | `f9a27bb915bb68719455cdc905bcdc8953edfed3e2a3af54000305eb1ef5af1b` |
| `P-rtx/measurements.jsonl` | `578aa5ab6798fef3197cbeb3b484113da315ff56c86eaa38ca0f860bcad93922` |
| `P-iris/measurements.jsonl` | `b53be7d297e396f357de0be8d1dbf0efc5140916282ef2101c42635479c323cb` |

Tick spans give the first and last ticks seen in order of the five
shuffled passes. A star marks a sample with a gap in the observed ticks.

| Adapter | Replay | Option | Tick spans |
| --- | --- | --- | --- |
| RTX | Craft | batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Craft | default | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Craft | high | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Craft | high+batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Showcase | batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Showcase | default | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Showcase | high | 0–96, 0–96, 0–96, 0–96, 0–96 |
| RTX | Showcase | high+batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Craft | batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Craft | default | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Craft | high | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Craft | high+batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Showcase | batch | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Showcase | default | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Showcase | high | 0–96, 0–96, 0–96, 0–96, 0–96 |
| Iris | Showcase | high+batch | 0–96, 0–96, 0–96, 0–96, 0–96 |

</details>

## Recommended budgets

### Scene time on this laptop

Use **60 fps** to derive a 16.67 ms frame period. The formal rate
requirement applies to Island on integrated graphics at DPR 1 during
playback. I use the same rate for engineering estimates on both adapters
and at all stops. The following extra margin is a proposal for rollout.

1. Reserve one quarter of the frame (4.17 ms) for motion, UI, browser
   scheduling and changes in load. This leaves 12.50 ms.
2. For each E and F window compute `1000 / completed fps − GPU ms`.
   This is the observed gap between wall and query time per frame.
   The browser and GPU can overlap. This gap includes the rig's waits
   and cannot isolate CPU time.
3. Take the median gap in each of the 102 conditions per adapter.
   Reserve the nearest-rank 95th percentile of those 102 values.
   Round the remaining GPU allowance **down** to 0.1 ms.
   Apply it to the median window mean, with fresh shadows. Track the
   within-window 95th percentile as a warning for uneven frame delivery.

| Adapter | 95th percentile gap | Proposed GPU cap |
| --- | ---: | ---: |
| RTX | 0.159 ms | **12.3 ms** |
| Iris | 0.263 ms | **12.2 ms** |

| Adapter | Study | DPR | Slowest case by median | Median ms | Peak p95 of any case¹ | Medians over | p95 over |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| RTX | E | 1 | Craft 126 · Both · Mid | 1.316 | 3.498 | 0/24 | 0/24 |
| RTX | E | 1.25 | Craft 126 · Both · Mid | 1.849 | 4.819 | 0/24 | 0/24 |
| RTX | F | 1 | Craft 95 · HQ-11 · Island | 1.652 | 2.969 | 0/27 | 0/27 |
| RTX | F | 1.25 | Craft 95 · HQ-11 · Mid | 2.120 | 4.080 | 0/27 | 0/27 |
| Iris | E | 1 | Craft 126 · Both · Mid | 7.455 | 8.201 | 0/24 | 0/24 |
| Iris | E | 1.25 | Craft 126 · High · Mid | 10.666 | 11.781 | 0/24 | 0/24 |
| Iris | F | 1 | Craft 126 · HQ-11 · Mid | 6.878 | 7.464 | 0/27 | 0/27 |
| Iris | F | 1.25 | Craft 95 · HQ-11 · Mid | 9.194 | 10.063 | 0/27 | 0/27 |

¹ For each condition take the median of the five within-window p95 values.
The highest such median in the row can come from a different pose or
option than the highest window mean. The last two columns give counts of
conditions over the proposed limit.

**Native cameras.** Every E and F variant satisfies both time screens
and the count limit at the measured poses. The tightest time case is
High on Iris in Craft Mid at DPR 1.25. Its 11.781 ms p95 leaves only
0.419 ms under the proposal. Adding the proposed art to High is an
untested combination. Test both together before offering a preset.

**Development boards.** In D the full HQ-11 village and town street at
Close exceed both time budgets. The HQ-07 and HQ-11 Cove, HQ-07 and
HQ-09 village and HQ-09 town street also exceed the Iris time budget
at Close. Every one of these views exceeds the geometry limit as well.
The selective Cove and every native Mid and Map board in D fit.
The exceptions table includes the additional stress cases.

### Per-building time for additions

At each stop reserve the most expensive standard-quality E or F median
at DPR 1.25, including the instancing trials. Divide the remaining GPU
time by 1, 12 or 48 extra lots as in H. Round the allowance down to
0.0001 ms for display. The last two columns use the largest paired median
per copy observed in H. All times are milliseconds.

This estimates room in a **particular scene**, with a fixed number of
new fully visible buildings. Treat each allowance as a ceiling. Apply the
geometry constraint below independently. At High or for an unusually
busy view, subtract the actual scene price before dividing. For replacements
credit only work the outgoing model actually removes. A group saving in
a microbenchmark cannot finance a view without a replay check.

| Adapter | Stop | Existing peak | Extra lots | Time per extra lot | Highest marginal time | Highest-cost sample |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| RTX | Close | 1.683 | 1 | 10.6170 | 0.1494 | `house_barn` |
| RTX | Mid | 2.120 | 12 | 0.8483 | 0.0450 | `house_barn` |
| RTX | Island | 2.085 | 48 | 0.2128 | 0.0091 | `house_inn` |
| Iris | Close | 8.324 | 1 | 3.8757 | 0.4903 | `house_barn` |
| Iris | Mid | 9.194 | 12 | 0.2504 | 0.1257 | `house_barn` |
| Iris | Island | 7.617 | 48 | 0.0954 | 0.0261 | `house_barn` |

All 17 tested lots fit the proposed time allowances in H at each stop.
The barn is the most expensive Mid addition on both devices. The RTX
Map leader is the inn. On Iris the barn also costs the most at Map.
The 12-copy Mid geometry screen below is stricter for the heavy houses.
No measurement in H establishes that an untested asset will fit a
particular view. Use B and C to see the combined extremes.

### Geometry allowance for additions

[Frontend design §3.3](../../spec/frontend-design-v0.2.md) sets the same
400,000-submitted-triangle limit on both devices, including shadow refreshes
at every stop. More GPU throughput buys no exemption. These are **admission
estimates**, derived for this rollout. They do not change the spec.

Use the largest [HQ-11](HQ-11-report.md) native count observed at each stop,
including the 32 Mid survey panels. Assume a new building is fully visible
and casts its own geometry once. Divide the remaining submitted triangles
by two and by the assumed number of *additional* lots. Round down.
The rows are separate scenarios. Do not spend the same headroom twice.

| Geometry | Observed starting peak | Remaining submissions | Added lots | Model triangles available per added lot |
| --- | ---: | ---: | ---: | ---: |
| Close | 270,260 | 129,740 | 1 | 64,870 |
| Mid | 304,638 | 95,362 | 12 | 3,973 |
| Map | 274,522 | 125,478 | 48 | 1,307 |

All 89 lots fit the one-addition Close and 48-addition Map scenarios. For
the earlier studies, HQ-01A (153,432) and HQ-01B (65,742) exceed the Close
allowance. HQ-01A/B/C and HQ-04 all exceed the 12-addition Mid allowance.
All four studies fit the Map allowance. The original Mid cottage is 1,622.

[![Mid geometry and hardware costs for 17 lots](evidence/HQ-08/mid-allowance.webp)](evidence/HQ-08/mid-allowance.webp)

The following **13 new Mid models** exceed 3,973. The right column is the
maximum number of extra identical Mid copies in this particular view
before considering time, other additions or culling. All other kit entries
pass this geometric screen. Inspect the real scene before admitting any lot.

| Asset | Mid model triangles | Copies fitting the 95,362 spare submissions |
| --- | ---: | ---: |
| `house_inn` | 7,794 | 6 |
| `shore_cottage` | 7,338 | 6 |
| `house_barn` | 7,008 | 6 |
| `house_townhouse` | 6,674 | 7 |
| `house_workshop` | 6,532 | 7 |
| `house_mill` | 6,228 | 7 |
| `house_market_hall` | 5,332 | 8 |
| `house_cottage` | 4,972 | 9 |
| `rear_cottage` | 4,922 | 9 |
| `harbour_beacon` | 4,784 | 9 |
| `house_shop` | 4,576 | 10 |
| `house_smithy` | 4,566 | 10 |
| `house_carpenter` | 4,280 | 11 |

For a **replacement** subtract the outgoing geometry in each pass. Promoting
Cockle from Mid to Close adds 2 × (52,172 − 7,338) = 89,668 submissions
if fully drawn in both. A view starting at 304,638 could reach 394,306.
The 362,474-triangle village cannot absorb the same increase. For scatter,
charge the visible stop and the actual Map-only casters separately.

In D, every all-Close development board except the original town street
exceeds 400,000. Every Mid, Map and selective Close case fits. In C a
single whole Cove at forced Close and a single whole island at forced
Mid or Close already exceed it on every variant. Grid counts include
the studio reference. No switch here authorizes forcing a detailed level
across the full island.

### Exceptions by tested view

Each row contains at least one exception. Entries name the models over
400,000 submitted triangles or over the proposed median GPU limit.
“All” refers to the corresponding group in the ledger. A blank dash
means the whole group fits that particular constraint. J is paced.
The earlier single-display measurements are screened as observed.
This does not predict how they would perform after the display change.
Camera and study set-up are part of each cost. The studio grid includes
Ella and the floor. A copied catalogue contains mutually exclusive models.
Use the native views to decide on a rollout.

<details>
<summary>Groups above the count or time limit</summary>

| Group | Triangle limit | RTX time | Iris time |
| --- | --- | --- | --- |
| A Close × 12 | all except Original, HQ-11 | — | — |
| A Close × 48 | all | HQ-01A, HQ-01B, HQ-01C, HQ-04, HQ-05, HQ-07 | HQ-01A, HQ-01B, HQ-01C, HQ-04, HQ-05 |
| A Mid × 48 | all except Original, HQ-11 | — | — |
| G Close × 12 | all except Original, HQ-11 | — | — |
| B Close × 1 | all | — | — |
| B Close × 12 | all | all | all |
| B Close × 48 | all | all | all |
| B Mid × 12 | all | — | HQ-09, HQ-11 |
| B Mid × 48 | all | all | all |
| B Map × 48 | all except HQ-05 | — | — |
| C Cove Close × 1 | all | — | all |
| C Cove Close × 12 | all | all | all |
| C Cove Close × 48 | all | all | all |
| C Cove Mid × 12 | all | all | all |
| C Cove Mid × 48 | all | all | all |
| C Cove Map × 12 | all | — | — |
| C Cove Map × 48 | all | all | all |
| C Craft Close × 1 | all | HQ-11 | — |
| C Craft Close × 12 | all | all | all |
| C Craft Mid × 1 | all | — | — |
| C Craft Mid × 12 | all | all | all |
| C Craft Mid × 48 | all | all | all |
| C Craft Map × 12 | all | all | all |
| C Craft Map × 48 | all | all | all |
| J Craft Close × 48 | all | all | all |
| D Cove Close | all | — | HQ-07, HQ-11 |
| D Village Close | all | HQ-11 | all except Original, HQ-05 |
| D Street Close | all except Original | HQ-11 | all except Original |

</details>

## Session audit

Preflight times use Singapore local time on 13 December 2026. Seconds
run from the first to the last accepted sample. The percentages show
the busiest WDDM engine on each adapter and the independent NVIDIA peak
during that streak. Counts below cover only the timed windows.

| Group | GPU | First to last quiet sample | s | Iris | RTX | NV | Windows | Valid GPU frames | Discarded |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | RTX | 03:00:48.793–03:01:18.857 | 30.064 | 0.000% | 0.292% | 0% | 405 | 1,007,920 | 0 |
| A | Iris | 03:44:56.058–03:45:26.120 | 30.062 | 3.500% | 3.679% | 0% | 405 | 769,600 | 0 |
| G | RTX | 04:36:35.322–04:37:05.387 | 30.065 | 0.000% | 0.309% | 0% | 45 | 68,320 | 0 |
| G | Iris | 04:43:01.420–04:43:31.489 | 30.069 | 0.461% | 0.922% | 0% | 45 | 62,512 | 0 |
| B | RTX | 04:49:17.190–04:49:47.251 | 30.061 | 0.000% | 4.271% | 4% | 185 | 233,712 | 0 |
| B | Iris | 05:10:58.120–05:11:28.180 | 30.060 | 0.000% | 0.198% | 4% | 181 | 181,120 | 0 |
| B · R1 | Iris | 07:52:39.327–07:53:09.401 | 30.074 | 0.322% | 1.170% | 4% | 4 | 6,160 | 0 |
| C | RTX | 05:33:55.282–05:34:25.353 | 30.071 | 0.000% | 0.405% | 5% | 300 | 182,656 | 0 |
| C | Iris | 06:12:37.852–06:13:07.920 | 30.068 | 0.404% | 1.237% | 0% | 75 | 32,608 | 0 |
| C | Iris | 06:35:28.856–06:35:58.925 | 30.069 | 0.377% | 0.099% | 0% | 225 | 105,184 | 0 |
| J | RTX | 06:32:15.702–06:32:45.760 | 30.058 | 0.000% | 2.140% | 0% | 15 | 1,888 | 0 |
| J | Iris | 06:26:50.208–06:27:20.273 | 30.065 | 0.460% | 1.169% | 0% | 10 | 544 | 0 |
| J | Iris | 06:30:08.101–06:30:38.164 | 30.063 | 0.372% | 0.849% | 0% | 2 | 96 | 0 |
| J · R1 | Iris | 07:52:39.327–07:53:09.401 | 30.074 | 0.322% | 1.170% | 4% | 3 | 160 | 0 |
| D | RTX | 07:27:33.627–07:28:03.693 | 30.066 | 0.000% | 7.667% | 3% | 220 | 304,512 | 0 |
| D | Iris | 07:03:01.527–07:03:31.588 | 30.061 | 0.446% | 0.090% | 0% | 220 | 230,288 | 0 |
| E | RTX | 08:25:54.608–08:26:24.666 | 30.058 | 0.401% | 0.411% | 0% | 144 | 659,648 | 0 |
| E · R2 | RTX | 10:08:46.864–10:09:16.930 | 30.066 | 1.337% | 3.664% | 0% | 96 | 436,896 | 0 |
| E | Iris | 08:46:43.327–08:47:13.386 | 30.059 | 0.561% | 1.238% | 0% | 43 | 37,824 | 0 |
| E | Iris | 09:41:57.964–09:42:28.025 | 30.061 | 2.712% | 0.874% | 0% | 197 | 179,344 | 0 |
| F | RTX | 10:26:55.923–10:27:25.984 | 30.061 | 0.448% | 0.242% | 0% | 270 | 1,021,536 | 0 |
| F | Iris | 10:57:47.516–10:58:17.575 | 30.059 | 2.349% | 5.582% | 0% | 270 | 234,672 | 0 |
| H | RTX | 11:30:02.700–11:30:32.756 | 30.056 | 0.000% | 0.093% | 0% | 74 | 702,704 | 0 |
| H | RTX | 11:39:16.943–11:39:47.014 | 30.071 | 4.555% | 2.626% | 9% | 196 | 1,778,864 | 0 |
| H | Iris | 12:00:39.397–12:01:09.458 | 30.061 | 1.036% | 1.863% | 0% | 270 | 661,472 | 0 |

Total of **8,900,240** accepted hardware queries. An automated check matched
each result to its schedule and confirmed the same per-case calls and
triangle submissions on both adapters in every pass.

<details>
<summary>Local raw data digests</summary>

Under the scratch root, each folder contains the plan, session records,
preflight traces and the append-only measurements used for these tables.

| Relative file | SHA-256 |
| --- | --- |
| `A-rtx/measurements.jsonl` | `9192ecf0a3443dc6a550d446c90ae7744dfa49d9e7f1d84ce661e48dfd62f860` |
| `A-iris/measurements.jsonl` | `145054933d31e2db5798f268cb0bb75c6d522d89a21d04c53052ddbf41f3490e` |
| `G-rtx/measurements.jsonl` | `5dd6dfb650df4d9e5d4b91375270e3dd5e56ea3a89d784a795839fb9e852f666` |
| `G-iris/measurements.jsonl` | `17391bd4ed3dffb5f09cba1f5c1d69b05766a9c1f1fd759e67ce73e8fd7dabac` |
| `B-rtx/measurements.jsonl` | `b17950b5c2f30828a3193b1763faf82e5b6c13a379d9e860c29771d28f74e2c0` |
| `B-iris/measurements.jsonl` | `d83cbaa7f48828dfb8446dc601339c5a29d4df5e4af6db0a20137255911a63d1` |
| `C-rtx/measurements.jsonl` | `ed895885ec5e3bc9646b12809201ae6286c22e0d445d6a14f1ace1e4d102ba12` |
| `C-iris/measurements.jsonl` | `5f6cb8ee1fe7207c028e0ee96a9ec333d5d1ad96b385771ad8d20922243dd4ad` |
| `J-rtx/measurements.jsonl` | `819af87eb4a6f7144afbdee133c379dc7d661d6a893e64432b226d20c0700458` |
| `J-iris/measurements.jsonl` | `30f454e0a12792b26656a4cae5c6ab1a7a8110113b0408e75b1c9fb5a233ee05` |
| `D-rtx/measurements.jsonl` | `c423d0ad92314442e4911ab7863d1ad7c51d31b1c0750070b09d25db2477186d` |
| `D-iris/measurements.jsonl` | `c5cc16d27821707b03d2340df9d484cdea03ee378d1f5500c07506bbfc5b9c43` |
| `E-rtx/measurements.jsonl` | `fbef7306d18b323ddd71f938255014dc50ff3b2305a0c5c91f26e1fe9ae56696` |
| `E-iris/measurements.jsonl` | `cab1341b1b0dac2988f45bfc57f8bc6ef88be96889a3df5d454fe130688c57c4` |
| `F-rtx/measurements.jsonl` | `74edf35aaef00cdeff48500a73793cacfa54442976257f99f3f7afcac5451a96` |
| `F-iris/measurements.jsonl` | `d9fda0b7a786c4e9fba494e12a5254a01b009e54445dd9bd35013d06c2183a20` |
| `H-rtx/measurements.jsonl` | `ebf090ff0df1273dc2c4c146ad13700c224c601faa19575a48ef5a5d3651e817` |
| `H-iris/measurements.jsonl` | `f152369a12ecb9b8dd800bfca7ea91c9dbe814aa713d142a92830eb76a477f91` |
| `R1-iris/measurements.jsonl` | `0aa9fad5a0ae8a18dfb57a4433995638a5430709f1714ac225000d1f8438fa94` |
| `R2-rtx/measurements.jsonl` | `89544adcd5278501fef7c07a0e4efc562ec7d8583b813d08012ca5513215d068` |

</details>

### Activity during measurements

The quiet limit is a prerequisite for starting each timed session.
After the browser begins rendering, display composition and other system
work can run on either adapter. The counters cannot assign all of it to
a particular application. I retained those windows, including variations
in temperature and clock rates. I did not run a second test job.

<details>
<summary>Thermal and concurrent engine observations</summary>

Other engine load is the busiest WDDM engine over the timed interval
after excluding the Chrome process IDs sampled immediately before it.
Values are median [minimum, maximum] across windows. Temperature is
the RTX snapshot after each RTX window. A thermal event means NVIDIA's
cumulative software thermal slowdown counter increased between the readings
around that window. These observations cannot identify the cause of any
individual timing difference.

| Group | RTX °C | RTX thermal events | Other load %, RTX test | Other load %, Iris test |
| --- | --- | ---: | ---: | ---: |
| A | 84.3 [82.9, 91.8]¹ | — | 1.41 [0.08, 8.04] | 3.01 [0.57, 4.11] |
| G | 91.1 [88.2, 92.0] | 45/45 | 0.20 [0.10, 1.70] | 1.69 [1.03, 3.28] |
| B | 84.9 [83.9, 92.2] | 185/185 | 0.21 [0.00, 7.75] | 1.21 [0.03, 6.07] |
| C | 89.9 [84.6, 92.2] | 300/300 | 0.04 [0.00, 4.37] | 0.36 [0.06, 6.13] |
| J | 88.5 [88.1, 89.0] | 15/15 | 0.04 [0.00, 1.08] | 0.07 [0.00, 0.56] |
| D | 86.5 [85.3, 92.6] | 220/220 | 0.23 [0.00, 2.15] | 1.02 [0.48, 3.60] |
| E | 88.8 [86.5, 89.6] | 240/240 | 0.38 [0.13, 8.79] | 9.40 [4.28, 15.42] |
| F | 88.8 [86.9, 89.6] | 270/270 | 0.39 [0.12, 8.65] | 9.19 [4.11, 17.61] |
| H | 88.7 [86.7, 89.2] | 270/270 | 0.84 [0.47, 24.57] | 26.98 [12.82, 35.40] |

¹ A used intermittent temperature snapshots between blocks. Software
thermal counters per window started with G.

</details>

### Reproduction files

The timing brief restricts this branch to the report, card and WebPs after
the six merges. The local scripts and data are in
`F:\li-tmp\hq\hq08\`. Use the measured frontend tree with the locked
dependencies, the existing Chrome and Playwright, and a quiet desktop.
The study modules come from the repository paths linked in each section.

* `job8.py` generates a five-pass schedule using Python's `random.Random`.
  The initial blocks follow the table order, with C also including
  the 48-island Close block before the J retest. Within a pass, sample every block
  without replacement and then sample its entire list of choices. Keep the
  seed specified for each study. The saved JSON plans preserve the exact order.
  `panels8.py` defines the case matrix. `stage8.js` drives the existing
  public study and Watch interfaces through an in-memory, loopback Vite entry.
* The local runners verify the expected build, attach to the selected
  WebGL 2 adapter and save an append-only record after every window. Reuse
  saved plans only with their matching source tree. The raw C file on RTX
  includes the retired extreme block. The C file on Iris stops scheduling
  that block after the second context loss. Both ledgers use J for all its
  results. Replacement records are applied by exact specification and pass.
* Recheck the final data from the HQ-08 worktree with the following commands.
  These read existing observations and regenerate the local tables. They
  launch no browser. The capture drivers use Windows hardware counters.
  Analysis depends on the retained local scratch directory.

```sh
python -B F:/li-tmp/hq/hq08/ledger8.py AGBCJDEFH
python -B F:/li-tmp/hq/hq08/analyzeF8.py
python -B F:/li-tmp/hq/hq08/eval8.py H
python -B F:/li-tmp/hq/hq08/budget8.py
python -B F:/li-tmp/hq/hq08/operating8.py
python -B F:/li-tmp/hq/hq08/reviewP8.py
```
