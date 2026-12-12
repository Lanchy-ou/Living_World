# HQ-08 · Costs on RTX 3070 Laptop and Iris Xe

[Task](HQ-08.md) · [Quality plan](HQ-plan.md) · [Capture rig](../../../tools/blender/quality/README.md)

**Interim record.** Both adapters have completed all 81 standard grid
conditions, each five times. The copied layouts, matched boards, production
Watch comparisons and budget decisions are still in progress.

## Measurement build

The timing-only branch starts at `468304207a360c9ead140238c34ffb238ba6f59e` on
`origin/main`, with HQ-04 included. The [card](HQ-08.md) landed at
`58d136d39491ae2a3aef0d35a6d80daad1a73969`. The following merges preserve the
six requested tips in order. The last merge is the code under test. Later
commits on this branch add evidence and documentation only.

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

I stopped the other jobs, kept one local Chrome window in front and ran the
adapters sequentially. No Blender, builds, second browser job or model calls
ran alongside the timer. A first desktop preflight found compositor load
above the limit. Its samples are excluded. A static page in the same
maximized Chrome window brought the desktop to rest. Every timed session
then had its own preflight. I left driver clocks, OS power settings and
other applications alone.

* Windows WDDM `GPU Engine(*)` counters were sampled about once a second.
  Sum per-process percentages for each physical engine and take the maximum
  across engines and adapters. Also require NVIDIA's independent
  `nvidia-smi` utilization to be below 10%. A failure resets the streak.
  Keep at least 31 consecutive observations with at least 30 seconds between
  the first and last accepted timestamps. Retain the trace and the actual
  WebGL renderer string, including after navigation.
* Chrome 158.0.8127.108, ANGLE D3D11 and WebGL 2. Select
  `--force_high_performance_gpu` for the RTX 3070 Laptop and
  `--force_low_power_gpu` for Iris Xe. Use `--enable-gpu`,
  `--disable-background-networking`, `--enable-automation`,
  `--disable-gpu-vsync` and `--disable-frame-rate-limit`. Verify the last
  two in the running browser. Check the visible canvas, 1600 × 1000 CSS
  pixels, requested DPR, 4 samples on the default framebuffer, adapter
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

## Session audit

Preflight times use Singapore local time on 13 December 2026. Seconds
run from the first to the last accepted sample. The two percentages
are the maximum WDDM engine reading and the maximum NVIDIA reading
during that streak. Counts below cover only the timed windows.

| Group | GPU | First to last quiet sample | s | Peak | NV | Windows | Valid GPU frames | Discarded |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | RTX | 03:00:48.793–03:01:18.857 | 30.064 | 0.292% | 0% | 405 | 1,007,920 | 0 |
| A | Iris | 03:44:56.058–03:45:26.120 | 30.062 | 3.679% | 0% | 405 | 769,600 | 0 |

Total of **1,777,520** accepted hardware queries. An automated check matched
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

</details>
