# Testing on save took NemoChonk from 0 to 16 verified repairs

If your coding agent writes a good patch but skips the tests, run them when it saves. On one ThinkStation PGX, NemoChonk wrote the same correct patches both ways. Automatic verification took completed jobs from 0/16 to 16/16 on eight fixes run twice.

[Explore the interactive comparison](https://jlacroix82.github.io/local-ai-lab/one-vs-eight/) · [Download the CSVs](https://jlacroix82.github.io/local-ai-lab/one-vs-eight/benchmarks.zip) · [Read the scoring rules](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/README.md) · [View both scorecard pages](../media/one-vs-eight/scorecard.pdf)

![Checked job outcomes with and without testing at save time on the same eight-agent repair workload](../media/one-vs-eight/hermes.png)

**Measured on 20 December 2026** · Lab Note 20 · Run `one-vs-eight-20261220` · [Evidence at `24ff86bc3b`](https://github.com/jlacroix82/local-ai-lab/tree/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20)

**For eight agents working on a familiar project, I would keep DeepSeek TP8.** It completed every measured repair under both policies and finished each repeat in about nine seconds. On one machine, the NemoChonk setup was useful for these narrowly checked edits once the tool ran the tests. I would still validate every argument on mixed tasks. The trials repeated eight bugs twice per arm, so the result says little about new repositories.

## What counts as finished?

Eight real Hermes workers got separate copies of a project and an injected bug each. In one, a leap-year check mishandled century years. The agent had to read its assignment, save a replacement line once, check it against hidden tests that distinguish 1900 from 2000, then return the exact receipt. The harness checked the file, arguments, call IDs and final reply. We also tested saved files independently afterward, including patches the agent never tested itself.

* **Agent asks (A).** A code change needs an explicit and successful `check_patch` call from the agent.
* **Test on save (B).** The harness runs the same tests at the write and withholds the receipt on failure. If the agent asks for a test, the tool returns the cached outcome. The original steps column still requires the explicit request. The completed column credits the verified save if that request was the only missing step.

| Serving profile | Who tests? | Correct files | Original steps | Completed | Wave total (s) | Jobs/h | First tool (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | Agent asks | 13/16 | 9/16 | 9/16 | 127.9 | 253.2 | 41.11 |
| Qwen4 | Test on save | 15/16 | 10/16 | 12/16 | 290.4 | 148.8 | 19.95 |
| NemoChonk | Agent asks | 16/16 | 0/16 | 0/16 | 127.5 | 0.0 | 13.73 |
| NemoChonk | Test on save | 16/16 | 0/16 | 16/16 | 100.6 | 572.7 | 13.43 |
| DeepSeek | Agent asks | 16/16 | 16/16 | 16/16 | 17.8 | 3,241.4 | 2.65 |
| DeepSeek | Test on save | 16/16 | 16/16 | 16/16 | 18.4 | 3,130.7 | 2.59 |

**NemoChonk never requested a test in either arm.** All 32 saved patches passed the independent audit. For each of the eight issues, the saved line was identical across all four visits. In the assisted arm each write triggered a real test, and the agent returned the correct receipt. This improved the workflow without changing the model. The two assisted waves took 49.89 and 50.68 seconds.

For Qwen4, 10 of the 12 assisted completions included an explicit test call. Only two needed the extra credit. The assisted waves took longer, so the job rate fell despite more completions. DeepSeek already requested the checks on every repair. Its small timing difference does not justify a speed claim.

Each arm ran the same eight CPython 3.12.3 fixes twice, after a practice wave, in A–B–B–A order. **16 attempts per arm cover eight distinct issues.** Each opening used the same 64K-class project text across deployments. Time starts when workers are released. Jobs per hour counts completed workflows divided by total active wave time, failures included. First tool is the median delay among jobs reaching a tool. These are extrapolations from short windows. See [each wave](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/hermes-waves.csv), [startup-inclusive rates](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/hermes.csv) and [every attempted repair](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/hermes-cases.csv).

### Will my first project take nine seconds?

The practice wave was the first full visit to these eight repair tasks in this comparison. The service itself was already running. Repeats started with different amounts of reusable history on each deployment. Here the two testing policies are pooled only to show the range across all four repeated visits.

| Profile | Visit | Seconds per wave | Reused % | Coverage | First tool (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | First | 125.75 | 0.50 | 7/8 | 119.06 |
| Qwen4 | Repeats | 45.06–169.91 | 62.44 | 30/32 | 34.42 |
| NemoChonk | First | 283.51 | 0.00 | 8/8 | 253.09 |
| NemoChonk | Repeats | 47.53–79.97 | 96.04 | 32/32 | 13.68 |
| DeepSeek | First | 66.85 | 2.78 | 8/8 | 41.30 |
| DeepSeek | Repeats | 8.75–9.22 | 99.67 | 32/32 | 2.65 |

Coverage counts opening requests with reported cache usage. Reuse divides cached opening tokens by total opening tokens on those requests. A timeout can leave no cache information. A large difference in cache reuse makes these results a comparison of how complete systems behave on returning work. It prevents an inference about raw compute speed alone.

### What did the failures cost?

| Profile | Who tests? | Median pass (s) | Output tokens | Tokens/pass | Group s/pass | Queue misses | Length stops |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | Agent asks | 82.72 | ≥ 1,062 | ≥ 118 | 14.22 | 2 | 0 |
| Qwen4 | Test on save | 114.06 | 34,542 | 2,878 | 24.20 | 0 | 1 |
| NemoChonk | Agent asks | — | 600 | — | — | 0 | 0 |
| NemoChonk | Test on save | 49.28 | 600 | 38 | 6.29 | 0 | 0 |
| DeepSeek | Agent asks | 8.46 | 1,684 | 105 | 1.11 | 0 | 0 |
| DeepSeek | Test on save | 8.69 | 1,684 | 105 | 1.15 | 0 | 0 |

Median pass covers successful jobs only. Group seconds per pass divide the entire group time by successes, including failures. A dash means there were no passes. A ≥ indicates missing usage. The runner requested natural completion. Server limits can still interrupt a turn. One Qwen4 tool call used the full 32,768-token allowance. The worker recovered and saved a passing file, but the interrupted call broke the required call history. [See per-turn stops and usage](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/hermes-turns.csv).

### Can a single PGX take eight long jobs?

The Qwen4 practice burst lost a request to the server's admission timeout. Eight separate opening prompts would use about 545K tokens before reuse and output. That exceeds this profile's 524,288-token shared pool if those prompts need independent storage. A configured eight-slot limit alone cannot guarantee eight long requests get admitted.

| Arrival order | Queue misses | Correct files | Passes / 8 | Time (s) | Jobs/h | First tool (s) | Cache hit % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Eight at once | 1 | 7 | 6 | 83.81 | 257.7 | 73.46 | 40.3 |
| Four then four | 0 | 7 | 6 | 43.63 | 495.1 | 8.83 | 79.0 |
| Four then four, reversed | 0 | 7 | 6 | 65.45 | 330.0 | 56.51 | 65.9 |
| Eight again | 1 | 7 | 6 | 42.23 | 511.5 | 35.64 | 71.7 |

Both split runs avoided the queue timeout. Each eight-at-once run lost one request in the queue. All four groups still finished six jobs. The final eight-at-once attempt was the fastest. Splitting gave the server a chance to start all eight and did not establish a speed advantage.

The second group waited for the first to finish. All waits and preparation of the second group count. Both orders used automatic testing. Cache percentages cover openings with reported usage. Reuse changed with order, so the test does not isolate a cache or scheduling effect. This follow-up stays outside the main rates. [Group results](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/admission.csv) · [Job results](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/admission-cases.csv).

### What happened with orders and code together?

Each arm had one separate eight-job wave with four percentage fixes and four order updates. One test requires integer truncation so two approvals out of three return 66. An order needs a total of 272 and exact preservation of a Unicode delivery field. The code check only applies to patches.

| Profile | A correct | A complete | A time (s) | B correct | B complete | B time (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | 1/8 | 0/8 | 38.2 | 5/8 | 0/8 | 15.9 |
| NemoChonk | 8/8 | 2/8 | 318.3 | 8/8 | 4/8 | 78.1 |
| DeepSeek | 8/8 | 8/8 | 17.1 | 8/8 | 8/8 | 9.9 |

DeepSeek completed both mixed groups. Qwen4 lost six requests in the control group to queue timeouts. Automatic testing coincided with five independently correct artifacts, but the action sequences still failed. NemoChonk completed 2/8 with explicit checks and 4/8 with automatic checking. NemoChonk saved all eight artifacts correctly in each arm. On the four code jobs it asked for the check before it saved, which violated the required sequence. One visit per arm cannot separate an intervention from reuse on the second visit.

**Two misses came from an interaction with Hermes.** Near its time limit, Hermes appended a runtime notice to three tool results during NemoChonk’s first mixed visit. The call IDs, arguments and returned JSON matched. Our strict matcher rejected the added text. Two otherwise successful orders lost credit, and the third case already had a step-order error. Ignoring only the notice would put that arm at 4/8 instead of 2/8. We kept the original scores. See the [notice audit](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/notice-audit.csv).

For continuity with the existing harness, mixed waves end at worker exit. Repair waves end at the last result. Compare rows within each workload.

## How often did an answer meet the contract?

![Results by reasoning, math, coding, tool use and long-context accuracy, plus single-user timings](../media/one-vs-eight/quality.png)

| Profile | Reasoning | Math | Code | Tools | Inventory | Total | Output tokens | Group s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | 2 | 0 | 10 | 7 | 0 | 19/50 | 5,713 | 96.5 |
| NemoChonk | 5 | 3 | 8 | 3 | 0 | 19/50 | 1,491 | 95.2 |
| DeepSeek | 5 | 5 | 10 | 10 | 1 | 31/50 | 2,269 | 36.7 |

There were ten tasks per category and one attempt each. **150/150** attempts had a regular final stop across all three profiles. Exact format matters. Qwen4 gave the right fraction, 5/14, inside an explanation on a math problem that required just the number. This test counts that as a miss. The code section checks small Python expressions against boundary cases. It does not establish repository-level coding ability. The duration includes misses. Some accuracy runs overlapped on separate GPUs.

### A formatting instruction can break a working tool

| Profile | Direct / 50 | With rule / 50 | New passes | Lost passes | Tools before / 10 | Tools after / 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | 19 | 27 | 14 | 6 | 7 | 2 |
| NemoChonk | 19 | 19 | 4 | 4 | 3 | 4 |
| DeepSeek | 31 | 29 | 1 | 3 | 10 | 10 |

The follow-up asked for exactly the requested final value, omitting Markdown and explanations. Qwen4 returned the right stored state on five cases but wrapped the receipt in a JSON object. The caller needed the bare string. DeepSeek gained one inventory pass and lost three other passes. This exploratory second pass never replaces the direct score. The first DeepSeek follow-up stopped on item 41 because our input checker looked in the wrong message after we added a system instruction. We kept [all 41 attempts](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/interrupted.csv) outside the comparison, fixed the checker and repeated the full set.

[Case outcomes](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/quality-cases.csv) · [Gains and regressions](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/paired.csv) · [Tool effects](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/tools.csv) · [Fixtures and tests](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/pilot/quality_cases.py)

### Public question sets and tool protocol

| Profile | ARC-Challenge | GSM8K | Protocol | Call association |
| --- | ---: | ---: | ---: | ---: |
| Qwen4 | 10/20 | 2/20 | 20/20 | 24/24 |
| NemoChonk | 19/20 | 3/20 | 18/20 | 24/24 |
| DeepSeek | 19/20 | 13/20 | 20/20 | 24/24 |

Each public slice used 20 questions, once, thinking off. The science questions were selected by topic. The math set used the first 20 test questions. Only a letter or an exact number earned credit. These are local instruction-following checks and carry no official leaderboard score. The data sources are [ARC-Challenge](https://huggingface.co/datasets/allenai/ai2_arc/tree/210d026faf9955653af8916fad021475a3f00453) and [GSM8K](https://github.com/openai/grade-school-math/tree/3101c7d5072418e28b9008a6636bde82a006892c). See [individual protocol and call checks](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/protocol.csv).

NemoChonk on Tandem flattened a nested list and inserted extra characters into a Unicode string in two forced echo calls. The 24 association checks passed. They test a different property. I would keep a validator in front of any tool that writes state. See the [expected and received arguments](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/protocol-differences.csv).

## Can I trust a balance from a long project?

Each task required following a request to the newest item assignment and its bin, calculating the available stock and returning all three record IDs. Each cell reads **strict JSON / last complete object / checked calculation**, each out of ten, then the approximate prompt tokens. Across a row all models got the same bytes. Only Qwen4 ran the extra 4,500-record anchor.

| Records | Qwen4 | NemoChonk | DeepSeek |
| --- | ---: | ---: | ---: |
| 512 | 0 / 9 / 10 · 14.7K | 0 / 0 / 10 · 9.0K | 1 / 1 / 7 · 9.0K |
| 1,900 | 0 / 8 / 9 · 54.1K | 0 / 0 / 7 · 33.0K | 0 / 0 / 6 · 33.0K |
| 3,800 | 0 / 4 / 10 · 108.2K | 0 / 0 / 8 · 66.0K | 1 / 1 / 5 · 65.9K |
| 4,500 | 0 / 3 / 7 · 128.1K | — | — |
| 7,460 | 0 / 1 / 4 · 212.3K | 0 / 0 / 4 · 129.4K | 0 / 0 / 2 · 129.4K |

On task `5-01`, 27 units on hand minus six held and 20 requested leaves **one**. All three cited the correct records. Qwen4 included 1 in a code block with extra text. NemoChonk returned 4 and DeepSeek returned −13. A parser alone would fix only the first reply. Across the ten 512-record tasks, NemoChonk gave the right references and bin every time and got every balance wrong.

The second score extracts the last parseable flat JSON object from the same response. The third checks the cited records, revision and bin and recalculates the balance in software. These are diagnostic rescoring methods. The software did the arithmetic for that last score. [All replies by case](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/ledger.csv) · [Calculation code](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/calculator.py).

### On DeepSeek, extra thinking was worth testing

| Records | Thinking | Exact passes | Median s | Output tokens | Total reused tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| 512 | Off | 1/10 | 1.76 | 350 | 0 |
| 512 | Low | 10/10 | 2.64 | 2,561 | 0 |
| 7,460 | Off | 0/10 | 14.79 | 350 | 30,720 |
| 7,460 | Low | 9/10 | 16.85 | 4,248 | 0 |

At roughly 129K tokens, low effort got nine exact replies where the original run got none. The remaining reply had the right balance and bin but cited D002298 instead of D000298. The run reported 3,943 reasoning tokens across those ten tasks. The follow-up used the same questions once after seeing the original results. Cache hits and order differ, and the small sample does not establish a general improvement. [Full ledger comparison](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/inventory.csv).

## How quickly did each server respond?

| Profile | C1 input | First (s) | Replay (s) | Reused | Input/s¹ | Decode tok/s | C8 first (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | 32,740–32,741 | 8.169 | 0.084 | 32,734 | 4,008 | 125.5 | 64.45 |
| NemoChonk | 30,641–30,645 | 14.203 | 1.339 | 28,672 | 2,158 | 41.3 | 114.75 |
| DeepSeek | 31,375–31,379 | 3.722 | 0.334 | 31,232 | 8,429 | 168.6 | 18.80 |

¹ Client-observed input tokens per second divide prompt length by time to first generated fragment, including queueing and initial decode, for confirmed zero-token cache hits. Same Python source, three distinct first passes, one exact replay of the first, one eight-way burst. First-token columns are median seconds. Native input lengths differ across tokenizers. Single-user decode counts output after the first token. The speed lane allowed 128 output tokens. DeepSeek's eight long-request streams did not all overlap during generation. The client offered eight requests together. It would be misleading to label that wave eight-way simultaneous decode.

| Profile | Text | Solo decode | C1 group | C4 group | C8 group | C8 per stream¹ | C8 group range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen4 | Code | 107.4 | 102.4 | 181.0 | 286.2 | 43.8 | 265.1–315.3 |
| Qwen4 | Prose | 78.4 | 75.7 | 145.4 | 187.5 | 26.0 | 185.7–189.5 |
| NemoChonk | Code | 58.7 | 56.1 | 103.6 | 145.7 | 19.9 | 140.4–145.9 |
| NemoChonk | Prose | 42.2 | 40.8 | 97.6 | 128.3 | 17.1 | 124.8–129.8 |
| DeepSeek | Code | 163.2 | 150.9 | 283.6 | 410.4 | 58.4 | 397.7–411.9 |
| DeepSeek | Prose | 90.4 | 86.5 | 191.4 | 271.6 | 37.2 | 270.7–275.8 |

Short code and prose, three waves at each level, 256 output tokens allowed per request. All rates in tok/s. **Group** includes prefill and queueing from first send to last finish. ¹ Per stream is the median decode rate during generation, excluding first-token delay. 288/288 requests across both speed lanes ended at their cap. A partial answer here earns no credit as a patch. Check [summary rates](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/speed.csv), [overlap by wave](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/speed-waves.csv) and [timing per stream](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/speed-requests.csv).

### Outside reference

An [Infernix operator](https://forums.developer.nvidia.com/t/qwen4-35b-a3b-on-one-dgx-spark-agentic-quality-vs-speed-for-vllm-nvfp4-velogb10-0-8-3-and-infernix/391526) reported 124 tok/s at 32K using book text and forced generation. [Tandem's H2 recipe](https://github.com/TandemLLM/TandemEngine/blob/eb28225e400673877c1eda23f6220dd31276de59/docs/nemochonk-nano-95b-a7b.md) reports 70.5 tok/s greedy and 180.6 tok/s eight-way wall-clock. Prompts, model options, clocks, cache behavior and timing rules differ. Neither is a matched comparison of these Hermes tasks.

## Which configurations ran?

![Profile strengths, limitations, build identities, output tokens and elapsed time](../media/one-vs-eight/conditions.png)

* **Machines.** Lenovo ThinkStation PGX, GB10 with 128 GB unified memory each, CPU and GPU capped at 2 GHz. The one-machine servers ran in turn on the Hermes client. DeepSeek used a separate eight-machine tensor-parallel group with two switched 200 Gb/s RoCE rails per rank. These compare deployments. Hardware, engine and weights all change.
* **Qwen4-35B-A3B.** NVFP4 FastQ-RHT16 on Infernix `5ce1337`, 262,144 context, eight slots, INT8 KV, automatic MTP and n-grams. Vision loaded but unused.
* **Mistral NemoChonk Nano 95B-A7B Preview.** MXFP4 experts with EXL3 H2 overlay, 5-bit output head, TandemEngine 0.23.1 `eb28225`, pooled KV, 2 GiB cache budget, eight slots, 131,072 context and MTP with 49,152-row NVFP4 draft head. Vision disabled.
* **DeepSeek V4.1 Flash 1214.** [Native FP8/FP4 checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe). Patched vLLM `0.29.1rc1.dev187+gaf1c01499`, spark-ds41f-1107 with 1214 template and parser changes, TileLang, Sparknet and adaptive DSpark up to five positions. 131,072 tokens per request, 6 GiB KV per rank. We verified the two image identities present across eight ranks.
* **Hermes.** Commit `6da9364`, separate worker profiles, original project openings and matching tools. Temperature 0, top-p 1, seed 1234, thinking requested off except for the named follow-up. Timed speed and job comparisons ran serially. No model weights or production routes changed. See [reasoning and length signals](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/reasoning.csv) for what each API actually reported.

The single-machine host reached a minimum of **29.99 GiB available**. The lowest of the eight serving ranks reached **13.69 GiB**. The per-machine floor was 8 GiB. GPU and ACPI readings peaked at 63 °C and 68.8 °C. Observed swap-out across all hosts was 88.73 MiB. 16/16 rails carried traffic both ways. Packet sequence counters moved. The measurements do not establish the effect on latency. No TP8 engine preemption was observed in the logged test windows.

Qwen4 was restored and its replay reused 4,064 input tokens. The recovery watcher logged a redundant stop attempt after the trial had exited. The primary restore and the independent checks succeeded. The original DeepSeek TP8 service stayed online. Two final eight-job health waves passed with one save each. Each DeepSeek replay reused at least 66,048 input tokens. These health checks are outside the comparison.

[Version and weight identities](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/identities.csv) · [Resource samples by device](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/health.csv) · [Rail counter changes](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/rails.csv) · [TP8 accounting](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/tp8-window.csv) · [Restoration checks](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/post-checks.csv) · [Recalculate totals](https://github.com/jlacroix82/local-ai-lab/blob/24ff86bc3be678ebf50c9c2d23251ea549190119/data/one-vs-eight/2026-12-20/verify.py)
