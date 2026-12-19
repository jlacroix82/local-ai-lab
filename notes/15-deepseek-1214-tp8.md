# Eight Sparks sustained 832.8 tok/s. How fast was each user?

Measured December 14–15, 2026 · Lab Note 15 · Run `2026-12-15-tp8`

I started with eight requests and kept adding more until I had 128 running at once. Total output climbed from **267.3 to 832.8 tokens per second**. Each person saw the other side of that trade. Their median speed went from **33.87 to 6.50 tok/s**.

The most useful change for my coding agents was where I put the files in the prompt. That saved about 32 seconds getting to the first tool call.

![Eight concurrent requests through 128, with mixed throughput, short coding waves, per-user speed and first-token delay](../media/deepseek-1214-tp8/throughput.png)

**[December 18 follow-up](#december-18-follow-up)** · Eight agents returned to long projects after 32 other sessions. The next eight checked fixes took 10.04 seconds with 6 GiB of cache per machine, down from 72.29 seconds with 2 GiB.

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

I used the [official DeepSeek V4.1 Flash 1214 revision](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) on eight 128 GB GB10 systems, tensor parallelism across all eight, two logical RoCE paths sharing one physical 200 Gb/s switch port per node and CPU/GPU caps of 2 GHz. The runtime was a locally adapted 1107 vLLM build with 1214 tokenizer and grammar changes, 4 KiB pages, device-resident Engram, a 131,072-token context ceiling, 8,192 batched tokens and 2 GiB KV per rank for the scaling runs. The speed tests used greedy decoding with thinking off. Each startup passed 20 protocol and 24 independent association checks.

All 12,063 mixed requests across the main runs and shorter screens finished without a request error. Both rails carried traffic on every rank. Packet sequence counters rose, and I haven't isolated their effect on throughput. Peak GPU and board sensor readings were 69°C and 72.5°C. No node crossed the 8 GiB floor. The 128-client test used short requests. It doesn't establish 128 simultaneous full-length sessions.

[Evidence packet and verification script](https://github.com/jlacroix82/local-ai-lab/tree/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8) · [Chart data](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/chart.csv) · [All DSpark comparisons](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/verification.csv) · [Checked work](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/checked-work.csv)

## December 18 follow-up

If your agents rotate between large projects, an extra 4 GiB of cache per machine can save a full reread. After 32 other sessions, **eight Hermes agents finished their next tested fixes in 10.04 seconds, down from 72.29 seconds**. Immediate repeats took about 10 seconds either way. For one active project I’d save the memory.

Measured December 17–18, 2026 · Run `2026-12-18-hermes` · [Evidence and reproduction](https://github.com/jlacroix82/local-ai-lab/tree/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes) · [Verify the tables](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/verify.py)

![Eight agents completed a changed issue in 72.29 seconds at 2 GiB and 10.04 at 6 GiB. Immediate replays took 9.83 and 10.01 seconds.](../media/deepseek-1214-tp8/hermes-repositories.png)

### What the agents actually fixed

I introduced four one-line regressions in [Sonar](https://github.com/christopherowen/Sonar/blob/d430736ed3af6821bf131b711add441b155a8d68/sonar/stats.py) and four in [more-itertools](https://github.com/more-itertools/more-itertools/blob/64be96ceb2a6e836f76f069f4a96d2394d59fd0c/more_itertools/more.py). Each worker got a 67,911-token opening with the target functions removed from the source packet. A tool supplied the current issue, broken function and line to replace. The model wrote one line and saved it once. An isolated runner tested the edited package. The agent had to check the result and return the right receipt.

For example, the Sonar bug used population standard deviation for a sample. The five selected upstream tests still passed with that bug. An extra check required a standard deviation of 2 for the values 1, 3 and 5. DeepSeek replaced `statistics.pstdev` with `statistics.stdev` and kept the singleton fallback. [All eight faults and observed replacements](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/seeded-issues.csv)

| Returning with another issue in the same project | 2 GiB per machine | 6 GiB per machine |
|---|---:|---:|
| Openings with at least 64,000 tokens reused | 0/8 | 8/8 |
| Median time to execute the first tool | 44.77 s | 3.08 s |
| Median time to send the passing test result back to the model | 53.14 s | 8.10 s |
| All eight finished, including final receipts | 72.29 s | 10.04 s |
| Same issues replayed immediately, all eight finished | 9.83 s | 10.01 s |

[All 112 attempts](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/repositories-jobs.csv) passed. These were eight seeded issues repeated seven times per setting. I ran 6 GiB first, then 2 GiB. Each row about the changed issue comes from one eight-agent group per setting. Each worker got the next issue from a tool after the unchanged opening. Finding unfamiliar bugs is still an open question.

### When does the extra cache pay for itself?

In a separate test I rotated eight workers through 64 independent long sessions. They fixed a Python percentage calculation and ran five checks. I returned to the oldest group first, with 56 other sessions since its last visit, then the groups with 32 and 16 intervening sessions.

![Cache reuse increased from zero to 16 to 24 of the 24 delayed sessions at 2, 4 and 6 GiB respectively. The oldest jobs benefited only at 6 GiB.](../media/deepseek-1214-tp8/hermes-cache.png)

| Same schedule, eight workers at a time | 2 GiB | 4 GiB | 6 GiB |
|---|---:|---:|---:|
| Delayed sessions with a cache hit | 0/24 | 16/24 | 24/24 |
| Median first tool after 56 other sessions | 43.83 s | 43.66 s | 2.47 s |
| Median first tool on immediate replay | 2.51 s | 2.70 s | 2.83 s |
| Checked jobs per hour, timed groups only | 497 | 581 | 634 |
| Checked jobs per hour including setup and pauses between groups | 397 | 450 | 480 |
| Lowest available memory on any machine in this screen | 14.66 GiB | 12.51 GiB | 10.40 GiB |

Each allocation passed 117/117 jobs including the initial one- and four-worker checks. Hourly rates use the [112 jobs at eight workers](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/elapsed.csv) and depend on that mix of cold and returning work. One ordered run per setting gives a useful comparison, with no precise eviction threshold for other projects.

### Where more memory made little difference

- **Fresh prompts.** The median time to finish eight fresh calculation jobs stayed between 70.66 and 71.05 seconds. [All timed groups](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/waves.csv)
- **Shared files.** With the same project material already cached, eight workers took 11.67 versus 11.68 seconds, 16 took 21.51 versus 20.15 and 32 took 41.61 versus 40.01. Both allocations passed 120/120 jobs including the prime. Each time is the median of two groups. With 32 clients the highest sampled number of requests running together was nine versus ten. Treat small differences as inconclusive. [Worker scaling](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/scaling.csv)
- **Short questions.** While seven agents opened long contexts, the median delay to a visible short answer went from 2.20 to 2.12 seconds cold and from 1.43 to 1.52 seconds warm. Alone it was about 0.07 seconds. All 42 background jobs and 15 foreground checks passed per setting. Each condition ran three times. The foreground wait persisted with both sizes. [Foreground timings](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/foreground.csv)

### A date change erased the benefit

Over two hours, **696/696 jobs passed with one save each** at 6 GiB. They included 524 coding jobs and 172 shipment calculations. All 176 short probes passed. There were 1,916 tool executions and 2,788 model calls. This was repeated work on a single deployment. [Soak totals](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/soak-summary.csv)

All 120 returns with an unchanged opening reused at least 64,000 tokens. Eight returns across midnight reused zero. The only change in those opening requests was the date in the system prompt. Median first-tool time was 2.75 seconds for unchanged openings and 43.81 for those eight. [Paired return checks](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/soak-returns.csv)

I isolated the effect in a separate user message. Changing the date before a long block of text took 7.29 seconds to get the weekday back. Changing it after the text took 0.47 seconds and reused 65,280 tokens. Both orders got the answer right three times. This suggests keeping stable project material ahead of changing details where they belong in the same message. I left the system prompt and the clock alone. [Date test](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/date.csv)

### Deployment and limits

I kept the [official 1214 weights](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe), native FP8 with FP4 experts, and patched vLLM V1 `0.29.1rc1.dev187+gaf1c01499` from [spark-ds41f-1107](https://github.com/christopherowen/spark-ds41f/tree/759419e964f76b9df154a9828ebe1dd3760687a4/releases/spark-ds41f-1107). Eight ThinkStation PGX systems ran TP8 with CPU and GPU caps of 2 GHz, DSpark five-token drafts, prefix caching, 128 slots, thinking off and natural stops. Only the KV allocation changed in the launch plans. The per-request limit stayed at 131,072 tokens.

During the soak, available memory stayed at or above 10.91 GiB on each machine. Peak GPU and ACPI temperatures were 64°C and 67.3°C. There was no swap-out or out-of-memory event. Both links on each machine carried traffic. Packet sequence counters increased, and their performance impact remains unresolved. [Machine and link summaries](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/health.csv)

I chose **6 GiB per machine** with the existing 8 GiB floor. Both starts passed 20 protocol cases, 24 tool-result checks, five tokenizer checks and two jobs through the registered Hermes route.

| Service check | Initial start | Managed restart |
|---|---:|---:|
| Launch to API available | 13 min 08 s | 12 min 58 s |
| Launch to Hermes ready after checks and warmup | 14 min 11 s | 13 min 58 s |
| Separate replay of eight warm jobs | 10.42 s | 10.12 s |
| Lowest available memory on any machine | 10.35 GiB | 10.61 GiB |

On the first start the benchmark controller loaded the wrong foreground test and tried to reuse an existing log name during recovery. The service stayed up. I fixed both issues before the managed restart. Startup is enabled. A physical reboot and multi-day reliability remain untested. [Service checks](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/service.csv)

The nearest outside measurement I found was [DS41-fast on four Sparks](https://github.com/knapcio/ds41-fast/blob/8800bcc7ec42d248ceb8818f7f983deb0df167c6/README.md#multi-turn-prefix-caching). It reports a 64K follow-up with 301 new tokens going from 4,344 to 270 ms to first token. The engine, machine count and timing endpoint differ from the checked jobs here.

## December 19 follow-up

A loaded service can still have to reread a project. [Lab Note 18](18-deepseek-1214-overnight.md#will-my-project-still-be-warm-tomorrow) follows 32 sessions into the next morning and compares three return schedules with 128 other jobs. A separate [scheduling test](18-deepseek-1214-overnight.md) measured the cost of giving one developer the first read.

**Topology correction.** The [December 18 port inventory](https://github.com/jlacroix82/local-ai-lab/blob/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19/topology-dec18.csv) showed two logical paths per machine sharing a single 200 Gb/s switch port. I corrected the description above. All measurements stand as recorded.
