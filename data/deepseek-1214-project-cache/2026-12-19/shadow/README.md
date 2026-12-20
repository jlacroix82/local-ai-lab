# Can a returning developer get a tested fix sooner?

**Leave serving unchanged.** Eight Hermes jobs took 9.20 seconds with observation off and 9.18 seconds with it on. Each finished first three times. The tokenizer candidate reproduced every checked ID, and a separate GPU patch improved a large-batch operation. This test measured the cost of observation. The [next stage](../screen/README.md) used the trial client for actual inputs.

*Local AI Lab · 19 December 2026 · Shadow experiment before the active client study*

![How long Hermes waited, paired finishes, CPU shadow times and a separate GPU test](../../../../media/deepseek-1214-project-cache/shadow.png)

## What a developer experienced

Eight real Hermes workers on a separate ThinkStation PGX started together. Each received a synthetic project of about 68,100 prompt tokens and an issue requiring a one-line repair. A strict chunking function, for example, needed `if len(chunk) != n:` to reject an incomplete group. The second repair selected `values[rank - 1]` for a nearest-rank percentile. The worker read the job, submitted a replacement, ran isolated tests and returned the save receipt. The auditor reconstructed streamed calls, verified arguments and result IDs, checked tests and exact repository contents and required exactly one save. The 96 attempts repeat eight fixtures from two issue families. They do not measure general coding quality.

After an untimed cold-cache opening wave, six warm pairs used the order AB, BA, BA, AB, AB, BA. A is simultaneous release with the normal audit and B adds shadow observation. Both had 48/48 successful jobs, 5,118 native output tokens, 3,256,320 of 3,270,576 opening tokens reused in KV (99.56%) and zero preemptions. All opening request bodies matched their paired control. Each job finished naturally in four turns with temperature zero, seed 1234, thinking off and no response cap. Ready workers, stable paths and new repository state were used each time.

| Time in seconds | Off | Shadow | Median paired change | Exploratory 95% interval |
|---|---:|---:|---:|---:|
| First generated answer or tool fragment | 1.763 | 1.839 | −0.0002 | −0.054 to +0.125 |
| First tool executed | 2.818 | 2.794 | +0.060 | −0.091 to +0.152 |
| Passing tests observed | 7.594 | 7.565 | −0.084 | −0.302 to +0.145 |
| Individual job finished | 8.600 | 8.516 | −0.099 | −0.650 to +0.299 |
| All eight receipts returned | 9.203 | 9.180 | −0.028 | −0.420 to +0.250 |

The first row measures from request send. The remaining rows start at common release. Test time ends at the next model request, a small upper bound on test completion. Times exclude worker startup, independent post-run audit and teardown. The first four rows take a median per wave and then across waves. The final row uses the slowest worker in each wave. Subtracting two medians can give a different sign from the median of paired changes. Intervals resample the six intact wave pairs with replacement, enumerating all 46,656 combinations. The small sample and shared serving process limit precision. Observed active time gives 3,101 versus 3,124 checked jobs/hour for this fixture, an extrapolation over about 55 seconds per arm. It excludes setup and idle time.

[Paired estimates](paired.csv) · [All waves including the cold prime](waves.csv) · [Every job](jobs.csv) · [Active-time denominator](throughput.csv)

## What the tokenizer saved in shadow

The opt-in benchmark worker enqueued only messages and tools on a bounded, nonblocking queue. A separate controller process rendered the chat and compared the proposal to the pinned 1214 reference, alternating which ran first. It had no routing or tool authority. Observations began and ended while all 224 original requests were in flight. No comparison was dropped. The observer exited after each job and never supplied input to DeepSeek. All 15,331,925 reference token positions matched. The server's native counts agreed on every turn.

| Post-render CPU operation, median wall time | Full reference | Candidate |
|---|---:|---:|
| First turn of 56 sessions | 177.57 ms | 195.61 ms |
| 168 follow-ups | 169.96 ms | 9.49 ms |

The cache retained one entry per worker, estimated at most 263,808 bytes per entry, with a 2 MiB entry limit. Every follow-up reused at least 65,385 IDs. These times include the prime and the six shadow waves. The warm-wave subset alone went from 165.38 to 9.42 ms on follow-ups. The first call had extra work to build the entry. These are local measurements on the controller. A future serving change would have to handle cache lifetime, many simultaneous sessions and all other prompt forms. A real speedup could only come from skipping the original work in the request handler.

A separate replay asked the live API to return prompt IDs for the 32 requests in the last shadow wave. All **2,190,275** positions matched the candidate and the reference. Tool names, parsed arguments, finish reasons and visible text agreed. The replay compared responses without executing the tools a second time. The 600 boundary and edit checks also passed, alongside separate session, corruption, backlog and missing-consumer checks.

[Observer timings](tokens.csv) · [First turns and follow-ups](cpu.csv) · [Live ID checks](live-ids.csv)

## GPU patch tested separately

The draft vocabulary projection converts each hidden row into scores for 16,160 tokens per rank. The patch selects three pipeline stages instead of four only for 129–640 rows of the packed 5,120-wide BF16 head with FP32 output. At C8 the normal five-position draft has 40 rows. The configured graph sizes include 40 and 48. The replay verified the unchanged dispatch for both sizes. This is a shape check. We did not trace the number of invocations in the live model.

A separate controller GB10 executed the original and patched selection, binding and projection functions from an isolated source copy. A local binder replaced distributed preparation. We compiled with the serving TileLang snapshot, used exponent base 112 from the cached kernels and verified **all four baseline CUDA source hashes against every rank**. The eight hosts used two image IDs with common checked source. The test used synthetic valid packed weights, exception values and sparse and random activations. Controller PyTorch was 2.11.0+cu130, while the service used 2.13.0+cu130. Hash equality covers generated CUDA source, with no claim of identical loaded binaries.

| Rows | Baseline | Patch | Paired time reduction | Faster pairs |
|---|---:|---:|---:|---:|
| 40, unchanged | 0.552 ms | 0.551 ms | 0.29% | 23/40 |
| 128, unchanged | 0.759 ms | 0.757 ms | 0.01% | 21/40 |
| 129 | 1.269 ms | 1.237 ms | 2.56% | 34/40 |
| 160 | 1.344 ms | 1.309 ms | 2.55% | 26/40 |
| 320 | 2.169 ms | 2.111 ms | 2.71% | 35/40 |
| 640 | 3.817 ms | 3.722 ms | 2.46% | 34/40 |
| 641, unchanged | 4.381 ms | 4.381 ms | −0.01% | 19/40 |

Two synthetic seeds, sizes in reverse order on the second pass, 20 pairs per seed and size, balanced random order, eight captured graph replays per timing, compilation excluded. Each timing is a CUDA-event mean per replay. The percentage column gives the median of within-pair reductions. The original and candidate matched bit for bit at 144,535,040 FP32 output positions including 89,138,560 on changed paths. Separate sampled checks used an independent unpacker and FP64 dot products. The 2.46–2.71% range across all five affected sizes supersedes the earlier controller estimate for this deployment. It applies to this single operation on one device.

[All nine sizes](gpu.csv) · [Timing blocks](device.csv) · [Independent samples](device-checks.csv) · [Source and checks](audit.json)

## A failed control changed the conclusion

The first trial stopped before timing. Even with the original 64-row kernel, repeating the same random inputs could change scores. On the controller's older TileLang 0.1.9 stack, 45 of 180 comparisons differed in 192 diagnostic invocations, including unchanged-against-unchanged comparisons. Twelve invocations established references. The differences occurred at 40, 48 and 64 rows. Repeating the same seed and test with the service's TileLang 0.1.15 snapshot and matching TVM FFI produced zero differences.

One-hot tests checked one column from every group of 128 input features. Errors on the older stack concentrated in the penultimate pipeline step, groups 36–37 for the 16/32-row tiles and group 38 for the 64-row tile, numbering from zero. The compiler emitted different asynchronous-copy waits in that part of the kernel. The evidence narrows the failure to a compiler stack and input region. It does not prove which compiler change fixed it. The old stack missed 138,048 of 162,892,800 component checks. The serving compiler missed zero at both the diagnostic and serving packing constants. Nothing in these controller failures establishes a live service fault.

[Repeated outputs](repeated.csv) · [Old compiler](group-probe-6.csv) · [Serving compiler, same input](group-probe-7.csv) · [Serving compiler, matched packing](group-probe-8.csv) · [All attempts](controller.csv)

## Operating limits and decision

Eight ThinkStation PGX GB10s ran official DeepSeek V4.1 Flash 1214 revision `8108c1f477ea07125394e8be834696f6f9b13cfe`, original mixed FP8/FP4 weights, TP8 over switched 200 Gb/s RoCE, patched vLLM `0.29.1rc1.dev187+gaf1c01499` from spark-ds41f-1107 with 1214 tokenizer and grammar changes, TileLang, Sparknet and five-token adaptive DSpark. The context limit was 131,072 with 128 slots and 6 GiB KV per rank. CPU and GPU caps remained 2 GHz. The minimum available memory was 10.88 GiB on one host against an 8 GiB floor. Peak GPU was 55°C and peak ACPI was 56.9°C. All 16 logical RoCE paths carried traffic. Sequence counters advanced 340,708 times, with zero recorded completion or out-of-buffer errors. No swap-out or OOM on the eight ranks. Both final Hermes checks passed 8/8 with one save per job. The warm replay reused 528,384 tokens. [Serving health and final checks](serving.json)

At this stage the optimized tokenizer only observed the work. The GPU patch remains offline. vLLM binds the kernels when the model loads and reuses captured graphs. Changing the loaded path would require a separate restart window. The subsequent client trial prioritized follow-up turns. Evaluate the GPU patch separately at higher concurrency after confirming actual row counts and kernel share. Keep the small-batch controls and rerun the same checked Hermes jobs.

To recompute the tables, run `python3 analyze.py` in a scratch copy of this directory. The optional `python3 chart.py` renderer uses librsvg, Cairo and DejaVu Sans. The raw requests and hardware identifiers stay with the private harness.
