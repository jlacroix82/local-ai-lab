# Local AI Lab benchmark comparisons

Every lab note has a row below. **Before** and **After** identify the local configurations or task stages. **Outside reference** labels results from a separate publisher or deployment. Where no matched outside result is documented, the table leaves the comparison open. Figures in different rows describe different workloads.

| Lab note and metric | Before | After | Outside reference and comparison limits |
| --- | --- | --- | --- |
| [01 · DeepSeek TP8 atomic admission](../notes/01-when-batching-helps.md), C16 code | 598.7 tok/s regular | 728.3 tok/s atomic | No matched outside arm documented. In our separate 2 GHz AgentX replay, 199.31 → 198.61 tok/s. |
| [02 · Hermes worker limit](../notes/02-hermes-worker-tradeoff.md), foreground tool and background jobs | 8 workers, 3.52 s and 3,859 jobs/h | 16 workers, 7.65 s and 4,855 jobs/h | No matched outside arm documented. Jobs per active hour. |
| [03 · Pico independent completion](../notes/03-pico-independent-turns.md), warm C4 foreground tool | 28.65 s, fresh flag-off run | 0.82 s, flag-on median | No matched outside arm documented. One flag-off control and three flag-on repeats. |
| [04 · Full GLM K4 TP4 fit](../notes/04-glm53-k4-tp4-preflight.md), estimated peak RAM per rank | 105.83 GiB, BF16 core | 99.74 GiB, K6 core | No matched outside measurement. Sizing estimates only. |
| [05 · Inkling 2 Mini](../notes/05-inkling2-mini-gb10.md), C16 code | 131.0 tok/s, draft off | 191.6 tok/s, DSpark | sxuff published a same-hardware solo decode reference under different conditions. See the scorecard. |
| [06 · Qwen TP4 prefill under load](../notes/06-qwen-flash-next-prefill-under-load.md), median longest warm decode gap | 5.47 s, default scheduling | 1.06 s, 2,048-token prefill limit | No matched outside arm documented. Fresh 100K input, three matched repeats. |
| [07 · Qwen foreground isolation](../notes/07-qwen-flash-next-two-tp2.md), first tool at 32K background | 33.21 s, shared policy | 8.19 s, protected policy | No matched outside arm documented. Both cells passed 2/2 patches. |
| [08 · Pico speculation](../notes/08-pico-dfly2-vs-dspark.md), C8 checked jobs/h | 432.5, DSpark | 290.1, DFly2 prototype | No matched outside arm documented. Both passed 8/8 jobs at 64K. |
| [09 · Hermes tool catalog](../notes/09-hermes-tool-catalog.md), C8 first usable tool | 24.62 s, full catalog | 14.25 s, focused with discovery | No matched outside arm documented. Checked jobs dropped from 31/40 to 28/40. |
| [10 · GLM-5.3-Flash TP4](../notes/10-glm53-flash-nvfp4-tp4.md), checked jobs/h | 452.71, TensorFold EXL3 | 624.85, NVFP4 6,919 | Both passed 24/24. The scorecard gives Knapcio’s published C8 decode figures alongside ours. |
| [11 · Browser game evaluation](../notes/11-three-model-game-comparison.md), passed checks | 2/30 first attempts | 5/30 by second response | No matched outside campaign documented. Later tester-assisted results are tracked in the note. |
| [12 · Amazon Ergo TP8](../notes/12-amazon-ergo-gb10.md), solo code | 4.22 tok/s, draft off | 11.43 tok/s, DSpark | No matched outside arm documented. Separate boots. |
| [13 · DeepSeek 1017 Hyperflare TP4](../notes/13-hyperflare-tp4-deepseek-1017.md), C32 sustained 8K decode | 442.8 tok/s, 1 GiB Engram | 466.8 tok/s, 8 GiB Engram | 500.8 tok/s publisher mean at 22 GiB, with a larger KV pool. Conditions differ. |
| [14 · Kimi Tessera TP8 row tuning](../notes/14-kimi-k31-tessera-tp8-context.md#december-10-prefill-row-screen), cold 128K-class TTFT | 541.8 s, 128 rows | 407.7 s, 256 rows | 177 s reported by kimi-fast on six Sparks. Reference only. Two matched local pairs and an incomplete candidate run. |
| [15 · DeepSeek 1214 TP8](../notes/15-deepseek-1214-tp8.md), C128 mixed output | 804.6 tok/s default | 832.8 tok/s tuned, +3.5% | No matched C128 reference. At C32 our 435.8 trailed [528.1 on 1017](https://github.com/christopherowen/spark-ds41f/blob/759419e964f76b9df154a9828ebe1dd3760687a4/manifests/suites/2026-12-09-spark-ds41f-1209-tp8-switched-c32/c32.json). Same Sonar workload, different model and runtime. |
| [15 · Returning to a long project](../notes/15-deepseek-1214-tp8.md#december-18-follow-up), 8 checked edits after 32 other sessions | 2 GiB KV per machine, 72.29 s, 0/8 openings reused | 6 GiB, 10.04 s, 8/8 reused. Both passed 56/56 attempts. | [DS41-fast](https://github.com/knapcio/ds41-fast/blob/8800bcc7ec42d248ceb8818f7f983deb0df167c6/README.md#multi-turn-prefix-caching) reported 4,344 to 270 ms for a 64K follow-up. Four nodes, different engine, time to first token only. Our returned group ran once per setting. |
| [16 · DeepSeek 1214 visual tests](../notes/16-deepseek-1214-visuals.md), ChartQA with low thinking | 68/120, original format | 110/120, explicit format | Same 120 fresh charts. On 3D work, the local locomotive passed 0/8 pin checks vs [8/8 in the public run](https://huggingface.co/datasets/cfahlgren1/oneshot-3d-bench/blob/6ed20f3b4b569dfb4c8ff760eed72a8c8479c64c/README.md). Different agent, platform and Blender version. |
| [17 · DeepSeek 1214 RSI, 24 rounds](../notes/17-deepseek-1214-rsi.md), localized fixes | R5 frozen judge 8/19. R6–13 controls 228/620. Final test 12/60 first, 19/60 fixed. | R5 revised 8/19. R6–13 alternatives 228/620. Final 23/60 greedy. Across three runs 69 vs 58 passes, 10 vs 6 issues with regressions, 28.4% more model and grading time. Kept fixed. | [SWE-bench](https://www.swebench.com/SWE-bench/guides/evaluation/) and [SWE-rebench](https://huggingface.co/datasets/nebius/SWE-rebench/tree/89cdfbab4ab1bd8f5a658bb212d1b63624f4f881) supplied tasks. Local excerpts, arm64 tests and evolving controls limit comparisons. No matched external run. [Evidence](https://github.com/jlacroix82/local-ai-lab/tree/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24) |

## What each new scorecard should report

Pick the local baseline and a reachable publisher reference before timing. Use the same request bodies, model and tokenizer revision, clocks, output rule, cache state, concurrency and timing definition when reproducing an outside result. Record remaining differences beside the figure. Use a separate reference panel when the tested workload or measurement differs.

Use the following fields when they apply. Report missing cells as **Not measured** or **No matched reference**. Keep the run receipt and evidence next to the chart.

- **Correct work** — Checked patches and tool effects, successful jobs per hour, first usable tool, time to a passing patch, failed and timed-out attempts.
- **Interactive and batch speed** — Solo code and prose, C4 and C8 aggregate output, higher concurrency when tested, generated and visible first-token latency, foreground delay under load.
- **Context and resources** — Cold prompt rate and first token at actual native lengths, warm hits and replay latency, largest checked context, available RAM, clocks, temperatures, and startup time.
- **Evidence** — Local before and after receipts, exact versions, comparison status, and a pinned external method when available.

[Results handoff template](results-handoff-template.md)
