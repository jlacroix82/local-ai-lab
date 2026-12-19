# What to try after a patch fails

Give the next attempt a real example of the failure. In this test that recovered 27 of 142 misses. A retry that only knew its edit had failed recovered seven. Before using a patch, run the other checks as well. Of 65 retries from the learned policy that passed the example they saw, 22 still failed the selected suite.

## What DeepSeek saw

We used public Python maintenance issues from [SWE-rebench, revision 89cdfba](https://huggingface.co/datasets/nebius/SWE-rebench/tree/89cdfbab4ab1bd8f5a658bb212d1b63624f4f881). This is a local, **localized edit** challenge. Historical edit locations informed the allowed production files and line windows. The model received the issue, numbered excerpts and a whole-line replacement format. It had no shell and never received the historical fix. These are selected test cases, with no claim of whole-repository correctness or an official leaderboard score.

The package and task filters left 338 candidate issues. We required each named target to fail and each existing check to pass before a repair, and all to pass with the historical fix. Both runs had to resolve the same tests. [Screening](screen.csv) kept 69. We excluded 222 with incomplete checks, 24 failed reference repairs, 22 incompatible edit windows and one baseline mismatch. Three pilots and six reserves left 60 scored issues across 27 repositories. We excluded earlier issue IDs, duplicates of the normalized issue text, and duplicate test and repair patches. Repository and training familiarity are possible. [Issue IDs, commits, and test counts](issues.csv) identify each scored case. The pilot reached 2/3 for every strategy, including the identical first edit.

The first prompt starts with this [instruction](instructions.json).

> Fix the issue in the existing Python repository. Preserve the existing interfaces and unrelated behavior. Check edge cases and return a small, readable patch consistent with the code around it.

The server ran the same weights for every strategy. One greedy and two temperature 0.3 passes each began with the same first edit across strategies. The harness batched ten issues at a time, held a single failed edit constant across alternatives, alternated policy order, and used separate cache scopes. Top-p was 1 with thinking off. The prompt seed was the first seven hex digits of SHA-256 of `rsi-adaptive/v1/25/fresh/{sample}/{phase}/{issue}`, interpreted as an integer. Samples are 0, 1 and 2. Phases are first, review and retry. The limit was one review and one more edit per miss, with up to 120 seconds per generation and no output-token cap. The two simpler alternatives skipped review. The budgets were ceilings and actual consumption differed.

## What changed

| Arm | What the retry could use | Solved of 180 | Repairs of 142 | Retries failing existing checks | Scored output tokens¹ |
|---|---|---:|---:|---:|---:|
| A | Prior edit plus failure notice | 45 | 7 | 15 | 53,624 |
| B | A plus a real example and test status | 65 | 27 | 19 | 100,333 |
| C | B plus an independent review | 74 | 36 | 30 | 86,406 |
| D | C plus the Round 24 retry instructions | 81 | 43 | 35 | 85,985 |
| E | D with a separately generated review and a repetition check | 74 | 36 | 32 | 84,595 |
| F | Prior fixed reviewer and edit routing | 70 | 32 | 19 | 85,641 |

¹ The server's output-token counter for all batches needed by that arm, with shared first attempts and reviews charged to each strategy using them. Includes interrupted work. Do not sum the rows. One B retry reached its 120-second deadline and inflated its token bill. In total the 1,458 distinct calls generated 316,332 tokens. There were 61 stops from edit range or overlap guards and one wall deadline. The controller can salvage a closed prefix on an overlap. An interrupted call and a failed grade are distinct. [Batches](r25-fresh-waves.csv) give the generation window and the full interval from the batch plan through the post-call check or patch grade. [Costs](retry-summary.csv) add those intervals and charge shared work to each alternative. They exclude interleaved alternatives and per-group fleet checks. The derived rate projects those measured windows to one hour.

All 38 initial successes carry forward. C and D share their diagnosis. A through E use the clean source and the same copied-block guard. F can revise a valid prior edit and uses the older guard. A single public example was selected from executable target tests, preferring one that failed on the first attempt. The reviewer saw the previous response, test counts when available, and that example with its observed state. The program projected six review fields, validated them against source and marked unusable reviews as unavailable. Every retry still ran. [Prompt components](instructions.json) include the fixed rules and the model-authored instructions selected in [Round 24](https://github.com/jlacroix82/local-ai-lab/blob/ccc2ea9246da12150d8328795a1206567da7f84a/data/deepseek-1214-rsi/2026-12-16-r1-24/r14-24/instructions.json). We made no weight updates.

## What actually changed in the code

* In [Borax](https://github.com/kinegratii/borax/blob/f9e51116e04eb9539e54e0db1e321b6e40200903/borax/calendars/lunardate.py#L456) the learned retry handled the leap-month marker and added the missing month suffix for the ordinary first day. It passed the target plus 15 existing checks. The fixed retry still missed the target.
* In [fsspec](https://github.com/fsspec/filesystem_spec/blob/834115f2b91f61d09004beb1bfd46d705a201c2b/fsspec/utils.py#L369) the learned retry joined the destination, a slash and the input path when the common prefix was empty. That solved the example while breaking 10 of 47 existing checks. The fixed strategy passed all 48. Both cases are greedy attempts. [Grade records and edit hashes](examples.csv)

A local controller applied edits in disposable containers with a read-only source tree, isolated scratch space, one CPU per grader, no network, no extra capabilities, a non-root user and a 65-second grader timeout. The grader image ID was `sha256:0076dffa60b76b7bf033c04d05e0cc69d46f2b8cd60aa2468827782afe9bc38f`. Supplemental pinned dependencies were used only on the rows marked plus. Invalid, unchanged, unverified and failed submissions stayed in the denominator. A regression is a valid attempted repair failing one or more checks that passed on the clean repository. Some were already broken by the first edit. D produced 35 such retries on 17 distinct issues versus 19 on 10 for F. The number of **new** failures on a previously graded edit is a separate field. Only 121 D retries and 97 F retries had complete grades. Fewer opportunities to break tests can lower the raw count.

## How confident should we be?

D beat A by 20.0 percentage points on this panel. Against F it won 19 attempt pairs and lost eight, a 6.1 point gap. The 95% paired bootstrap interval runs from −1.1 to +13.9 points by issue and −1.9 to +13.1 by repository. We cannot resolve a consistent advantage over the fixed controller. The extra risk of a retry that fails existing checks was 8.9 points per initial attempt, with an issue interval from +1.7 to +17.8. [Paired comparisons](paired.csv) include descriptive contrasts without multiplicity adjustment. `repairs.py` uses 20,000 resamples, seed 121425, and keeps repeated attempts together. The independent sampling unit is an issue or a repository.

No review triggered the repetition detector. D and E received identical review inputs but only 52/142 review texts matched and 64/142 retry inputs matched after parsing. The score gap between those arms cannot be attributed to early stopping. [Review pairs](pairs.csv)

## Would showing an existing test prevent regressions?

After the first greedy run, we froze a follow-up. Each of the 142 misses received two fresh retry requests using the recorded D edit, review and seed. One was an unmodified replay. The other added one test known to pass before any edits, preferring an example broken on the first attempt and then one close to the target in the same file. We alternated the order and ran the same grading checks. No extra attempts were credited to the original arm.

The [examples](preservation.csv) helped little in aggregate. The replay solved 43 and broke existing checks 35 times. The added example solved 46 and broke existing checks 34 times. Both arms still broke checks *other than* the one selected for display in 31 attempts. There were 121 and 125 valid retries. [Batch costs](preservation-cost.csv) cover the retries only. This is exploratory, on the same issues. The single-example replay [in gates.csv](gates.csv) records whether the chosen test, all targets, and finally the selected checks actually passed.

## What the timeout revealed

The only deadline in the panel occurred while writing a retry for the Python documentation issue numpydoc-175 in B. The client allows copied, unchanged lines so a later edit can address the same region. In this stream three unchanged ranges kept repeating. A review-only check could never handle that stage.

We tried stopping after three consecutive identical cycles of one through eight complete blocks already verified as exact copies of their original lines. A gap resets the detector. The check uses only the delivered prefix. A stopped response fails and receives no extra retry. Across [710 eligible archived retry streams](copy-scan.csv), the only signal was the known 120-second timeout at 15.85 seconds. This was an after-the-fact diagnostic.

We then repeated the full eight-issue batch three times with the check and three without, alternating order with the same input, seeds and temperature 0.3. Two ordinary calls timed out. Two guarded calls stopped at 16.09 and 16.16 seconds. The other two calls on this issue ended naturally without solving it. The original policy produced 11/24 complete repairs and the added check 10/24. Group medians from launch to end of generation were 120.11 and 16.11 seconds. The guarded advantage is specific to a group chosen for its timeout. The generated trajectories varied, and a canceled request has no observable final answer. We left the trigger out of production. [Six waves](copy-live.csv) · [48 calls](copy-live-calls.csv)
