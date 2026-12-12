# HQ-08 · Costs on RTX 3070 Laptop and Iris Xe

[Task](HQ-08.md) · [Quality plan](HQ-plan.md) · [Capture rig](../../../tools/blender/quality/README.md)

**Interim record.** The standard grids, complete kits, copied layouts and
native boards have 2,340 checked measurement windows. The production Watch
factorial and final budget recommendations follow separately.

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

## G · Recheck of the first block

I reran all nine 12-copy Close cases five times per GPU with a new order
(seed 423). G and all suites after A use the same extra preparation.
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

## Session audit

Preflight times use Singapore local time on 13 December 2026. Seconds
run from the first to the last accepted sample. The two percentages
are the maximum WDDM engine reading and the maximum NVIDIA reading
during that streak. Counts below cover only the timed windows.

| Group | GPU | First to last quiet sample | s | Peak | NV | Windows | Valid GPU frames | Discarded |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | RTX | 03:00:48.793–03:01:18.857 | 30.064 | 0.292% | 0% | 405 | 1,007,920 | 0 |
| A | Iris | 03:44:56.058–03:45:26.120 | 30.062 | 3.679% | 0% | 405 | 769,600 | 0 |
| G | RTX | 04:36:35.322–04:37:05.387 | 30.065 | 0.309% | 0% | 45 | 68,320 | 0 |
| G | Iris | 04:43:01.420–04:43:31.489 | 30.069 | 0.922% | 0% | 45 | 62,512 | 0 |
| B | RTX | 04:49:17.190–04:49:47.251 | 30.061 | 4.271% | 4% | 185 | 233,712 | 0 |
| B | Iris | 05:10:58.120–05:11:28.180 | 30.060 | 0.198% | 4% | 181 | 181,120 | 0 |
| B · R1 | Iris | 07:52:39.327–07:53:09.401 | 30.074 | 1.170% | 4% | 4 | 6,160 | 0 |
| C | RTX | 05:33:55.282–05:34:25.353 | 30.071 | 0.405% | 5% | 300 | 182,656 | 0 |
| C | Iris | 06:12:37.852–06:13:07.920 | 30.068 | 1.237% | 0% | 75 | 32,608 | 0 |
| C | Iris | 06:35:28.856–06:35:58.925 | 30.069 | 0.377% | 0% | 225 | 105,184 | 0 |
| J | RTX | 06:32:15.702–06:32:45.760 | 30.058 | 2.140% | 0% | 15 | 1,888 | 0 |
| J | Iris | 06:26:50.208–06:27:20.273 | 30.065 | 1.169% | 0% | 10 | 544 | 0 |
| J | Iris | 06:30:08.101–06:30:38.164 | 30.063 | 0.849% | 0% | 2 | 96 | 0 |
| J · R1 | Iris | 07:52:39.327–07:53:09.401 | 30.074 | 1.170% | 4% | 3 | 160 | 0 |
| D | RTX | 07:27:33.627–07:28:03.693 | 30.066 | 7.667% | 3% | 220 | 304,512 | 0 |
| D | Iris | 07:03:01.527–07:03:31.588 | 30.061 | 0.446% | 0% | 220 | 230,288 | 0 |

Total of **3,187,280** accepted hardware queries. An automated check matched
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
| `R1-iris/measurements.jsonl` | `0aa9fad5a0ae8a18dfb57a4433995638a5430709f1714ac225000d1f8438fa94` |

</details>
