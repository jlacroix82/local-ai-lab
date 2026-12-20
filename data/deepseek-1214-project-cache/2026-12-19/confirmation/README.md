# Eight tested fixes finished about six seconds sooner on a warm project

A team with eight ready Hermes workers near 128K got the last checked result in **9.48 seconds**, down from **15.86** on a separate set of eight tasks. Including the time to start those workers, the corresponding medians were 15.57 and 20.30 seconds. A one-off 32K job took 7.21 seconds instead of 6.86 when startup counted. Keep the ordinary route available for short, one-off requests.

Client experiment · 19 December 2026 · The live service and normal Hermes client stayed unchanged. No GPU patch contributed to these timings.

![Returning workers and newly started workers on familiar and fresh tasks](../../../../media/deepseek-1214-project-cache/client.png)

## What changed

A fresh worker normally starts Hermes and sends chat messages to vLLM on each of four turns. The experimental worker imports the SDK and conversation code before accepting work. It renders DeepSeek prompts in a private local tokenizer, reuses an unchanged source span on later turns and submits the resulting IDs to the completions interface. Each worker starts with empty local token memory. The server already has its project in the KV cache. The experiment uses a different HTTP interface with a restricted parser for three known tools. It buffers a tool call through the end of the response, checks the arguments and maps it back to a Hermes tool event. It cannot be installed as a general chat replacement.

The [first screen](../screen/README.md) included an arm that always encoded the whole prompt. That arm already produced much of the benefit. For eight near-128K workers it finished in 10.96 seconds, compared with 15.62 in normal chat and 9.98 with reuse. Moving the work and changing the interface matter. The full reduction cannot be attributed to token reuse alone.

## Can the result repeat?

| Workers | Approximate input per worker | Original ready, seconds | Candidate ready, seconds | Median paired time saved | Original with startup | Candidate with startup |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 32K | 3.47 | 2.57 | 25.6% | 6.83 | 7.48 |
| 1 | 64K | 3.91 | 2.85 | 27.0% | 7.37 | 7.65 |
| 1 | 128K | 4.89 | 3.44 | 29.5% | 7.89 | 8.33 |
| 4 | 32K | 5.32 | 4.25 | 20.7% | 8.89 | 9.55 |
| 4 | 64K | 6.19 | 4.74 | 22.9% | 10.16 | 10.21 |
| 4 | 128K | 8.34 | 6.55 | 20.0% | 12.55 | 11.71 |
| 8 | 32K | 7.45 | 5.87 | 21.3% | 11.75 | 11.51 |
| 8 | 64K | 9.06 | 6.98 | 23.0% | 13.48 | 13.13 |
| 8 | 128K | 15.50 | 9.46 | 39.0% | 19.79 | 15.45 |

The trial arm finished first from ready in all **72 paired waves** after selection. These were 624 timed tasks, repeating eight one-line repairs from two projects. In one, Python had to raise a user-supplied exception when an iterable contained more than one element. In another it had to accept complete chunks and reject only incomplete ones. The harness compared the final file tree with the expected repository, ran isolated unit and edge tests, verified the tool-result IDs and required exactly one save and the correct final receipt.

## Does the change transfer?

Eight different one-line CPython problems were frozen before comparing the selected arms. One problem asked the model to restore the Gregorian leap-year rule, another to respect a maximum match count. The model saw a source packet, used read_job to obtain the faulty line, produced a replacement with save_result, asked check_patch to run the sandbox and returned the save receipt. Six or eighteen checks applied to each task. The older and fresh task sets have different difficulty. Compare arms within rows.

| New tasks | Original → candidate, first tool | Original → candidate, last receipt | With startup | Median paired saving from ready |
|---|---:|---:|---:|---:|
| 1 × 32K | 1.43 → 0.99 s | 3.34 → 2.66 s | 6.86 → 7.21 s | 20.1% |
| 4 × 32K | 1.53 → 1.10 s | 5.39 → 4.20 s | 9.60 → 9.58 s | 22.6% |
| 8 × 64K | 2.60 → 1.80 s | 9.24 → 7.10 s | 13.59 → 13.06 s | 22.2% |
| 8 × 128K | 3.05 → 2.59 s | 15.86 → 9.48 s | 20.30 → 15.57 s | 40.9% |

Both arms passed 84/84 timed attempts each, including exact source comparison. The candidate finished first in all 16 paired waves from ready. The [function counts](fresh-functions.csv) are repeated attempts at eight questions. Public standard library material may be familiar to the model. These results have limited power to predict completion rates on unfamiliar applications or open-ended coding tasks. The same opening was repeated after a separate control primer per cell.

## Two failures that changed the interpretation

* One earlier baseline warmup saved a patch that passed the fixture but failed exact source comparison. The logic tried to call the supplied exception. It worked for an exception class and raised TypeError for an existing exception instance. An independent example confirmed the defect. Seven of eight patches in that primer matched. The original attempts remain in [interruptions](interruptions.csv). A separately labelled panel used unchanged criteria.
* The first new-task pair took 3.38 seconds in chat and 5.99 seconds on the proposed path. That path reused zero of 32,754 input tokens. The server orders tool names before descriptions even if the caller supplied the description first. The candidate had preserved the caller's order. That changed 69 prompt IDs despite equal length. The next adapter orders only the three supported function fields and leaves nested schemas alone. Its [40 diagnostic requests](http-comparison.csv) matched both prompt and output token IDs across two request orders, with 32,512 cached tokens for every repeat opening. Those were replay checks without tool execution. The new-task table covers the full rerun after correction. This post-selection repair means the new-task pack is no longer an untouched final validation. No failures have been converted into wins.

## Conditions and data

Official DeepSeek V4.1 Flash 1214 revision `8108c1f477ea07125394e8be834696f6f9b13cfe` with mixed FP8/FP4 weights. Patched vLLM `0.29.1rc1.dev187+gaf1c01499` from spark-ds41f-1107 with the 1214 grammar and tokenizer changes. Eight ThinkStation PGX GB10 nodes, TP8, switched 200 Gb/s RoCE, TileLang, Sparknet, adaptive DSpark with five draft positions. Context 131,072, 128 slots and 6 GiB KV per rank. An independent PGX ran the client. The 2 GHz CPU and GPU caps, 8 GiB available per serving node, 80°C GPU and 90°C ACPI guards stayed in place.

Temperature zero, top-p one, seed 1234, thinking off. Natural completion within remaining context. Approximate 32K, 64K and 128K refer to targets of 32,768, 65,536 and 128,000 input tokens respectively. Each session has its own salt. No cross-project prefix sharing. Every completed timed confirmation wave reused at least 99% of its opening tokens in aggregate. The controller made no deliberate changes to the OS page cache.

The first tool is median elapsed time to actual read execution across a wave. The last receipt is time from releasing ready agents until the last worker returns and finishes capturing evidence. Startup-inclusive time begins before launching workers. These are client measurements, excluding final process teardown. All include the time until the final receipt where applicable. A paired saving is the median of 100 × (1 − trial / control) in the same block. Its value can differ from a ratio of arm medians. Uncertainty bounds use 4,000 paired-block bootstrap resamples where at least six pairs exist, conditional on these fixtures. They do not describe general coding accuracy.

[Wave results](waves.csv) · [Paired differences](paired.csv) · [Last worker timeline](last-worker.csv) · [Client encoding](tokenizer.csv) · [Health](guards.csv) · [Receipt hashes](receipts.csv) · [GPU and controller study](components.md)

Panel families are init for preimports, idx for source preparation, fact for combinations, confirmb for repeat confirmation and freshb for the corrected new-task test. In the combinations, A is chat, B is token reuse, C is preimports alone and D combines the two. In confirmation A is ordinary chat and B combines the changes. Block zero is a separate warmup. In the last-worker timeline, request intervals include any adapter work and network handling. The test return interval includes the sandbox. The timeline adds to each last receipt before taking any medians.
