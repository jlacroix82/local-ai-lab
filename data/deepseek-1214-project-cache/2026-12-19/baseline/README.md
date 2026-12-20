# What slowed the original DeepSeek TP8 service?

Before the eight-hour series we measured bursts of code generation, long prompt reads, scheduling, CPU encoding and isolated GPU operations. [See the subsequent checked results](../README.md) for the active client experiment and the faster GPU candidate. This section records the earlier experiment only.

**For a developer waiting on a fix, DeepSeek found a real tradeoff.** Letting two agents start first cut the foreground wait for a tested patch from **8.02 to 5.78 seconds**. Finishing all eight took **10.22 instead of 9.11 seconds**. A second attempt gave up the foreground advantage. Keep the existing scheduler for general use.

The next question was how much work could be reused on a follow-up. DeepSeek proposed two token caches and a GPU change. An independent harness found improvements in isolated operations. At this stage their impact on live time to first token, time to pass tests and tokens per second was unknown.

*Local AI Lab · 19 December 2026 · Initial experiments · Serving kept unchanged*

![Developer latency, group completion, matched outside measurements and isolated changes](../../../../media/deepseek-1214-project-cache/baseline.png)

## How the machines contributed

The running eight-rank DeepSeek service received measured timing summaries and bounded design questions. It proposed release schedules, selected a GPU configuration and revised the token reuse strategy after seeing failures. I implemented and reviewed the proposals. The scoring programs independently checked measurements, tool calls, repository state and output equality. The model had no shell or deployment privileges. Its parameters stayed fixed.

The live system ran official DeepSeek V4.1 Flash 1214, revision `8108c1f477ea07125394e8be834696f6f9b13cfe`, with the original mixed FP8 and FP4 weights. The serving engine was patched vLLM `0.29.1rc1.dev187+gaf1c01499`, spark-ds41f-1107 with the 1214 tokenizer and grammar changes. This differs from our earlier 1214 runtime experiment. We used five-token adaptive DSpark, 128 slots, a 131,072-token combined context limit and 6 GiB KV per rank. The eight GB10s used switched 200 Gb/s RoCE, both logical paths per host, 2 GHz CPU and GPU ceilings and an 8 GiB minimum available on **each** host. A separate PGX controller generated load and later ran isolated tests. It had other resident processes. The live service never loaded the experimental code.

## 1. Which workload needs help?

I replayed [Bonelli's OpenLLMs concurrency script](https://github.com/bonellisystems/openllms-bench/blob/022a73d8a0685d72ab5209ce1f30c5fd3ef1da12/benchmarks/bench_concurrency.py) and [aligned prefill generator](https://github.com/bonellisystems/DeepSeek-V4.1-1214-Flash-Pico-4x-DGX-Spark/blob/2a311a74c6ad9f1a6c63ae8714424fdcc6475b14/scripts/prefill_sweep.py). Each stream asked for a variant of a Python AVL tree, temperature zero, thinking off, 34 local input tokens and a 128-token allowance. Every response reached the cap. These outputs measure speed. No completed program was scored in this lane.

| Simultaneous clients | Local TP8 total tok/s | Local mean share tok/s | Local p95 first token | Pico TP4 Exact-MoE total | Pico TP4 Speed total |
|---:|---:|---:|---:|---:|---:|
| 1 | 189.0 | 188.96 | 0.106 s | 133.0 | 159.5 |
| 8 | 521.0 | 65.13 | 0.288 s | — | 636.2 |
| 16 | 691.2 | 43.20 | 0.421 s | 713.3 | 1,009.9 |
| 32 | 908.1 | 28.38 | 0.517 s | 1,158.5 | 1,481.4 |
| 64 | 1,254.1 | 19.60 | 0.879 s | 1,718.2 | 2,055.7 |
| 128 | 1,520.5 | 11.88 | 1.530 s | 2,189.1 | 2,512.3 |

Local values are medians of three waves at each level. The rate counts server-native output over the whole burst, including the first-token wait. Share divides by clients. Per-wave p95 is the published runner's interpolation. At one client that is just one observation per wave. The median total at C128 was **39.5% below** Pico Speed. Our C1 rate was **18.5% higher**. The initial 24 waves completed 765 requests. All 128 streams overlapped in each C128 wave.

[Bonelli’s Wave 4 results](https://github.com/bonellisystems/DeepSeek-V4.1-1214-Flash-Pico-4x-DGX-Spark/tree/2a311a74c6ad9f1a6c63ae8714424fdcc6475b14/results/wave4_ratchet) give one published value per cell. Their four uncapped machines used a switchless ring, Pico v2 build `79a64c4` and MTP. Speed uses runtime MXFP4 and changed expert selection. Exact-MoE uses the FP8 path and other setting changes. The [recipe and parity observations](https://github.com/bonellisystems/DeepSeek-V4.1-1214-Flash-Pico-4x-DGX-Spark/blob/2a311a74c6ad9f1a6c63ae8714424fdcc6475b14/README.md#L18-L31) matter. The observed differences combine engines, arithmetic, clocks, fabric, client location and potentially cache state. The precise historical script revision and seeds are unknown. No same-hardware scaling claim follows.

The runner requires zero errors, p95 first token below 2 seconds and at least 15 tok/s mean share. An additional 12 waves with network sampling narrowed the boundary. **80 passed 3/3, 96 passed 1/3, 112 and 128 passed 0/3**. All 1,248 diagnostic requests completed. At 80 the median share was 16.83 tok/s. Eighty is the largest repeatedly passing level tested for these short replies. The number says little about 80 long coding jobs. [All rungs](concurrency.csv) · [Every wave](waves.csv)

### What consumed the wait

At C128 the primary runs showed median engine means of **6.5 ms queued, 1.18 s prefill and 8.64 s decode per request**. Decode accounted for 87.0% of engine request time. These overlapping times cannot be summed into GPU wall time. The draft acceptance fraction reached 93.8%, while accepted tokens per draft operation fell from 4.52 at C1 to 3.34 at C128. Adaptive drafting proposed fewer tokens per step.

Across the six C128 waves, 312 rank samples inside the window when all streams were generating averaged 95.9% GPU busy. This includes waits inside active kernels. No tracing was enabled on the live service. We can locate the expensive phase. We cannot rank all production kernels or assign the throughput gap to a specific operation.

During the 12 diagnostic waves, 10 Hz counters recorded 20,606 packet-sequence increments during opening, 17,002 during common decode and 2,937 in the tail. Per million received packets those counts were about 115, 23 and 14. Opening includes early decode. All 40,545 increments and 9,192 adaptive retransmission counts reconciled to the flanking snapshots. Nine retransmission timeout increments fell inside common decode. Sample boundaries have up to 55 ms of timing uncertainty. No transport completion errors or link drops were observed in these waves. Sequence increments do not count confirmed lost packets or wall-clock delay. [Network phases](traffic.csv)

### Large projects have a different bottleneck

| Near 128K, one client | Cold first token | Cold input tok/s | First token after a late edit |
|---|---:|---:|---:|
| Local vLLM TP8 | 14.919 s | 8,761 | 0.825 s |
| Bonelli Pico TP4 Exact-MoE | 11.238 s | 11,631 | 0.160 s |
| Bonelli Pico TP4 Speed | 6.824 s | 19,160 | 0.152 s |

Three seeded 4K–128K sweeps used different text at each cold point. All cold requests reported zero cached tokens. These short-answer probes used a 16-token allowance, returned the expected OK and ended naturally after two tokens. Effective input speed divides native prompt length by client time to first token. No OS cache flush was used. The median cold input was 130,712 tokens. Immediate edited returns reused 130,560. [Lengths and repeats](prefill.csv)

A separate diagnostic isolated one cold and three warm calls per depth. At 128K only 154 tokens needed new computation. The median 814 ms client wait included about 726 ms server time, 261 ms measured prefill and under 0.1 ms of queue time. The median remainder within the server was 462 ms, up from 17 ms at 4K and 113 ms at 32K. Components are independently summarized. Tokenization is one plausible contributor. Profiling the entire request handler would be needed to assign the remainder. [Warm diagnostic](warm-path.csv)

## 2. Can DeepSeek make an actual patch arrive sooner?

Eight ready Hermes workers each saw a synthetic project of about 68,800 input tokens. They read an issue, submitted a one-line replacement to a constrained save tool, ran independent sandbox tests and returned the receipt. For example, a strict chunker rejected complete chunks. The fix was `if len(chunk) != n:`. Another issue required selecting `values[rank - 1]` for nearest-rank percentiles.

Each wave used clean repositories, stable working paths, isolated cache scopes, temperature zero, seed 1234, thinking off and no response token limit. Each task used four model turns. The verifier checked streamed arguments, call and result IDs, the test exit and marker, exact restored repository contents, one write and the final receipt. All first-turn requests matched within their pairs. Each warm wave reused 548,864 of 550,488 opening tokens. Eight offered jobs can have fewer than eight concurrent model calls.

| Trial | First foreground tool | Checked patch | Median background finish | Last of eight |
|---|---:|---:|---:|---:|
| A · simultaneous | 3.12 s | 8.02 s | 8.38 s | 9.11 s |
| A · 2 then 3 then 3 | 1.57 s | 5.78 s | 9.53 s | 10.22 s |
| B · simultaneous | 2.60 s | 7.27 s | 8.57 s | 9.22 s |
| B · 2 then 6 at 350 ms | 2.67 s | 7.31 s | 8.71 s | 9.28 s |

All times start at a common offer, including client waits. The checked-patch time is the request for the final receipt immediately after the test succeeds. Last completion measures the last agent to finish, excluding process teardown. Medians use four paired waves per policy with order AB, BA, BA, AB after separate cold priming. Foreground roles changed between trials. These are repeated tasks from two small codebases.

DeepSeek's first schedule started two workers, released three on the first foreground tool or after 2.30 s, then three more 350 ms later. It won the foreground comparison 4/4, cutting the median by 28.0%. Group time rose 12.1%, beyond the 5% screening limit. After seeing that cost DeepSeek proposed releasing all six remaining workers at 350 ms. It won 2/4. All 128 timed attempts passed with one save each. Neither schedule qualified. [Summary](hermes.csv) · [Paired differences](paired.csv) · [Per wave](hermes-waves.csv)

## 3. Can the model improve an operation inside the engine?

The service proposed configurations. A local evaluator replayed source from the running build on the controller's separate GB10. Inputs were synthetic. GPU time was measured with CUDA events and graphs after compilation and warmup. These replays do not include the eight-rank communication, real checkpoint data, cache contention or other layers.

**Token selection.** DeepSeek initially favored combining two argmax kernels. The combined candidate preserved scores, NaN handling, signed zero, ties, indices and partial writes, but regressed at small sizes. At one row it took 6.16 microseconds against 3.59. Its backup, using 256 threads instead of 128, took 3.09. After feedback it selected the backup through 16 rows and the original above 16. On unseen sizes, that choice reduced the median from 3.62 to 3.11 microseconds at two rows and from 4.65 to 4.57 at 16. This saves fractions of a microsecond. We would deprioritize it. [All sizes](selection.csv)

**Vocabulary projection.** A more expensive isolated operation computes candidate scores over a shard of 16,160 vocabulary entries. Each request contributes five draft positions. The replay used a 5,120-wide input, the engine's packed BF16 projection, FP32 accumulation and output, sparse and random activations, and explicit exception values. DeepSeek picked a three-stage loading pipeline over the original four, keeping a 128 × 32 tile, 256 threads and two activation stages. Both still use enough shared memory to preclude two concurrent blocks on the same multiprocessor under the stated limit. The model's occupancy explanation is unproven.

- The screen at 32, 64 and 128 request-equivalents cleared the predeclared gate. At 128, the median projection went from **3.931 to 3.748 ms**.
- At 40, 80, 96, 112 and 127 on a second tensor seed, the candidate won **53 of 60 paired timing blocks**. The median of the paired percentage decreases was **4.73%**. Each shape had 12 alternating pairs of six replays. Repeats share hardware and inputs.
- Seven additional edge sizes exposed a limitation. At 65, 80 and 120 rows, the paired changes ranged from a 0.13% regression to a 0.76% reduction. At 120 rows the ratio of separate medians was worse by about 4.5%. Starting at 130 tested rows the gain reappeared. The proposed [offline patch](candidate-tp8-multi-tile.patch) preserves the single-tile behavior and selects three stages for this FP32 packed shape only at 129–640 rows. The lowest tested multi-tile size was 130. Gate logic passed 9,228 dispatch checks and a temporary apply/reverse test.
- Across all 15 sizes, **159,822,400 FP32 outputs** matched the unchanged TileLang algorithm bit for bit. This compares two activation patterns per shape, including the edge tests. Additional spot checks independently decoded selected weights. The patch is a candidate for a separate build. Neither a deployed binary nor a full-model quality improvement has been validated. [Projection data](projection.csv)

## 4. Can returning developers avoid encoding their project again?

The GPU KV cache stores model state. An earlier CPU step converts text to token IDs. DeepSeek proposed reusing that earlier work within one session. The controller tested the pinned 1214 reference tokenizer, version 0.22.2 of the tokenizers package, with independently rendered template controls. The stock vLLM request handler was not replaced.

The first design stored a prefix ending at an isolated numeric run. It worked for late edits but missed half the Hermes follow-ups. The second design reused an entire unchanged literal section. It covered all 24 follow-ups but missed all three last-line edits. I combined the two ideas using one bounded entry per fixture session, keyed integrity checks, an exact lookahead condition for numeric boundaries and full encoding when the cached text changes earlier. Only the pinned tokenizer has this specific numeric split rule.

| Standalone CPU work | Comparisons | Original median | Combined median | Reused |
|---|---:|---:|---:|---:|
| Hermes opening | 8 | 145.32 ms | 147.59 ms | 0/8 |
| Hermes follow-up | 24 | 148.56 ms | 9.61 ms | 24/24 |
| 128K last-line edit | 3 | 305.82 ms | 3.33 ms | 3/3 |
| 128K exact replay | 3 | 306.42 ms | 3.28 ms | 3/3 |
| 128K middle edit | 3 | 314.61 ms | 310.24 ms | 0/3 |

All 44 timed comparisons, including three initial long prompts, produced exactly the reference token IDs. Another 600 edit and append comparisons passed. The harness exercised control-token lookalikes, Unicode, number boundaries, corrupt entries, different sessions, small memory limits and tokenizer changes. An early implementation duplicated three trailing IDs and failed its oracle. The corrected version was used for the timing runs. We also corrected a check that originally disallowed safe partial reuse after any suffix change.

These are paired single-core times measured after rendering, using different saved waves of the same tasks and fresh synthetic long text. Absolute baselines differed with CPU placement, so the final comparisons pinned only the benchmark process to one controller core. No whole-request savings should be inferred. Peak estimated retained storage in this test was 524,164 bytes per active session, within a 2 MiB entry limit. Token IDs can reveal private text. A real implementation still needs workspace isolation, eviction, session teardown, change invalidation, a global memory limit and independent comparison with the installed renderer. [All trials](tokenization.csv) · [Paired timings](cpu-combined.csv)

## 5. Decision at the end of this stage

Keep simultaneous Hermes admission. The next step was to [test the CPU cache in shadow mode](../shadow/README.md), comparing every candidate ID to the original before any request could depend on it. If parity and memory isolation hold, compare complete first-tool and tested-patch latency against an unchanged build. In a separate window, profile the original workload with kernel-level timing before testing the GPU patch. Verify the actual projection path, row distribution, compilation cache and full-model output on every rank. Keep the two changes separate through qualification.

The eight serving hosts stayed on the same deployment. Across 14,598 rank observations the lowest available memory on one host was 10.88 GiB, GPU temperature peaked at 59°C, ACPI at 61.3°C and the highest sampled graphics clock was 1,989 MHz. There were 176 pages swapped in and zero swapped out, no OOM kills and no measured completion errors. Both logical paths carried traffic on each host. They share a physical port on each system. The final eight-agent replay passed every job, saved once per job and reused 528,384 input tokens in total. The serving process did not restart.

The separate controller showed intermittent swap-out. Five guarded GPU attempts stopped on counter changes and remain excluded from performance claims. All retained device runs passed their guards. No existing controller process was stopped. [Serving summary](serving-health.json) · [Controller attempt ledger](device-host.csv)

No driver, clock, module, network, checkpoint, client default or serving code change was made.
