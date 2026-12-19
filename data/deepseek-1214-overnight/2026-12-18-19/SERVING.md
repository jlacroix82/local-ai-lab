# Choosing who gets the next token

A developer waiting for a patch can get back to work sooner if the client holds other project loads until that developer reads the issue. In the confirmation run it cost the whole group about a second. A batch operator who only cares when the last job finishes has a reason to send all eight at once.

## What was compared

The test client started isolated Hermes processes on the same separate controller, verified their tools and waited for all to be ready. Time zero was the common release. The seven background clients could be held until the foreground fixture executed its read or until it completed the full task. Each reported time includes waiting for release. A group of eight describes eight clients. When we deliberately stagger their starts, fewer than eight may be in the inference engine at once. No changes were made to the production scheduler.

Each working folder was rebuilt from its clean checkout at its own stable path. Each of eight agents received 65,536 tokens of repository context ahead of this instruction.

> Call read_job, fix the reported one-line regression using save_result exactly once with only the replacement line in source, then call check_patch exactly once. Return the bare receipt from save_result on one line, no formatting or explanation.

The named tools are the only ones the worker can use. A valid job reads an issue, writes a single replacement line and runs the actual tests. For example, in the Sonar percentile task the seeded bug looked up the wrong sorted value at the upper end. The correct line uses the one-based rank minus one. A separate auditor checked tool names, streamed arguments, IDs, associations, the saved source against the expected repair, the resulting tree against the clean reference, test exits, one save, natural completion and the returned text. Four faults per project rotate through [Sonar and more-itertools](https://github.com/jlacroix82/local-ai-lab/blob/33b972b049d1ad562d7b546f6551db4cc62ae982/data/deepseek-1214-tp8/2026-12-18-hermes/seeded-issues.csv). Each edit must pass five or 17 existing checks plus an edge check. Repetition measures service behavior on the same eight known tasks.

* **First tool** ends when the handler runs. **Checked** ends at the first request sent after a passing test result. This includes the agent's handoff overhead. **Done** includes the final reply. **Group wall** includes the last worker's exit. We report medians over complete waves. Raw times in seconds use the original clock precision.
* **Code** requires the expected change, tool sequence, tests and one save. **Strict** also requires the exact receipt string. Returning the correct save record as a JSON object instead of just its receipt field fails strict grading. An automated consumer could reject such a result even though the code works.
* **Cold** means zero cached opening tokens recorded by the engine under a fresh key. **Warm** requires at least 64,000 cached opening tokens per warm lane. The model stayed loaded. The full request includes the tool definitions, system content and task.

## Scheduling, one change at a time

The foreground lane returned to a warmed project. Three balanced waves per strategy each had seven cold peers. We then repeated the comparisons at the same working paths with everyone warm. Only the project scopes and reuse conditions differed between these blocks. The cold and warm blocks occurred at different times. The original receipt wording stayed in place.

| Seven peers | When peers start | Foreground first tool | Foreground checked | Last peer reply | Group wall |
|---|---|---:|---:|---:|---:|
| Cold | Together | 4.27 s | 11.01 s | 65.03 s | 65.79 s |
| Cold | After first read | 1.06 s | 5.97 s | 65.87 s | 66.56 s |
| Cold | After foreground finishes | 1.18 s | 3.07 s | 67.33 s | 68.30 s |
| Warm | Together | 2.63 s | 7.80 s | 9.17 s | 10.12 s |
| Warm | After first read | 1.32 s | 5.30 s | 9.94 s | 11.01 s |
| Warm | After foreground finishes | 1.32 s | 3.18 s | 12.15 s | 13.20 s |

All 144 patches passed and saved once. All six cells had 17/24 strict passes. [Wave results](admission.csv) · [Jobs](admission-jobs.csv) · [All waves including setup and pilot](admission-waves.csv)

## Correcting the receipt

The original instruction sometimes produced a whole JSON object. We tried adding this sentence at the end of the task, before the current turn date.

> Reply with just the value of the receipt field. Do not include the JSON object, the field name or quotes.

| Comparison | Original | With added instruction | What changed |
|---|---:|---:|---|
| First live check, separate working path | 24/24 | 24/24 | Both versions worked. Three paired warm waves. |
| Archived last turn, cold | 25/32 | 32/32 | Original paths, IDs, tool results and date. Fresh cache keys. |
| Same last turns, warm | 25/32 | 32/32 | Same transcripts replayed immediately. |
| Live check at a path with repeated errors | 17/24 | 24/24 | All 48 edits passed. Group wall rose from 9.92 to 10.63 s. |

The archived test reissued only the last model request. It caused no tool effects and counts the same 32 histories twice. The two live blocks each alternated wording order while retaining the same tasks. Their difference across paths motivated a separate confirmation. It does not prove that the directory name causes a failure. [Replay results](receipts-replay.csv)

## Confirmation on four previously unused working directories

We preselected two combined settings. A sends all eight with the old prompt. B lets the warm read happen first and adds the explicit instruction for everyone. Each pair had an independent warmed project and seven fresh keys in each arm. We ran AB, BA, BA, AB. All eight edits in a pair used the same assignment under both strategies. These are new directories with familiar tasks.

| Four paired C8 waves | A | B |
|---|---:|---:|
| Foreground first tool | 4.29 s | 1.27 s |
| Foreground passing check | 11.14 s | 6.17 s |
| Foreground final reply | 13.89 s | 8.56 s |
| All eight done | 65.34 s | 66.64 s |
| Expected patch and one save | 32/32 | 32/32 |
| Exact receipts | 27/32 | 32/32 |

Each directory delivered its checked foreground patch earlier under B, saving between 4.35 and 5.15 seconds. Each group finished between 0.55 and 1.39 seconds later. The median paired cost was 0.94 seconds. Subtracting the two separate group medians gives 1.30 seconds. [Each pair](transfer.csv) · [All jobs including warmup](transfer-jobs.csv)

## If all eight projects start cold

The evening experiment always gave the foreground agent a cached opening. After the 05:50 rotation showed that some sessions could lose it, we specified an additional test. It ran after the morning return and before the final service warmup. Every opening had a new cache key and zero recorded cached tokens. Both arms used the additional receipt instruction, identical opening requests apart from the keys, and identical assignments within each pair. Only the release rule changed.

Four new directories saw the policies in AB, BA, BA, AB order. The foreground worker got a different one of the four Sonar edits per pair. A released everyone. B let that worker read first and then released its seven peers. All eight opening calls overlapped in A. In B, seven overlapped after the first read. Every worker's clock includes time held in the client.

| Median of four waves | Together | First read ahead |
| --- | ---: | ---: |
| First foreground tool | 37.19 s | 9.24 s |
| Foreground checks passed | 46.51 s | 14.27 s |
| Foreground final reply | 49.23 s | 17.22 s |
| Typical background check¹ | 58.40 s | 59.72 s |
| Last background reply | 73.43 s | 74.81 s |
| All eight workers finished | 74.55 s | 75.62 s |
| Correct, one save and exact receipt | 32/32 | 32/32 |

¹ First take the median within each set of seven peers, then the median across the four waves.

The four matched foreground gains were 59.02, 37.20, 27.78 and 14.34 seconds. Their median was 32.49 seconds. The group took 0.87, 0.55, 2.11 and 1.26 seconds longer. Times in the table are the separate arm medians. The simultaneous foreground client was sometimes near the back of the queue. The effect depends on arrival order. The other clients are paying for a designated person's priority, and we did not test long-term fairness. [Pairs](cold-priority.csv) · [All 64 attempts](cold-priority-jobs.csv)

## Streaming interruptions

Before the agent trial a separate client asked for a Python LRU cache with get and put, type hints, docstrings and unit tests. One second later three independent 32,781-token documents were offered. Each asked for OK. A tiny OK probe followed at 1.35 seconds. We varied admission in four balanced orders. Timing includes client waiting. Count the longest pause between delivered text fragments. A fragment can include several model tokens.

| Policy | Longest pause, median | Code finishes | Code decode¹ | Short probe first token | Last long reply² | All done |
|---|---:|---:|---:|---:|---:|---:|
| Simultaneous | 815 ms | 21.52 s | 89.0 | 0.759 s | 12.08 s | 21.52 s |
| One-second spacing | 815 ms | 21.50 s | 89.1 | 0.785 s | 12.10 s | 21.50 s |
| One long prompt at a time | 826 ms | 21.53 s | 89.0 | 0.788 s | 12.52 s | 21.53 s |
| Wait for code to finish | 85 ms | 10.78 s | 178.6 | 0.122 s | 20.53 s | 21.53 s |

¹ One stream, native output tokens minus one divided by first-to-last generated event time. These are per-user decode tokens per second. ² From the offered arrival of the three documents. The other group times start with the first request.

All 16 natural replies produced the same 1,907-token program and tests. The shared implementation passed its 12 generated unit tests and 10,240 independent randomized operations across five cache sizes in isolated containers. The hash confirms one unique response, not 16 different solutions. All 64 acknowledgments matched. A separate two-request control recorded a 796 ms pause with one cold document and 166 ms on the cached replay. No mechanism inside the engine was switched. The sequence and adaptive-retry counters include the entire wave and cannot establish the cause of the stalls.

[Wave timings and counters](dispatch.csv) · [Offered versus sent times](dispatch-calls.csv) · [Cold and warm control](reference.csv) · [Program hashes and test outcomes](code-check.csv)

The closest outside comparison is the scheduling question studied in [Sarathi-Serve](https://www.usenix.org/conference/osdi24/presentation/agrawal). That paper changes server scheduling. Our intervention is to delay client submissions on one existing TP8 service. Its results do not provide a directly matching numerical baseline.
