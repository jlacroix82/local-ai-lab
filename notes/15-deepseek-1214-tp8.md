# Eight Sparks sustained 832.8 tok/s. How fast was each user?

Measured December 14–15, 2026 · Lab Note 15 · Run `2026-12-15-tp8`

I started with eight requests and kept adding more until I had 128 running at once. Total output climbed from **267.3 to 832.8 tokens per second**. Each person saw the other side of that trade. Their median speed went from **33.87 to 6.50 tok/s**.

The most useful change for my coding agents was where I put the files in the prompt. That saved about 32 seconds getting to the first tool call.

![Eight concurrent requests through 128, with mixed throughput, short coding waves, per-user speed and first-token delay](../media/deepseek-1214-tp8/throughput.png)

**December 15 follow-up.** I used the same eight Sparks for the [747, locomotive and ChartQA tests](16-deepseek-1214-visuals.md). You can [inspect the original models in 3D](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-visuals/).

## What changed at the same load?

I kept all 128 slots and the same five DSpark draft positions. I only changed how much work the scheduler assumes it costs to verify another draft token. A lower value makes it more willing to check extra proposals.

| At 128 active requests | Default 0.035 | Lower 0.020 | Higher 0.055 |
|---|---:|---:|---:|
| Five-minute mixed output, tok/s | 804.6 | **832.8** | 790.1 |
| Median time to finish 256 tokens | 41.43 s | **40.06 s** | 42.20 s |
| p95 first-token wait | 870 ms | 902 ms | **862 ms** |
| Short code wave, tok/s | 1,229.7 | **1,233.4** | 1,222.0 |
| Passing Python solutions | 161/164 | 161/164 | 161/164 |

The lower setting produced more tokens per step, 226.9 versus 215.9, even though it ran fewer steps per second. That gave me **3.5% more mixed throughput**. The gain on short code was just 0.3%, inside the variation between waves. Each setting got one startup. Independent repeats would be needed to establish how much survives a restart.

The speed tests used a fixed amount of work. Mixed traffic used 256 output tokens per request and a fresh cache salt. The coding figure is the median of three synchronized waves capped at 512 tokens each, including prefill. The 16 code prompts repeat with distinct tags at higher concurrency. Every capped coding answer in the two alternative runs matched its control across C96, C112 and C128, 1,008 per setting.

## What I'd use for Hermes

Eight workers had the same 64K repository packet. With a different job ID near the beginning of each prompt, the server had to read most of the files again. I put the files first and each assignment last. Each worker kept separate files, tools, tests and saved state.

| Eight workers | Opening tokens reused | Median first tool | All eight finished |
|---|---:|---:|---:|
| Job ID first | 3.2% | 41.37 s | 68.14 s |
| Shared files first | 84.4% | 9.59 s | 16.91 s |
| Warm replay | 99.7% | 2.70 s | 10.02 s |

These are medians across five launches with fresh workers. Within each launch the order was fixed. The shared fixture used the same displayed path and explicit receipt instructions for both layouts. All 424 attempts passed, including 212 tested patches. The original control prompts passed 63/68. Five patches passed their tests but returned JSON when I asked for a plain receipt. Every attempt across both sets saved exactly once.

I'd start at eight workers when I'm waiting for a response. For a backlog, 16 and 32 workers both reached about 3,360 successful jobs/hour when normalized from short warm waves. At 16 the median first tool arrived in 3.69 seconds, compared with 6.47 at 32. Repeated small jobs over shared files favor caching. This doesn't predict an hour of unrelated engineering work. In the 64-worker wave, only ten model requests overlapped at peak.

For older sessions I would spend the memory differently. I filled the server with 64 distinct 65K prompts in groups of eight. With 64 slots, increasing KV from 4 to 8 GiB per GPU cut the median first-token wait for four untouched older sessions from **19.04 to 0.85 seconds**. The larger cache left 10.55 GiB available on the tightest machine. I didn't combine it with the 128-slot configuration.

## Checked coding and outside comparisons

The [HumanEval](https://github.com/openai/human-eval/tree/b9453e8f1865df0a0057a1383767caa400acfbcf) problems ran to natural completion through a local chat harness. All five runs produced the same 164 answers, including the same three failures on nested brackets, whitespace and digit sorting. At the lower cost, generating all 28,000 tokens took 31.79 seconds. Including CPU grading took 46.69 seconds. This is a local coding check with repeated prompts.

I matched the [Sonar workload](https://github.com/christopherowen/Sonar/tree/d430736ed3af6821bf131b711add441b155a8d68) from Christopher Owen's earlier 1017 runs. At C8, C16 and C32 I got 267.3, 342.1 and 435.8 tok/s. His [C8 and C16](https://github.com/christopherowen/spark-ds41f/tree/759419e964f76b9df154a9828ebe1dd3760687a4/manifests/suites/2026-12-09-spark-ds41f-1209-tp8-switched) and [C32](https://github.com/christopherowen/spark-ds41f/blob/759419e964f76b9df154a9828ebe1dd3760687a4/manifests/suites/2026-12-09-spark-ds41f-1209-tp8-switched-c32/c32.json) results were higher at 316.5, 398.7 and 528.1. The checkpoint, runtime and host configuration differ. I don't have a matched outside comparison at C128.

## Setup and evidence

I used the [official DeepSeek V4.1 Flash 1214 revision](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) on eight 128 GB GB10 systems, tensor parallelism across all eight, two 200 Gb/s RoCE rails per node and CPU/GPU caps of 2 GHz. The runtime was a locally adapted 1107 vLLM build with 1214 tokenizer and grammar changes, 4 KiB pages, device-resident Engram, a 131,072-token context ceiling, 8,192 batched tokens and 2 GiB KV per rank for the scaling runs. The speed tests used greedy decoding with thinking off. Each startup passed 20 protocol and 24 independent association checks.

All 12,063 mixed requests across the main runs and shorter screens finished without a request error. Both rails carried traffic on every rank. Packet sequence counters rose, and I haven't isolated their effect on throughput. Peak GPU and board sensor readings were 69°C and 72.5°C. No node crossed the 8 GiB floor. The 128-client test used short requests. It doesn't establish 128 simultaneous full-length sessions.

[Evidence packet and verification script](https://github.com/jlacroix82/local-ai-lab/tree/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8) · [Chart data](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/chart.csv) · [All DSpark comparisons](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/verification.csv) · [Checked work](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/checked-work.csv)
