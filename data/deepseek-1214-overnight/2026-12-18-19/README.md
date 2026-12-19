# Which work should a shared coding assistant do first?

A developer reopening a long checkout needs to know how much the model has to reread, how long it will take to get a tested change, and what to do if the change fails. We ran three experiments on the same serving process over the night of December 18–19, 2026, Eastern time.

* [Return to a project](#return-to-a-project) compares opening cache hits across midnight, under a controlled rotation and on a second visit.
* [Share a server](SERVING.md) measures who waits when seven other agents start, with the exact task, receipt tests and a separate streaming experiment.
* [Retry a broken edit](REPAIRS.md) documents Round 25, including the six strategies, actual edits, executable checks, costs and timeouts. The tasks here differ from the cache tests.

## Inspect the evidence

Run `python3 -B verify.py` from this folder with ordinary assertions enabled. Python 3.10+ and the standard library suffice to recheck case counts, paired scores, grouped bootstrap intervals, cache reuse, timing summaries and resource limits. Run `python3 -B charts.py ./plots` with CairoSVG and DejaVu Sans installed to redraw the four charts. All scripts read the adjacent tables. No network or model is required for this analysis.

The tables support checking the arithmetic. Regrading an edit or replaying a request requires the workload, local runtime adaptations and private traces. We exclude machine identities, working paths, request secrets, source packets, private logs and raw model replies. The individual checks in these tables were taken from the recorded transactions and test exits. A CSV alone cannot establish that a worker executed a tool.

## Fixed conditions

| Component | What ran |
| --- | --- |
| Hardware | Eight Lenovo ThinkStation PGX machines with GB10 and 128 GB unified memory each. One rank per machine, tensor parallelism 8. A separate controller ran the client and tests. Switched RoCE v2. Two logical paths on each machine share one physical 200 Gb/s switch port. |
| Model | Official [DeepSeek V4.1 Flash 1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe), original mixed precision with FP8 and FP4 experts. SHA-256 of tokenizer JSON `c90dfa01249db1be4245780a052ede752e1361c612ac6d08e2bdada7d599476b`. |
| Inference | Patched vLLM V1 `0.29.1rc1.dev187+gaf1c01499` based on [spark-ds41f-1107](https://github.com/christopherowen/spark-ds41f/tree/759419e964f76b9df154a9828ebe1dd3760687a4/releases/spark-ds41f-1107) with local 1214 tokenizer and grammar changes. [Source revisions and final trees](sources.csv) match for both image IDs. The [live images and launch configuration hashes](builds.csv) split three and five ranks, with the same mapping throughout. |
| Runtime | GPU Engram, TileLang, Sparknet 2 MiB all-reduce threshold, DSpark five-token draft and adaptive verification row cost 0.020. One 131,072-token input plus output limit per request, 128 scheduler slots, 8,192 batched tokens, 7,168 active prefill tokens. Automatic KV type, prefix caching enabled. 6 GiB KV per machine and 6,165,971 reported pool tokens shared across requests. No cache flush or disk restore. |
| Platform | Linux 7.0.0-1024-nvidia, 4 KiB pages, driver 580.178.04. CPU and GPU capped at 2 GHz. Existing 8 GiB available-memory floor per machine with 80°C GPU and 90°C ACPI stops. Existing swap and service protections stayed active. |
| Client | Project sessions use local Hermes revision `6da9364a8a97322e66c691af615e278f47ff5900` based on [3158e07](https://github.com/NousResearch/hermes-agent/tree/3158e0779add50282a6fa69e16e4eb2a26a9a623). Isolated workers and three allowed tools. Temperature 0, top-p 1, seed 1234, thinking off. Natural stops with no per-reply token cap. At most eight iterations, 370 seconds per task and 400 seconds per worker. The separate repair panel uses its own sampling and time limits. |

## Return to a project

The test restores a clean checkout in the same working directory and creates a new Hermes worker for each visit. The opening contains 65,536 tokens of project material. The instruction, system content and tools bring it to about 68,200 tokens. The defect changes **after** the worker calls `read_job`. Each of eight lanes stays in the same repository. Each has a unique cache key reused only for that lane. Raw first requests had to match the earlier opening except for the real calendar date. We checked all four model calls per job, first-turn cached tokens, tool IDs, arguments, test exits and the final receipt. [The fixture and grading details](SERVING.md#what-was-compared) apply to both experiments.

A cache hit in the counts means at least 64,000 opening tokens reused. The percentage is the sum of cached opening tokens divided by the sum of opening tokens. A partial prefix could be useful even below this threshold. The engine's cumulative counters let us record completed model calls, new input tokens and generated tokens between visits. These are volume measures. The reported pool size does not guarantee retention of that many recent tokens. The [vLLM cache design](https://docs.vllm.ai/en/latest/design/prefix_caching/) describes reuse and replacement. We did not trace individual cache blocks.

### Friday evening through Saturday morning

We used two layouts in fresh test homes on the same client revision. The current `turn` mode adds the date after the task in the user turn. In `plugin` mode, that feature is off and the earlier project extension adds a separate system message after the stable source context. Neither puts a changing date first. The [previous trial](https://github.com/jlacroix82/local-ai-lab/tree/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes) includes a date-first failure.

Two groups of eight per layout opened and replayed on Friday evening. Only group A in each layout returned just after midnight. Group B slept until morning. Morning groups returned in reverse evening order, followed by replays in reverse order of return. The model stayed resident. None of the unrelated jobs used these project keys.

| Visit | Groups of eight | Openings with ≥64K cached | Median first tool per job | Median group wall | Exact receipts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Evening start | 4 | 0/32 | 45.06 s | 72.82 s | 28/32 |
| Evening replay | 4 | 32/32 | 3.01 s | 10.48 s | 29/32 |
| After midnight, A only | 2 | 0/16 | 45.26 s | 72.80 s | 14/16 |
| Morning return | 4 | 0/32 | 46.25 s | 75.00 s | 29/32 |
| Morning replay | 4 | 32/32 | 2.86 s | 10.47 s | 27/32 |

All 144 edits passed and saved once. The original receipt instruction produced 55/72 exact replies in turn mode and 72/72 in plugin mode. All 17 misses returned the right save record in a JSON wrapper. Directory names and message layouts both differed between groups. The experiment cannot tie receipt failures to the date setting. The [wording test](SERVING.md#correcting-the-receipt) held the stored conversation fixed.

Evening and morning replays each reused 99.49% of opening tokens. At midnight 23.62–25.30 million new input and generated tokens had passed through the engine since the previous visits. In the morning the volume since group A's midnight visit was 13.94 million. Group B had seen 36.45–38.13 million since the evening. Neither layout protected an unused project through this workload.

[Wave records](project-waves.csv) · [Individual attempts](project-jobs.csv). The first-tool clock on these visits starts when the worker begins its task. TTFT starts at the first request and ends at the first stream event with actual content or tool output. The feedback time ends when the fourth model request starts, after the patch passes. Times are seconds. Group wall includes the last worker's exit. The other-call and token counters cover the previous wave's end to the next start, with zero as the first-visit placeholder.

A separate check opened four new lanes around 23:51. At 00:12 all four still reused 67,840 tokens each, after around 1.11–1.25 million intervening input and generated tokens. The date changed on the wire. Both turn-mode jobs passed but the second opening started 104 ms after the first ended. We retained those two observations as individual results and left the simultaneous timing cells blank. One early single-lane pilot also stopped on a receipt wrapper after a successful edit. Both diagnostics are included separately. These small controls show a prefix can survive the date change. The busier comparison cannot separate age from traffic.

### Controlled traffic after midnight

We created 24 new sessions with the current date layout at 00:22. Between 00:40 and 05:40 we sent eight cold agents every 20 minutes for 16 waves. All 128 openings were cold, totaling 8,732,416 prompt tokens before any follow-up tools. Three groups of eight sessions differed only in when they did additional work. Returns with the same key had identical opening requests. We interleaved the groups at the start and at 05:50, and sent the same final assignment to corresponding slots. Each final wave mixed sessions with different histories. We then repeated all three waves with the next assignment.

| Intervening visits | Extra jobs | Extra group time¹ | Warm at final return | Opening tokens reused | First tool² | Checked edit² | Warm at replay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 0 s | 0/8 | 0% | 24.42 s | 34.18 s | 8/8 |
| Once after 64 other jobs | 8 | 74.00 s | 0/8 | 0% | 40.66 s | 47.93 s | 8/8 |
| After 32, 64 and 96 other jobs | 24 | 31.85 s | 8/8 | 99.44% | 3.54 s | 11.35 s | 8/8 |

¹ Sum of elapsed times for additional groups, excluding planned idle intervals. The three extra groups were already warm at all 24 openings and consumed 32,559 uncached input tokens across all turns. The one halfway group was entirely cold and consumed 553,571. No artificial pings refreshed a measured session. These are additional edits, with real compute and side effects in disposable checkouts.

² Median of eight workers in each group measured from the common offer. The mixed groups shared a queue. Both sets of cold returns needed the full prompt. A shorter wait for one cold set does not show that idling outranks a halfway visit. Elapsed time, which requests ran earlier in the queue, and other traffic also vary. This single overnight pattern cannot identify a universal time limit or refresh rate.

[29 waves](rotation-waves.csv) · [232 jobs](rotation-jobs.csv). Each edit passed and saved once. **203/232** returned the required bare receipt. This rotation repeats eight seeded issues. It measures serving behavior and receipt reliability on these prompts, with no estimate of general coding accuracy.

### Service and hardware checks

The [service record](service-window.csv) spans 19:27:20 on Friday through 06:55:13 on Saturday EST. All eight ranks retained the same live launch plans and image IDs. We checked process and configuration identity before and after each experiment. The separate controller took 674 [samples](watch.csv) roughly a minute apart during its own interval. The permanent rank monitors continued between trials.

* The [rank summaries](resources.csv) cover 301,727 samples across all eight machines. The largest gap on any rank was 1.21 seconds. The lowest available memory on any one machine was **10.79 GiB**. Peak readings were 65°C GPU, 68.4°C ACPI and 1,989 MHz graphics. The eight ranks recorded zero swap-out pages, 2,689 pages swapped in, zero OOM kills and no engine preemptions or restarts.
* The separate client host swapped out 741.1 MiB, with a sampled minimum of 49.46 GiB available. Those counters cover the entire controller. We cannot attribute swap activity to the benchmark. Its Hermes messaging gateway had one graceful restart during the measurement window. The project workers contacted the model service directly. We measured no messaging-app delivery latency.
* Both logical paths on every rank sent and received data. The [logical counters](rail-counters.csv) recorded 25,826,980 packet sequence events and no request or response completion or receive-buffer errors in the tracked fields. Sequence events do not count distinct dropped packets or establish a latency cost. The [earlier Dec 18 port inventory](topology-dec18.csv) maps 16 logical paths onto eight physical switch ports. The per-rank sum does not give a 400 Gb/s link. The two tables enumerate the paths independently. The port labels are anonymized.

We checked the existing service separately seven times, including a fresh check at 06:43 and another at 06:54. Each visit ran two groups of eight using the ordinary service fixture in a separate scope, without touching the study's sleeping projects. Tasks included approval rounding where two of three must give 66%. [All 112 jobs](warm-service.csv) passed and saved exactly once. The final visit reused 99.73% of opening tokens in its first wave and **99.73%** in its replay. The replay had at least 66,048 cached tokens in every opening. Median time to the first tool was 2.75 seconds and all eight finished in 10.42 seconds. This validates the service fixture, without promising that arbitrary working sets remain cached.
