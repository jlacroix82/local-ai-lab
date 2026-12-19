# Can DeepSeek learn to fix its own code?

**Lab Note 17 · December 16, 2026 follow-up · 24 rounds on eight DGX Sparks · Measured, inconclusive for deployment**

Over two days I let DeepSeek V4.1 Flash 1214 change how it learns from mistakes. It rewrote prompts, tried to build a better judge and eventually designed a rule for retrying a failed patch. **The clearest improvement was getting it to try something different.** Getting that different patch to pass every check was harder.

The repository tests covered **869 distinct issues across 17 projects**. In Rounds 6–13, fixed recovery and the alternatives tied at **228/620** on the matched final sets. Each solved 13 issues the other missed. In Rounds 14–24, I tested eleven procedures on familiar issues and froze one for a final test. It solved **23/60** in the greedy run against **19/60** for fixed recovery. Across three runs it broke existing tests on more issues and took longer. **I kept the fixed rule.**

[Explore the results](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-rsi/) · [All 24 rounds](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/rounds.csv) · [Benchmark files](https://github.com/jlacroix82/local-ai-lab/tree/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24) · [Recount the scores](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/verify.py)

![Three phases of the study. The last greedy test went from 12 first-pass fixes to 19 with fixed retries and 23 with the selected retries. Across three runs the tested strategy broke checks on ten issues and fixed recovery on six.](../media/deepseek-1214-rsi/rsi-24-rounds.png)

## What counted as self-improvement

By recursive self-improvement (RSI), I mean the model could revise the instructions used to improve its next attempt. The model weights stayed frozen. I set the experiments and limits. A separate program ran the tests, kept the scores and enforced the selection rules. DeepSeek could propose a change but could never award itself a pass.

The repository work covered [869 distinct issues across 17 projects](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/issues.csv), including development and validation. The first four rounds also used standalone programming exercises and one isolated GPU benchmark. Those have different units. A single pass rate over the whole experiment would count some issues dozens of times.

| Part of the study | How I kept the comparison fair |
| --- | --- |
| 1–4 · Runtime and instructions | Time the same work or compare answers on the same problems. Keep repeat measurements and prompt histories separate. |
| 5 · Choosing a judge | One patch per issue. Compare the revised judge with its first version held fixed. |
| 6–13 · Trying a repair | Start both sides from the same patch on each issue. Compare the final outcomes in pairs. Each round had its own control. |
| 14–24 · Selecting a procedure | Tune on 71 reused issues. Keep 60 blind issues out of selection. Freeze one winner before the last 60 new issues. |

The first patch is a useful indicator of how hard a set was for this system. It passed **52.8%** in Round 6 and **10.7%** in Round 9. Task mix, source excerpts and instructions also changed. The comparisons below use the same issues on both sides within each test. No assumption that an issue in one round was as hard as an issue in another is needed.

## Rounds 1–5 · A working rollback and a broken one

| Round | What I tried | What happened |
| --- | --- | --- |
| 1 | Rewrite an Engram lookup and separately reorder a live queue | The isolated 128 × 6 lookup fell from 7.85 to 3.82 µs warm and 14.30 to 11.97 µs under cache pressure. The cluster kept its original GPU code. The queue change saved 1.03% in generation time but raised p95 wait for first text by 5.16%. All four pairs passed the same 161/164 jobs. |
| 2 | Let the prompt optimizer rewrite itself | The original got 132/132 on a previously tested set. Revised prompts lost the same three. In the extra-feedback transfer test, the recursive optimizer beat its control 22–20 on 24 tasks. The starting prompt got 23. |
| 3 | Save the actual prompt and restore it by ID | Both branches slipped from 52 to 51 passes in practice and restored 52/56. On fresh work both finished at 45/48. Testing only the final proposal from identical evidence favored fixed 45–43. |
| 4 | Let the judge revise its own instructions | It changed its method 8 of 9 times. Across three histories the two judges chose the same worker 11 of 12 times. They tied at 61, 61 and 60 on the same 64 tasks. |
| 5 | Give the judge executable rules | On 19 SymPy issues the starting prompt solved 7 and both judges solved 8. A sign error made rollback impossible. DeepSeek repaired the rule on examples after scoring. The corrected rule added no fixes in 17 replays. |

Round 3 worked because the old instructions were available to reload. In Round 5 the program required the older prompt to lose more often and simultaneously be at least 75% likely to be better. Making a decision executable made the contradiction testable. The original Round 5 report and its evidence are preserved below.

[GPU timings](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r01-kernel.csv) · [Queue pairs](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r01-queue.csv) · [Job records](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r02-r05-jobs.csv) · [Restores](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r03-restore.csv) · [Judge choices](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r04-choices.csv)

## Rounds 6–13 · Which mistakes could it fix?

I counted one final comparison per issue. Out of 620 opening patches, **158 passed**. Each side rescued **70 of the remaining 462**. They shared 215 final successes, including the original 158. The tested rules finished ahead in three rounds, behind in three and tied in two.

![First-patch success varied from 10.7% to 52.8%. Changes against each round’s own control ranged from two fewer to two more solutions.](../media/deepseek-1214-rsi/difficulty.png)

| Round | First patch | Fixed | Tested | What changed the interpretation |
| --- | ---: | ---: | ---: | --- |
| 6 | 19/36 | 23 | 22 | The fixed instructions rescued four misses and the model’s rescued three. Three incomplete cases on both sides earned zero. |
| 7 | 28/64 | 38 | 39 | An executable failure example put the tested rule one ahead. With counts alone it lost 38–39. |
| 8 | 27/85 | 39 | 40 | Both used schema-constrained reviews. Ignoring extra fields with fixed recovery did best at 41/85, compared with 35/85 for strict parsing. |
| 9 | 12/112 | 30 | 30 | Choosing between revising and restarting changed 11 decisions. None changed the final grade. |
| 10 | 20/104 | 31 | 29 | Lessons from verified fixes gained one issue and lost three. |
| 11 | 15/89 | 20 | 19 | Choosing when to use memory scored the same 19 as always supplying it. |
| 12 | 20/74 | 27 | 27 | A behavior check cut unchanged or repeated attempts from 28 to 14. Three gains canceled three losses. |
| 13 | 17/56 | 20 | 22 | Checked predictions beat measured values alone by one. Excluding exceptions and local test helpers in a later check tied those two at 18/46. |

The 228–228 tie describes these eight matched comparisons. It combines different interventions. For example, swapping in the counts-only comparison for Round 7 would turn a one-issue gain into a one-issue loss. I kept the alternative tests and validation results in the downloads. The fixed strategy also evolved as the experiment moved on.

[Eight main comparisons](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/recovery.csv) · [Per-item outcomes and alternatives](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/paired.csv) · [Individual calls and stops](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r06-r13-calls.csv) · [Round 13 sensitivity](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r1-13/r13-sensitivity.csv)

## Rounds 14–24 · Learning when a different patch is worth it

Round 14 gave the worker the failed patch, an executed example and the reviewer’s proposed line. It asked for a new implementation from clean source. The fixed worker could revise the patch or start over. Each initial miss allowed one review and one retry per strategy.

After each development round DeepSeek saw counts of fixes and regressions, picked one change from a small menu and wrote an instruction. I scored the gain in passes over that run’s control and subtracted one point for each extra distinct issue with a broken existing check. For ties I favored fewer extra broken checks, then less model time.

![Rounds 14 through 24 on the same development issues. Round 14 scored 11. Nine intervening candidates failed to beat it. Round 24 scored 13 with 19 extra passes and six additional issues with broken checks.](../media/deepseek-1214-rsi/iterations.png)

| Round | Change | First | Fixed | Tested | Extra issues with regressions | Score |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 14 | Show the failed edit and identify a new branch | 58 | 74 | 95 | +10 | 11 |
| 15 | Identify the boundary case to preserve | 59 | 77 | 94 | +12 | 5 |
| 16 | Limit the change to affected inputs | 60 | 79 | 95 | +8 | 8 |
| 17 | Find a different decision point | 61 | 82 | 96 | +11 | 3 |
| 18 | Check the rest of the specification | 60 | 81 | 96 | +12 | 3 |
| 19 | Preserve the public contract | 63 | 81 | 95 | +7 | 7 |
| 20 | Exercise a second failing case mentally | 61 | 78 | 96 | +8 | 10 |
| 21 | Keep the correction local | 62 | 76 | 93 | +13 | 4 |
| 22 | Reject a repeated implementation | 63 | 76 | 88 | +10 | 2 |
| 23 | Check a general solution | 60 | 78 | 97 | +9 | 10 |
| 24 | Emit one complete change per region | 61 | 81 | 100 | +6 | 13 |

Each row uses the **same 71 issues** from Round 13 with three settings per issue. The measured openings and controls varied, so I used the matching control in each row. Round 14 stayed ahead through Round 23. Every later proposal built on Round 14. The final change asked for exact paths, line spans and indentation, and for adjacent edits to be merged. The final test measures that entire procedure. It cannot tell us how much that one sentence contributed.

Six blind checks in Rounds 14–19 each used ten different issues. The tested strategies scored **55/180** against **57/180** for fixed. No blind score influenced which procedure went forward. These checks covered different procedures, so they also cannot stand in for the frozen winner’s final result.

[Selection history](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/learning.csv) · [Fixed, R14 and R24 instructions](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/instructions.json) · [Scores and intervals](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/scores.csv)

## The final test · 60 previously unused issues

![Fixed versus selected recovery, from the same opening patches. Greedy 19 versus 23. All attempts 58 versus 69. Difference of 6.1 points with a 95% interval from −2.2 to +14.4.](../media/deepseek-1214-rsi/confirmed.png)

| Setting | First patch | Fixed | Round 24 | Only Round 24 | Only fixed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Greedy, primary | 12/60 | 19/60 | 23/60 | 10 | 6 |
| Temperature 0.3, seed A | 12/60 | 21/60 | 24/60 | 5 | 2 |
| Temperature 0.3, seed B | 11/60 | 18/60 | 22/60 | 7 | 3 |
| Three attempts per issue | 35/180 | 58/180 | 69/180 | 22 | 11 |

The four extra greedy fixes came from **ten gains and six losses**. Grouping the three attempts by issue, Round 24 did better on 11 issues, worse on 6 and tied on 43. SQLGlot supplied 32 of 60 issues and 9 of the 11 extra passing attempts. Outside SQLGlot, the result narrowed to 40/84 versus 38/84.

The greedy difference was +6.67 percentage points, with a two-sided paired p-value of 0.4545. Across all settings the difference was **+6.11 points**. Resampling whole issues 10,000 times gave a 95% interval of **−2.22 to +14.44** points. The exact paired sign permutation test gave p = 0.2052. Grouping by 29 connected sets of shared production files gave −0.95 to +13.95 points and p = 0.1392. Both intervals include a possible loss. Treating 180 attempts as independent would overstate the evidence.

| Cost and failure measures over all three settings | Fixed | Round 24 |
| --- | ---: | ---: |
| Successful retries out of 145 misses | 23 | 34 |
| Unchanged or repeated retries | 70 | 24 |
| Retries with complete test results | 69 | 108 |
| Graded retries that broke existing checks | 11 | 16 |
| Distinct issues with a broken check | 6 | 10 |
| Individual existing checks broken, summed | 41 | 28 |
| Repetition stops / timeouts on retries | 0 / 0 | 5 / 1 |
| Calls charged to each strategy | 470 | 470 |
| Generated tokens including interrupted output | 106,494 | 150,609 |
| Model time plus grading, seconds | 799.6 | 1,026.8 |
| Passing attempts per hour of that time | 261.1 | 241.9 |

**Why I kept fixed recovery.** More patches reached the grader. Damage spread across more issues even though the total count of broken checks fell. A missing grade earned zero credit and cannot establish that other checks were safe. The selected strategy used 41.4% more generated tokens and 28.4% more model and grading time. Both sides pay for the shared opening in full. The hourly figures exclude screening and coordination, so they describe the measured components only.

I required a positive difference in greedy and pooled results, both grouped intervals above zero, both paired p-values below 0.05 and no increase in affected issues or broken checks. The uncertainty and the extra affected issues each ruled out promotion.

[Attempts](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/attempts.csv) · [Settings](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/samples.csv) · [Failure and cost counts](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/procedures.csv) · [By project](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/confirmation-projects.csv) · [Sensitivity checks](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/sensitivity.csv)

## The next change I would test

**Stop a looping review and keep the retry.** I froze a repetition detector after Round 18. Offline it caught four of four later review repetition stops and two of three timeouts with zero flags on 2,099 normally completed reviews. Five of the six flagged reviews were followed by successful patches. Canceling the whole job would have discarded those fixes.

In a separate retrospective check on final edits it flagged all five repetitions and the one timeout. It detected the timeout at 12.85 seconds, well before the 120-second deadline. The original failures and their cost stay in the score. A live cancellation test is still needed.

I also checked whether speculative decoding made the failures look productive. One batch with a timeout and a repeated edit contributed 26,420 of the 32,381 accepted edit tokens beyond position five. The counters combine mechanisms and requests. They cannot attribute all those tokens to either failure. On eight paired batches with only natural stops, editing averaged 3.92 accepted tokens per draft and reviewing 2.03. [NVIDIA’s SoloSpec study](https://nvlabs.github.io/SoloSpec/downloads/SoloSpec.pdf) prompted this check. These runs used DSpark throughout. I did not run SoloSpec.

[Review diagnostics](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/review-loops.csv) · [Edit diagnostics](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/edit-loops.csv) · [Flagged stops](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/flagged-final-edits.csv) · [Draft counters](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/drafts.csv) · [By batch](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/draft-batches.csv)

## Setup, scope and evidence

- **Hardware.** Eight 128 GB GB10 DGX Sparks, tensor parallelism 8, 2 GHz CPU and GPU limits, 8 GiB available-memory floor per rank. The isolated Round 1 kernel ran on a separate GB10. The cluster kept its existing Engram implementation.
- **Model.** [DeepSeek V4.1 Flash 1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) with no added quantization. Adapted 1107 vLLM, BF16 runtime setting, 131,072 combined tokens, 2 GiB KV per rank, DSpark with five draft positions and adaptive verification. [Build and image identities](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/runtime.json) · [Serving setup](15-deepseek-1214-tp8.md)
- **Task mix.** 163 [Verified](https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified/tree/78f471bf655a3137b2e8a75af1501690ec009ec3), 67 [Lite](https://huggingface.co/datasets/SWE-bench/SWE-bench_Lite/tree/b0dde1093fe417d83b7184254edf8199c1f0dff5), 370 [Full](https://huggingface.co/datasets/SWE-bench/SWE-bench/tree/c6fe717fd7a4c3ac1daa4055a4fd082c6a1d28a2) and 269 [SWE-rebench](https://huggingface.co/datasets/nebius/SWE-rebench/tree/89cdfbab4ab1bd8f5a658bb212d1b63624f4f881) issues by intake source. The final pool started with 303 candidates. Only 120 passed screening, including reproduction on the original revision and successful checks on the historical fix. Sixty went to blind checks and sixty to confirmation.
- **Grading.** The model saw numbered source excerpts around historical changes. Offline tests checked the target behavior and selected existing tests. Missing grades, invalid final edits and unfinished attempts earned no pass. Projects and files can recur. Training exposure is unknown. A full repository search or a full project test suite could change these results. These are local repair experiments outside the official SWE-bench leaderboard.
- **Rounds 14–24 only.** At most 15 simultaneous requests, thinking off, top-p 1, matched seeds, no separate output-token cap and 120 seconds per request. Grading had 43 CPU seconds and 65 wall seconds. The scored panels made 10,559 physical requests plus 10 separate design calls. The rank monitors saw at least 11.78 GiB available, GPU up to 61°C, ACPI up to 65.1°C and traffic on 16/16 ports. No out-of-memory kills or swap-out pages. The two Hermes checks each saved once. [Resources](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/resources.csv) · [Campaign totals](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/overview.json)
- **Evidence.** Run `2026-12-16-r1-24` · [Pinned benchmark packet](https://github.com/jlacroix82/local-ai-lab/tree/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24) · [Verification script](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/verify.py) · [Evidence commit](https://github.com/jlacroix82/local-ai-lab/commit/ccc2ea9246da12150d8328795a1206567da7f84a). Inputs containing private material, patch bodies, service endpoints and raw logs stay local.

---

## December 15, 2026 · Original Round 5 report

### DeepSeek wrote its own judge. Its rollback rule could never fire.

Lab Note 17 · December 15, 2026 · Eight DGX Sparks · Run `2026-12-15-r5` · Measured tie

I let DeepSeek V4.1 Flash 1214 decide how to pick the instructions it would use for a coding job. It could change how much to trust practice results, when to switch to a different prompt and when to go back to an older one. A separate program did the math. The repository tests had the final say.

After four generations, **DeepSeek’s revised judge fixed 8 of 19 held-out SymPy issues**. Its first judge, held fixed, also got eight. They disagreed on two fixes. The new pick solved a permutation group bug and lost a fix for rational numbers in mpmath.

![Across 19 issues, the revised and frozen programs each solved eight. Seven fixes coincided. The starting prompt solved seven.](../media/deepseek-1214-rsi/round-5.png)

### The rule that looked reasonable

The previous prompt had to show at least a 75% chance of beating the current prompt on the cases where they disagreed. It also had to **lose more of those cases than it won**. With the probability calculation I used, that second condition always puts it below 50%.

DeepSeek revised the program three times and kept the contradiction. After locking the scores, I gave it three made-up examples and explained whose score was being compared. It fixed the signs. The corrected rule passed all 12 checks, including nine variants it hadn’t seen.

Did that rescue any real work? In 17 replays with an older prompt available, the corrected rollback fired once. The older prompt solved three of the next four tasks. Keeping the active one would have solved two. But the original program’s ordinary switch already chose the older prompt. **Zero extra fixes.**

[Original rules and the later correction](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/rules.csv) · [Synthetic checks](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/synthetic.csv) · [All 17 replays](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/rollback.csv)

### The faster run needed a closer look

| Selector | Blind validation | Final repairs | Applicable patches | Output tokens | Time through tests |
|---|---:|---:|---:|---:|---:|
| Revised program | 4/16 | 8/19 | 14/19 | 132,745 | 380 s |
| First program held fixed | 4/16 | 8/19 | 11/19 | 256,307 | 985 s |
| Fixed instructions | 5/16 | 8/19 | 11/19 | 256,307 | 973 s |
| Starting prompt | — | 7/19 | 11/19 | 261,262 | 958 s |

The revised program’s choice ran through the final set in less than half the time. It had one reply that filled the entire context. The frozen choice had two. On the 17 issues where both stopped normally, the revised choice used **4,006 tokens versus 1,582**. I wouldn’t count on a repeatable speedup.

Across development, validation and final testing, **13 out of 294 replies used 97.3% of all generated patch tokens**. Replaying the stream showed that all 13 had already produced an invalid edit within 20 seconds. Some tried to replace the same lines twice. The parser flagged 24 replies in total and none of the 107 that passed. This was a replay. I let the original requests run.

That’s what I’m testing next. Can DeepSeek spot a mistake while writing a patch and use one more try better than a fixed recovery strategy?

### How I ran it

I used the [official checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) with the [TP8 setup from Note 15](15-deepseek-1214-tp8.md). Eight 128 GB GB10s, 2 GHz CPU and GPU limits, adapted 1107 vLLM with five DSpark draft positions, adaptive cost 0.020, 2 GiB KV per rank, 131,072 combined tokens. Greedy decoding, thinking off, fresh cache salts, no per-answer cap. Model weights stayed fixed. Minimum sampled available memory was 11.91 GiB. The highest GPU reading was 64°C.

The [pinned SWE-bench Verified dataset](https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified/tree/78f471bf655a3137b2e8a75af1501690ec009ec3) provided the issues. I checked that the original code failed the target tests and that the historical repair passed the required tests. I grouped issues with overlapping changed files or tests. Ten went into development, 16 into four blind groups and 19 into a final set. Every judge chose its prompt before seeing that group’s results. Every candidate missed all eight problems in the last two blind groups.

I supplied the issue and source excerpts around known change locations. Each worker had one patch attempt. Tests ran offline on arm64 with Python 3.12. A fix had to pass all listed new and regression checks. Incomplete and unusable edits counted as misses. This location assistance, the single repository, possible prior exposure to public issues and the custom runner limit comparisons to [official evaluations](https://www.swebench.com/SWE-bench/guides/evaluation/).

Each main selector ran its final batch independently with 19 concurrent requests. Both fixed selectors picked the same prompt. The chart’s development-only rule picked that prompt too and reused the frozen run. The difference between revised and frozen was zero with a paired 95% bootstrap interval of −15.8 to +15.8 percentage points. This sample leaves room for a meaningful gain or loss.

[All attempts](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/attempts.csv) · [Final scores](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/scores.csv) · [Paired differences](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/pairs.csv) · [Decisions](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/decisions.csv) · [Check the numbers](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/verify.py) · [Measurement notes](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/README.md)

## December 19 follow-up

[Round 25](18-deepseek-1214-overnight.md#if-the-fix-fails-what-should-the-next-attempt-see) isolated the contribution of a failing example, an independent review and the learned retry rule. On a different panel of 60 issues the learned rule finished at 81/180 versus 70/180 for fixed recovery. The interval included a tie and more retries broke existing checks. The original 24 rounds above retain their original tasks and scores.
