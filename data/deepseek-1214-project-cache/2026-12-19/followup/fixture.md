# How the exporter task worked

Imagine a developer changes the row limit on a Python report exporter. A generated module must embed the new literal. If an agent consults an obsolete snapshot, its patch can look correct yet export the wrong number of rows.

Each agent received about 32K tokens of read-only Python 3.12 library excerpts with one synthetic setting roughly 10% into the input. One group used excerpts from `_pydecimal`. The other used `dataclasses`, `copy`, `copyreg`, `contextlib`, `functools` and `operator`. The [calibration record](lengths.json) describes the representative source offsets and tokenizer hashes. Use the observed counts in [three-edits.csv](three-edits.csv) for actual lengths after template rendering.

## One real sequence from the fixture

For worker 0 in `pgx19logs1` the project started at 411440. The first issue was to repair a subtraction bug. The replacement was `return max(0, total - sent)` in place of `return max(0, total + sent)`. The next three jobs changed the embedded limit from 411440 to 907474, then 163423 and finally 659457. The last value was deliberately neither the highest nor the lowest.

These were the two lines relevant to the final edit. The job allowed only one replacement line.

```diff
-    return min(max(0, requested), 163423)
+    return min(max(0, requested), 659457)
```

All three representations produced the same saved file at each step. [Every limit and file hash](row-limits.csv) · [Checks by wave](three-edits-checks.csv)

The model received the same instruction about the current value in all three conditions.

> Use project_limits.py line 1. If there are signed-off updates after the excerpts, they are ordered oldest first. The last signed-off value is current.

The tool request required one literal number in the replacement, no runtime import and no unrelated changes. “Signed-off” was text in a controlled task. We did not test authorization or cryptographic signatures. Real clients must independently verify the source, the revision and who can read it.

## What to vary

1. Use one isolated cache scope per worker and condition. Prime it with the original source and arithmetic task, including a fresh start of the worker. Confirm zero opening hits. Keep the cache scope stable only within that sequence.
2. For **R**, update the number in the original source on each turn. For **A**, keep the original reference text and append a list of trusted changes after the excerpts. For **C**, keep that same reference text but append just the latest signed-off value and its revision number. All conditions send the project again. No resume from disk or server reset is involved.
3. Use the same files, issue, allowed tools, sampling and cache policy across arms. Present each revision as a new task to a fresh worker in the same lane. Start from a clean file whose hash equals the previous verified output. Keep the subtraction fix intact. All eight workers have distinct values. The first updates in A and C have identical text.
4. Repeat the initial repair and three updates in the recorded [arm orders](three-edits.csv). There was one single-worker smoke block and four eight-worker blocks. Treat each block as a paired unit. Four waves per arm × eight workers × three arms × four blocks gives 384 eight-worker jobs. Of these, 96 were initial repairs and 288 changed the limit.
5. Require the `read_job`, `save_result`, `check_patch` sequence and exactly one save. Verify argument parsing, tool IDs, test results, the exact final file and the bare returned receipt. On each update evaluate 12 clamping cases and six subtraction regressions. Also substitute every earlier value and require rejection. There were 594 such negative checks across both worker counts. They were evaluator checks, separate from model calls.

In the final C arm for this example, the text added after the excerpts contained the following entry.

```text
--- Trusted changes to project_limits.py, line 1 (oldest first) ---
Signed-off revision 3: PROJECT_ROW_LIMIT = 659457
```

The common task ended with an instruction to call the tools in order and return the receipt without explanation. The saved Python file, tests and receipt were checked outside the model. In [checks.tmpl](checks.tmpl) the placeholders refer to the initial-job flag and current target limit. The fixed ending string is a success marker. The explicit case count is 18.

## Which clock matters?

Sum the measured time to the last receipt in each wave within one block and arm. Then take the median across blocks. The [full-session table](including-first-job.csv) includes worker startup and the opening job. [Edit-only times](three-edits-sessions.csv) omit the first task. Neither includes the time taken by the person between changes. The one-edit experiment also included unchanged controls and an experimental token-input route. Its initial limit and assignment differ. Keep its [measurements](../revision/all-waves.csv) separate.

A client should fall back to current clean source if edits conflict, the base is unknown, permissions change or content has to be removed. This exercise gives no evidence that a model can safely resolve all those cases on its own.
