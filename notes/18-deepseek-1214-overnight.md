# Giving one developer a head start on a shared DeepSeek server

A developer shares a DeepSeek server with seven background agents. All eight need to load a project. **Letting the developer's agent read the issue first cut the median wait for a passing check from 46.51 to 14.27 seconds**. The full group took about one second longer. I'd give a person waiting on a fix the first read and send unattended batches together.

**Lab Note 18 · December 18–19, 2026 · Measured on DeepSeek V4.1 Flash 1214 · Run `2026-12-18-19`**

## When everyone has to load their project

Each of eight Hermes workers got a seeded bug in one of two codebases and a fresh cache key. The client either released everyone together or let the developer's agent execute its first tool before releasing the other seven. Every pair used the same tasks and instructions. The clock included waiting in the client.

![The developer finished checks in about 14 seconds with priority. Four simultaneous starts varied from 29 to 73 seconds.](../media/deepseek-1214-overnight/first-read.png)

The priority worker reached the first tool in **9.24 seconds** versus **37.19**. Its patch passed earlier in all four pairs, saving between **14 and 59 seconds**. Group time rose from **74.55 to 75.62 seconds**. All 64 patches passed, saved once and returned the expected receipt. When everyone started together the designated worker sometimes waited near the back of the queue. Four pairs are too few to estimate tail latency reliably. [Pairs](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/cold-priority.csv) · [All 64 jobs](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/cold-priority-jobs.csv)

We ran this follow-up after the morning cache check. We'd still need to test whether a steady stream of priority requests leaves background work waiting too long.

## When the developer already has a warm project

One worker returned to a cached project while the other seven started cold. In this earlier comparison we changed two things together. We gave that worker the first read and asked all agents to return only the value of the receipt field.

| Four paired runs on new working directories | Together | First read plus explicit receipt |
| --- | ---: | ---: |
| Developer's first tool | 4.29 s | 1.27 s |
| Developer's patch checked | 11.14 s | 6.17 s |
| Developer's final reply | 13.89 s | 8.56 s |
| All eight jobs finished | 65.34 s | 66.64 s |
| Correct edits saved once | 32/32 | 32/32 |
| Exact receipts | 27/32 | 32/32 |

All times include client waiting. The foreground check came back **4.35–5.15 seconds earlier** in every pair. The median extra wait for the whole group was **0.94 seconds** using paired differences. The table shows each policy's median separately. [Every pair](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/transfer.csv) · [Jobs, including setup](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/transfer-jobs.csv)

The worker saw 65,536 tokens of source and documentation. It had to call `read_job`, supply one replacement line to `save_result` exactly once and call `check_patch`. One bug picked the wrong value for a percentile. The fix converted a one-based rank to a zero-based list index. The harness compared the resulting files, ran upstream and edge tests, checked the tool IDs and counted saves. Some agents sent the entire JSON save record when the caller needed just a receipt string. That would break an automated handoff even with correct code.

We also isolated **scheduling alone**. With the same original wording and seven cold peers, waiting for the first read cut the foreground check from 11.01 to 5.97 seconds. Holding everyone until the first job finished cut that to 3.07 seconds and pushed the group to 68.30 seconds. These are separate three-wave comparisons. They reuse the same eight seeded bugs across two Python projects.

![Release policies with seven cold and seven warm peers, including first-tool, checked-edit and group times](../media/deepseek-1214-overnight/shared-coding.png)

Separately, a developer streaming a Python cache implementation saw the median longest pause fall from **815 to 85 ms** when the client delayed three incoming 32K documents until the code finished. The last document response took **20.53 instead of 12.08 seconds** from arrival. One-second spacing made little difference. All 16 coding replies produced the same program. It passed 12 generated tests and 10,240 independently checked operations. [Full method, streaming results and failed receipt checks](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/SERVING.md) · [Request timings](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/dispatch-calls.csv)

## Will my project still be warm tomorrow?

DeepSeek stayed loaded all night. **None of 32 evening sessions reused their project on the morning return.** The first tool took a median 46.25 seconds. On the next visit all 32 reused at least 64,000 tokens each and the median was 2.86 seconds. All 64 edits passed with one save each. Only 56 of the 64 final messages followed the original receipt instruction.

The date change alone doesn't explain this. Four recently opened sessions reused their prefixes across real midnight. The evening sessions had much more intervening traffic. Two of the four recent calls didn't overlap, so those results count only as individual cache checks. [Visits and exceptions](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/project-waves.csv) · [Each opening](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/project-jobs.csv)

We opened another 24 project sessions and introduced 128 cold jobs over five hours. **All eight sessions used every 32 background jobs stayed warm.** Neither the eight left idle nor the eight used only halfway did. The three extra visits cost 31.85 seconds for 24 real test jobs. I'd group useful follow-up work while the project is cached and avoid running dummy edits just to keep it warm.

![Three return schedules and their costs. Eight frequently used sessions kept a warm prefix and all sessions recovered on replay.](../media/deepseek-1214-overnight/returning-projects.png)

One rotation cannot establish when another workload will evict a project. The final waves mixed warm and cold arrivals, so queue order can affect each person's wait. [All 232 attempts](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/rotation-jobs.csv) · [29 waves and input costs](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/rotation-waves.csv)

## If the fix fails, what should the next attempt see?

Give it a failing example and run the regression tests before you accept the answer. In **Round 25** we gave DeepSeek 60 fresh Python issues from 27 repositories. Each got one greedy attempt and two sampled attempts. Six strategies shared the same 38 initial successes and 142 misses. Each miss got at most one review and one new edit. A failure notice alone recovered 7. Including a concrete example and the test status recovered 27.

The retry instructions DeepSeek developed in [Round 24](17-deepseek-1214-rsi.md) finished at **81/180** against **70/180** for the fixed strategy. The difference was 6.1 percentage points, with a paired 95% interval of **−1.1 to +13.9** by issue. The learned strategy also produced **35 retries that failed existing checks**, versus **19** for the fixed strategy. More of its patches could be graded, giving it more chances to pass or break a test. I would keep the fixed strategy in place.

![Six retry strategies, their solved attempts and repairs failing existing tests on the same 60 issues](../media/deepseek-1214-overnight/one-retry.png)

In one file-path fix the learned retry passed its example but broke 10 of 47 existing checks. Across that strategy **22 of 65** retries that passed the example still failed the selected suite. Showing one extra regression example helped little. A repetition check saved time in a batch chosen for a timeout, and the guarded runs solved one fewer attempt. Neither follow-up justified a rollout.

This was a local test with numbered source excerpts, restricted edit windows and selected tests. Three runs per issue measure variation on those same 60 issues. The model weights stayed fixed. [Instructions](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/instructions.json) · [Examples and outcomes](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/REPAIRS.md) · [Scores and costs](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/retry-summary.csv) · [Paired intervals](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/paired.csv)

## What ran

Eight 128 GB Lenovo ThinkStation PGX systems with NVIDIA GB10, TP8 and switched RoCE. The two logical paths per node share a 200 Gb/s physical port. CPU and GPU were capped at 2 GHz. We kept 6 GiB KV per machine, prefix caching and a 131,072-token context limit.

The [official 1214 weights](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) used FP8 with FP4 experts. The inference engine was **patched vLLM V1 `0.29.1rc1.dev187+gaf1c01499`**, based on [spark-ds41f-1107](https://github.com/christopherowen/spark-ds41f/tree/759419e964f76b9df154a9828ebe1dd3760687a4/releases/spark-ds41f-1107) with local 1214 changes and a five-token DSpark draft. Thinking was off. The client and evaluator ran on another machine. Model replies ran to natural stops subject to time and edit limits. The priority and recovery changes stayed inside the experiment.

Across 11 hours and 28 minutes, [available memory](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/resources.csv) stayed at or above **10.79 GiB per machine** with an 8 GiB floor. The eight serving nodes recorded zero swap-out pages. The [separate controller](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/service-window.csv) did swap out pages, and its messaging gateway restarted once. The model service never restarted. The last [service check](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/warm-service.csv) passed 8/8 on replay with 99.73% opening reuse.

[Run conditions, limitations and reproduction](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/README.md) · [Engine sources](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/sources.csv) · [Images by rank](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/builds.csv) · [Offline verification script](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/verify.py) · [All evidence](https://github.com/jlacroix82/local-ai-lab/tree/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19)
