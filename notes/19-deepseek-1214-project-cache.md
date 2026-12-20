# Eight coding agents spent half as long on a changing project

If a small edit near the top of a large project makes your agents slow again, check what the server can reuse. Eight Hermes workers took **164.80 seconds** to fix a Python exporter and follow three changes to its row limit. Keeping the original project at the start of the prompt and appending the latest approved correction brought that down to **78.15 seconds**. Both timings count the first uncached task and every worker startup.

**Lab Note 19 · Measured December 19, 2026 · DeepSeek V4.1 Flash 1214 · Run `2026-12-19`**

![Four matched trials of eight agents doing an initial repair and three edits. Rewriting took 164.80 seconds, a list of changes took 79.11 and the latest correction took 78.15.](../media/deepseek-1214-project-cache/three-edits.png)

## What the agents actually changed

One worker fixed `total + sent` to `total - sent` to count unsent rows. Its next three jobs had to keep that fix and embed a changing row limit. The limit went from 411440 to 907474, down to 163423 and finally to 659457. Here is the last change that passed.

```diff
-    return min(max(0, requested), 163423)
+    return min(max(0, requested), 659457)
```

The worker had to read the issue, save once, run the checks and return the exact save receipt. The harness checked the resulting file, tool arguments, call IDs, test outcomes and receipt. Each follow-up had 12 boundary checks and six regression checks. **All 288 follow-up attempts passed** across the three ways of supplying the setting. These were repetitions of one controlled task with varying numbers. [Fixture and instructions](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/fixture.md) · [Actual settings and file hashes](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/row-limits.csv) · [Worker timings](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/worker-jobs.csv)

## Where the time went

The setting appeared about 10% into a 32K-token input. Changing it in place broke reuse of the text that followed. In the other two conditions we sent the full project again with a short, explicit correction after the excerpts. The server could reuse most of the work it had already done.

| Eight workers on standard chat | Rewrite in place | Append every change | Append only the latest |
| --- | ---: | ---: | ---: |
| First repair, including startup | 42.38 s | 42.78 s | 42.50 s |
| Three updates, including startup | 122.44 s | 35.99 s | 35.66 s |
| All four waves, including startup | **164.80 s** | **79.11 s** | **78.15 s** |
| First tool on the third update, workers ready | 20.15 s | 1.85 s | 1.77 s |
| Opening tokens reused on the third update | 9.38% | 99.09% | 99.20% |

A wave ends when the last of eight workers returns its checked receipt. We summed the four wave times in each trial, then took medians across four matched trials. The clock excludes idle gaps and model boot. Each trial saved **85.85–89.60 seconds** with the latest correction versus rewriting, a median paired reduction of **52.6%**. The small difference between the two ways of appending remains uncertain. [Whole sessions](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/including-first-job.csv) · [Paired differences](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/including-first-job-paired.csv) · [Edit-only results](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/three-edits-sessions.csv)

A separate single-change test shows why the clock matters. Once workers were ready, the median first tool went from **23.74 to 1.75 seconds** and all eight finished in **6.91 instead of 37.89 seconds**. Counting the initial job and both launches gave **54.75 instead of 85.83 seconds**. A developer who only opens the project once should expect little benefit. [Single-edit chart](../media/deepseek-1214-project-cache/single-edit.png) · [Positions and controls](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/revision/README.md)

**When to use it.** Try this for a small, trusted change when you can verify the base version and identify the exact line. Rebuild from clean source after a deletion, access change or uncertain merge. The harness explicitly told the model which revision was authoritative. Putting the answer closer to the question might also have helped. We have yet to test arbitrary multi-file edits.

## Could the machines help optimize their own software?

We gave the running model timing summaries and asked it to suggest changes. DeepSeek proposed worker schedules, ways to reuse tokenized text and GPU settings. We implemented candidates separately and checked them against the original. The model had no deployment access and its weights stayed fixed.

| Experiment | Measured outcome | Decision |
| --- | --- | --- |
| [Observe tokenization in parallel](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/shadow/README.md) | Eight warm jobs took 9.20 s with observation off and 9.18 s with it on. Each won three pairs. | No clear end-to-end gain in shadow mode. |
| [Send token IDs from the client](../media/deepseek-1214-project-cache/client.png) | Eight near-128K jobs took 15.86 → 9.48 s from ready and 20.30 → 15.57 s with startup. A later 64K control took 13.21 → 13.30 s with startup. | Useful for some longer sessions. The trial client changed imports and transport too. It supports three tools. |
| [Give a person priority](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/README.md) | With one cold project among eight 64K jobs, first tool went from 2.49 to 1.14 s for the foreground worker. The whole group took 14.95 → 16.23 s. | A tradeoff for interactive work. Keep batch starts available. |
| [Change the GPU operation that scores draft tokens](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/confirmation/components.md) | 33.58–39.11% less time for that operation across 34 tested sizes on a separate GB10 with real weight slices and synthetic activations. | No measured whole-server speedup. The combined patch remains off. |

One early control passed its tests but failed an exact source check. Its exception handling broke with an exception instance. A separate trial missed the cache because the order of tool fields changed 69 input token IDs. After correcting that order, 40 diagnostic calls matched the recorded input and output IDs across the two routes. We reused the task pack after that repair, so the repeat was no longer blind. [Failures and corrected comparison](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/confirmation/README.md) · [Interrupted attempts](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/confirmation/interruptions.csv)

## How fast was the server itself?

Before the eight-hour study we ran a separate generation test using [Bonelli’s concurrency method](https://github.com/bonellisystems/openllms-bench/blob/022a73d8a0685d72ab5209ce1f30c5fd3ef1da12/benchmarks/bench_concurrency.py). Each request generated 128 tokens of Python from a short prompt. All hit the length limit. These are baseline burst rates, including the wait for the first token. No program was graded in this test.

| Simultaneous requests | Total output, tok/s | Average share per client, tok/s | p95 first token |
| ---: | ---: | ---: | ---: |
| 1 | 189.0 | 188.96 | 0.106 s |
| 8 | 521.0 | 65.13 | 0.288 s |
| 16 | 691.2 | 43.20 | 0.421 s |
| 32 | 908.1 | 28.38 | 0.517 s |
| 64 | 1,254.1 | 19.60 | 0.879 s |
| 80, follow-up | 1,346.1 | 16.83 | 1.033 s |
| 128 | **1,520.5** | **11.88** | 1.530 s |

Each row gives medians over three waves. The fastest individual wave reached **1,548.4 aggregate tok/s**. The benchmark asks for zero errors, p95 first token below two seconds and at least 15 tok/s per client on average. **80** was the highest tested level that passed all three times. At 96 it passed once, and at 112 and 128 it failed every time. The limit was per-client speed. This does not establish how many long coding sessions the system can sustain.

Bonelli’s [Pico TP4 Speed run](https://github.com/bonellisystems/DeepSeek-V4.1-1214-Flash-Pico-4x-DGX-Spark/blob/2a311a74c6ad9f1a6c63ae8714424fdcc6475b14/results/wave4_ratchet/conc_off_w4_champ.json) reported 159.5 tok/s solo and 2,512.3 at 128. Our solo result was higher and our high-load result was lower. The four-node run used different clocks, precision, expert selection, speculative decoding and networking. It cannot isolate the effect of adding machines. [Full comparison](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/baseline/README.md) · [All short bursts](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/baseline/waves.csv) · [Context and prefill](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/baseline/prefill.csv)

## Setup and evidence

Eight 128 GB Lenovo ThinkStation PGX systems with GB10 ran TP8 over switched 200 Gb/s RoCE. CPU and GPU caps were 2 GHz, KV cache 6 GiB per rank and the available-memory floor 8 GiB per machine. The official [1214 checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) used its original FP8/FP4 weights. The engine was patched vLLM `0.29.1rc1.dev187+gaf1c01499` based on [spark-ds41f-1107](https://github.com/christopherowen/spark-ds41f/tree/759419e964f76b9df154a9828ebe1dd3760687a4/releases/spark-ds41f-1107), with 1214 tokenizer and grammar changes, a 131,072-token window and adaptive DSpark with five draft positions. Hermes used a separate client, temperature zero, thinking off and natural stops.

The eight-hour window covered 5,189 worker attempts in 70 completed sets of conditions, including 608 primers. Eleven attempts from two interrupted sets are recorded separately. The serving process stayed up. The lowest available memory on any serving node was 10.85 GiB, with zero serving-node swap-outs. The messaging gateway restarted twice. A swap-out on the separate controller stopped one GPU test. The original Hermes path finished the final replay 8/8 with one save each and 66,048 opening tokens reused per worker. **No experimental client or GPU change was deployed.**

[Verification script](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/verify.py) · [Setup and data guide](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/README.md) · [Service record](https://github.com/jlacroix82/local-ai-lab/blob/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19/followup/service.md) · [All benchmark files](https://github.com/jlacroix82/local-ai-lab/tree/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f/data/deepseek-1214-project-cache/2026-12-19) · [Evidence commit](https://github.com/jlacroix82/local-ai-lab/commit/c0d8f6cc372e4c7a883bc03e88ca2db46aa0dd9f)
