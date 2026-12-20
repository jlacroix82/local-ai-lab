# Where did the waiting time go?

For eight near-128K jobs on this setup, moving prompt processing to the client helped before changing a single GPU kernel. A separate controller study isolated a second opportunity in the operation that selects the next token. We have no whole-server latency result from this GPU work.

## GPU operations

The production runner can bypass a dense score matrix when choosing greedy tokens during draft verification. We tested both branches on a separate 2 GHz GB10, one rank slice at a time. All eight slices came from the verified BF16 output head of the official checkpoint. Hidden activations were synthetic. Each slice covers 16,160 vocabulary rows of width 5,120. The deployed source file, runner and dependent launch helper hashes [matched on all eight machines](eligibility-a.json). The replay used PyTorch 2.11, a different build from serving. The first two slices informed selection and six more tested transfer across weights. Multiple candidate variants saw the same slices.

| Operation | Rows | Original | Modified | Component time saved |
|---|---:|---:|---:|---:|
| Greedy selection, correction only | 6 | 525 µs | 514 µs | 2.1% |
| Greedy selection, correction only | 48 | 631 µs | 563 µs | 10.7% |
| Greedy selection, combined | 192 | 2,042 µs | 1,264 µs | 38.1% |
| Greedy selection, combined | 768 | 7,200 µs | 4,390 µs | 38.6% |

The correction processes unusual weights only for vocabulary columns assigned to that thread. It preserves the original accumulation order. The combined version also uses a two-stage matrix pipeline for large tiles, keeping the original four stages for small ones. A row here represents a projected token position. Batch size, number of speculative positions, adaptive verification and graph padding all affect the executed row count. We did not trace live dispatch frequencies. The operation may be skipped in some workflows.

* [Dense scores](column8.csv) saved 1.82% at 5 rows, 11.49% at 40, and 36.41–38.79% at 160, 320 and 640. This table uses the median of six slice medians. The dense path falls back to stock above 640.
* [Greedy correction alone](fused-a-8.csv) saved about 20–21% across the tested 192, 384 and 768 row sizes. The [three-way experiment](combined-a-8.csv) adds the two-stage pipeline. Across 34 measured sizes from 129 to 768, combined saved 33.58–39.11% against stock and 18.21–23.20% against the corrected four-stage implementation. All 4,896 ordered triplets in that size range favored combined over stock. The timing unit is a per-replay CUDA graph interval, four launches per arm per triplet and 24 balanced triplets per size and slice. These percentages pool the 144 triplets per size. At 769 all three paths used the original code. An earlier synthetic-weight gain was larger than the gain for that same variant with actual weights.
* [Correction checks](fused-a-8-checks.csv) and [combined checks](combined-a-8-checks.csv) cover exact score and token-ID comparisons with dense selection. A CPU reduction simulated the eight slices with 768 shared hidden rows and 20 tie and masking cases, including 19 constructed ties across ranks. No mismatches were observed. Actual network collectives and full model decoding were outside this test.
* One [controller attempt](gpu-interrupt.csv) stopped after a single 4 KiB swap-out. The controller still had over 49 GiB available during that slice. The monitor stayed enabled, the attempt was excluded, the swap-out count was stable for over a minute and a separate rerun passed. No serving-node swap-outs appeared in the checked windows.

The [combined diff](combined.patch) defaults to both branches off. Its [build manifest](gpu-profile.json) maps to the source tested separately. Static reconstruction verified all four branch combinations. The unified file has yet to run in a production process. Start with an isolated build, confirm which code the engine actually calls, compare exact outputs and tool effects, then run a separately authorized end-to-end trial before considering a rollout.

## A competing client workload

The [passive observation](background-cpu.csv) covered about 125 seconds on the client and all eight ranks. The client averaged 13.75 busy CPU cores of 20. Repeated SparkDash kernel journal searches accounted for 9.82 cores, with nine to eleven matching processes at a time. Counts are conservative because only processes present at both ends of each two-second interval contributed CPU deltas. Two serving nodes briefly showed a single matching search. No sustained pattern appeared there during this sample.

This was a controller GPU test window. It does not show how many CPU cores those scans used in every Hermes trial, or how much faster Hermes would be without them. A separate offline prototype combined scans and retained a per-boot cursor. It passed 24 synthetic checks including concurrent requests, stale state, timeouts, lost history and reboot. No dashboard changes were made. A future test should verify real counts and fault freshness alongside agent latency before altering monitoring.
