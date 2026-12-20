# After three edits, the latest correction kept eight coding agents moving

Eight Hermes agents changing the same project setting three times waited **21.26 seconds** across three waves when the client kept a stable source snapshot and supplied just the latest approved change. Rewriting the source each time took **108.59 seconds**. An accumulated list of all three changes took 21.87 seconds. The sizeable gain was from preserving the project prefix. The difference between the two ways of sending revisions was small.

Local AI Lab · 19 December 2026 · [First change and chart](../revision/README.md) · [Setup and earlier results](../confirmation/README.md)

## What if the project starts cold?

With fresh workers and an uncached project, an eight-agent team saved **52.6% of active waiting time** by keeping the original project unchanged in the prompt and sending a trusted replacement for the setting that changed. The agents still had to parse the initial project once, repair an arithmetic bug and then update the setting three times. The ordinary chat interface worked for all three representations.

![The initial repair plus three edits took 164.80 seconds with in-place rewrites, 79.11 with a running log and 78.15 with the latest correction](../../../../media/deepseek-1214-project-cache/three-edits.png)

| Four consecutive jobs per worker, C8 | Rewrite the snapshot | Append a log | Keep the latest correction |
|---|---:|---:|---:|
| First repair with startup | 42.38 s | 42.78 s | 42.50 s |
| Three updates with startup | 122.44 s | 35.99 s | 35.66 s |
| All four with startup | 164.80 s | 79.11 s | 78.15 s |
| Opening tokens over 32 attempts | 1,047,528 | 1,048,824 | 1,048,416 |
| Opening tokens outside the reported cache | 998,376 | 268,536 | 268,128 |

These are sums within each trial, then medians over four paired trials. This is a second analysis of the same waves. Each interval starts before the workers launch and runs to the last checked receipt. It excludes idle time and fixture preparation between waves, model boot and any human editing. The model stayed loaded. The first task in each arm had zero reported prefix hits. A block covers eight separate sessions over four waves. The token rows count each job's first request, including the original repair. Subsequent tool turns are excluded from those token rows. A median sum can differ from a sum of medians.

The current correction saved 85.85–89.60 seconds against rewriting in the four trials. The extra benefit over the log is uncertain. With startup included the log finished first in one of the four trials. We also applied this accounting to the separate single-change experiment. The first repair and one change took 85.83 seconds with rewriting and 54.75 seconds with an explicit replacement, a 36.5% median paired reduction. A developer who never returns to a project gets little benefit from this technique.

[Individual trial sums](including-first-job.csv) · [Paired contrasts including the first task](including-first-job-paired.csv) · [Paired contrasts for the changes](history-paired.csv). For the history file, R is a rewrite, A keeps all changes and C keeps the current correction. Minima and maxima describe the observed pairs. They are not confidence intervals.

## Does the model follow the newest value?

The [single-change trial](../revision/README.md) compared exactly one early edit. Here a standard chat worker first repaired the exporter arithmetic, then updated the same six-digit limit three times. The limit appeared about 10% into the original source packet. The values moved up and down. The final one was neither the minimum nor the maximum. Each step reconstructed a clean starting file, and we verified it matched the previous passing file byte for byte. A new worker ran each job on a stable path in an isolated lane. Each arm had an independent prompt cache salt. The model saw about 32K input tokens and used read, save and check tools in a four-turn conversation.

| Representation, eight workers | Three ready waves | Including setup | First tool on third edit | Cached opening on third edit |
|---|---:|---:|---:|---:|
| Rewrite the complete snapshot | 108.59 s | 122.44 s | 20.15 s | 9.38% |
| Append all trusted revisions | 21.87 s | 35.99 s | 1.85 s | 99.09% |
| Keep only the current revision beside the original snapshot | 21.26 s | 35.66 s | 1.77 s | 99.20% |

The table reports medians over four C8 blocks. Each block had three representations of the same three edits. We summed the time to the last receipt in each of the three edit waves per representation, excluding the primer and idle time between waves. Time including setup starts before launching each set of workers. The two revision variants presented identical text at the first edit. Order varied across blocks. Both were tested on the same routes and using matched evaluators. On the third edit, the first-tool number is the median time to the first actual tool across workers, then the median across blocks.

Each of the 288 repeated C8 patch attempts produced the target source and passed the tests, with exactly one save and a correct receipt per job. Another nine changes passed in a single-worker smoke test. The independent reference controls rejected 594 attempts to substitute a prior value across both sizes. These controls are deterministic evaluator checks. They do not represent additional model questions.

This fixture tests one unambiguous setting in a small program with a long source packet. It does not establish safe handling of merges, deletions, untrusted instructions, permissions or secrets. Source revisions must come from a trusted project reader. If the base version, line identity or update order cannot be proved, supply a clean current snapshot. Use a new private cache scope when access changes. A revision placed near the end may also be easier to find than the same value near the beginning.

[Three-edit sessions](three-edits-sessions.csv) · [Each wave](three-edits.csv) · [Health](three-edits-health.csv) · [Checksums](three-edits-checks.csv)

## Which worker goes first?

For a person waiting on a foreground patch, it can help to let some warm workers reach their first tool before releasing a long, cold input. The tradeoff is a later last receipt. All times below include intentional delays, with the same release clock for every job.

| Input per worker | Cold jobs | Foreground first tool, together → staggered | Foreground receipt | Last of eight |
|---|---:|---:|---:|---:|
| 32K | 1 | 2.16 → 1.04 s | 9.30 → 8.36 s | 9.31 → 10.95 s |
| 64K | 1 | 2.49 → 1.14 s | 12.42 → 9.78 s | 14.95 → 16.23 s |
| 128K | 1 | 2.93 → 1.56 s | 12.29 → 11.23 s | 24.37 → 25.01 s |
| 32K | 7 | 3.11 → 0.71 s | 15.26 → 9.58 s | 34.92 → 36.05 s |

With one cold job, the table compares starting all eight with starting the foreground worker and two warm background workers first. The rest start at the foreground tool marker or a 2.7-second deadline. With seven cold jobs, the comparison releases only the warm foreground worker first. We picked the displayed policies after inspecting the four tested policies per scenario. The numbers are exploratory. All 512 timed admission jobs passed. Keep simultaneous admission available for batch work.

DeepSeek suggested two warm background workers while specifying a zero delay for the remaining warm jobs. We measured both readings of its recommendation. In [the results](medians.csv), A releases everyone, B starts two jobs and waits 350 ms for the rest, C releases all warm jobs first, D uses the foreground plus two warm workers on the one-cold panels. On the seven-cold panel D starts two jobs, releases three more at the foreground tool or 2.3 seconds, then the remaining three after 350 ms. The foreground is the first lane. All admission arms used the experimental token route and prepared imports.

## What about starting fresh?

Starting the local tokenizer alongside Hermes reduced its setup overhead. At C8 near 128K, the setup-inclusive medians were 20.00 seconds for chat with prepared imports, 15.97 for sequential tokenizer initialization and 15.01 for parallel initialization. At C1 with a warm 32K project, chat took 6.35 seconds and parallel initialization took 6.89. The six startup panels use six counterbalanced repeats of all three arms, with fresh workers and a warm server cache. A, B, C correspond to those three arms. The last two differ only in when the tokenizer starts.

In a separate all-cold C8 test at 32K, the original chat path took 38.52 seconds after release. Token reuse with early imports took 38.04. Counting startup reversed the order to 42.80 versus 43.94 seconds. The seven cold or mixed panels had four pairs each and 304 timed jobs. Cold means an isolated, unused scope on a running engine. No OS or model caches were flushed. The startup and all-cold panels compare different combinations of client settings.

## Did the speedup last?

Two late warm controls used standard chat with normally launched workers as the baseline. Both ran four pairs at zero temperature and checked the source, tool effects and final receipt. The first-tool and ready columns start at the worker release marker. The last column starts at process launch.

| Workers and trial | First tool | Last receipt, ready | Last receipt with startup |
|---|---:|---:|---:|
| 8 × 64K, start tokenizer after imports | 2.68 → 1.74 s | 8.91 → 7.03 s | 13.21 → 13.30 s |
| 1 × 32K, start tokenizer during imports | 1.49 → 0.71 s | 3.53 → 2.56 s | 6.87 → 6.01 s |

All 72 timed jobs passed. In the first row the candidate won all four ready comparisons but only two with startup. The second row won all four on both clocks. Its control used normal startup. The earlier 6.35 versus 6.89 result used a chat control with imports prepared in advance. Because the benchmark changes both worker launch and transport, reserve the candidate for qualified paths and measure the process lifetime that actual users experience. The 64K repeat used the original control fixtures. The separate [new-task 64K result](../confirmation/README.md) used different functions.

## How we checked the record

The [accounting](coverage.csv) covers 70 completed sets of conditions, 1,111 waves and 5,189 worker jobs. Of these, 608 were cache primers and 4,581 were timed comparisons or follow-up jobs. The count includes repeated tasks, unchanged controls and all arms. We reconciled each saved wave with the original private score and worker receipts. Both [interrupted trials](../confirmation/interruptions.csv) remain separate, including one wrong patch in a primer and one cold opening in a warm trial. The counts exclude canaries, standalone diagnostics, component tests and the final production cache check. They measure test coverage and cannot establish a pass rate on novel projects.

The [offline replay](token-checks.json) re-encoded 128 turns from the 32 near-128K trial sessions in the second task pack. Every locally reused token sequence matched a full local encoding. The lengths also matched server usage across 16,418,220 input positions including repeat history. A separate 32,754-token opening matched the saved server IDs. All 216 permutations of the three top-level fields across three supported function definitions produced the same normalized tool data. The strict parser passed 14 checks on each of Python 3.12 and 3.14, including duplicate arguments, Unicode, malformed tool output and recorded streams. These checks apply only to the three supported tools. The [40-request route comparison](../confirmation/http-comparison.csv) is the separate live check of actual input and output IDs.

## Reproduction notes

Official DeepSeek V4.1 Flash 1214 with mixed FP8/FP4 weights. Patched vLLM 0.29.1rc1.dev187+gaf1c01499, adaptive DSpark at five draft positions. Eight ThinkStation PGX GB10 nodes in switched TP8 over 200 Gb/s RoCE, 6 GiB KV per rank, 131,072-token window. Separate GB10 controller. CPU and GPU limits at 2 GHz. The minimum allowed available memory remained 8 GiB per serving node. No production change. Temperature zero, seed 1234, top-p one and thinking off. The only output limit was the remaining context. Jobs in the completed panels ended naturally.

[Timing and counts](medians.csv) · [Paired startup and foreground differences](startup-and-policy.csv) · [All other wave records](waves.csv) · [Comparisons against A](paired.csv) · [Receipt hashes](receipts.csv) · [Health](guards.csv) · [Encoder statistics](tokenizer.csv)

A positive paired percentage means less elapsed time. Setup is measured from worker launch. Ready time begins at the group release marker. Wall-clock projections in jobs/hour divide checked jobs by the corresponding measured wave intervals. They exclude idle time between trials and do not establish a sustainable production rate. Block zero is an untimed cache primer. The cold and scheduling panels use four paired blocks, so small differences remain uncertain. Longer sessions and multi-file editing remain open questions.
