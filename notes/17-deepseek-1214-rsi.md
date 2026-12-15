# DeepSeek wrote its own judge. Its rollback rule could never fire.

Lab Note 17 · December 15, 2026 · Eight DGX Sparks · Run `2026-12-15-r5` · Measured tie

I let DeepSeek V4.1 Flash 1214 decide how to pick the instructions it would use for a coding job. It could change how much to trust practice results, when to switch to a different prompt and when to go back to an older one. A separate program did the math. The repository tests had the final say.

After four generations, **DeepSeek’s revised judge fixed 8 of 19 held-out SymPy issues**. Its first judge, held fixed, also got eight. They disagreed on two fixes. The new pick solved a permutation group bug and lost a fix for rational numbers in mpmath.

![Across 19 issues, the revised and frozen programs each solved eight. Seven fixes coincided. The starting prompt solved seven.](../media/deepseek-1214-rsi/round-5.png)

## The rule that looked reasonable

The previous prompt had to show at least a 75% chance of beating the current prompt on the cases where they disagreed. It also had to **lose more of those cases than it won**. With the probability calculation I used, that second condition always puts it below 50%.

DeepSeek revised the program three times and kept the contradiction. After locking the scores, I gave it three made-up examples and explained whose score was being compared. It fixed the signs. The corrected rule passed all 12 checks, including nine variants it hadn’t seen.

Did that rescue any real work? In 17 replays with an older prompt available, the corrected rollback fired once. The older prompt solved three of the next four tasks. Keeping the active one would have solved two. But the original program’s ordinary switch already chose the older prompt. **Zero extra fixes.**

[Original rules and the later correction](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/rules.csv) · [Synthetic checks](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/synthetic.csv) · [All 17 replays](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/rollback.csv)

## The faster run needed a closer look

| Selector | Blind validation | Final repairs | Applicable patches | Output tokens | Time through tests |
|---|---:|---:|---:|---:|---:|
| Revised program | 4/16 | 8/19 | 14/19 | 132,745 | 380 s |
| First program held fixed | 4/16 | 8/19 | 11/19 | 256,307 | 985 s |
| Fixed instructions | 5/16 | 8/19 | 11/19 | 256,307 | 973 s |
| Starting prompt | — | 7/19 | 11/19 | 261,262 | 958 s |

The revised program’s choice ran through the final set in less than half the time. It had one reply that filled the entire context. The frozen choice had two. On the 17 issues where both stopped normally, the revised choice used **4,006 tokens versus 1,582**. I wouldn’t count on a repeatable speedup.

Across development, validation and final testing, **13 out of 294 replies used 97.3% of all generated patch tokens**. Replaying the stream showed that all 13 had already produced an invalid edit within 20 seconds. Some tried to replace the same lines twice. The parser flagged 24 replies in total and none of the 107 that passed. This was a replay. I let the original requests run.

That’s what I’m testing next. Can DeepSeek spot a mistake while writing a patch and use one more try better than a fixed recovery strategy?

## How I ran it

I used the [official checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) with the [TP8 setup from Note 15](15-deepseek-1214-tp8.md). Eight 128 GB GB10s, 2 GHz CPU and GPU limits, adapted 1107 vLLM with five DSpark draft positions, adaptive cost 0.020, 2 GiB KV per rank, 131,072 combined tokens. Greedy decoding, thinking off, fresh cache salts, no per-answer cap. Model weights stayed fixed. Minimum sampled available memory was 11.91 GiB. The highest GPU reading was 64°C.

The [pinned SWE-bench Verified dataset](https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified/tree/78f471bf655a3137b2e8a75af1501690ec009ec3) provided the issues. I checked that the original code failed the target tests and that the historical repair passed the required tests. I grouped issues with overlapping changed files or tests. Ten went into development, 16 into four blind groups and 19 into a final set. Every judge chose its prompt before seeing that group’s results. Every candidate missed all eight problems in the last two blind groups.

I supplied the issue and source excerpts around known change locations. Each worker had one patch attempt. Tests ran offline on arm64 with Python 3.12. A fix had to pass all listed new and regression checks. Incomplete and unusable edits counted as misses. This location assistance, the single repository, possible prior exposure to public issues and the custom runner limit comparisons to [official evaluations](https://www.swebench.com/SWE-bench/guides/evaluation/).

Each main selector ran its final batch independently with 19 concurrent requests. Both fixed selectors picked the same prompt. The chart’s development-only rule picked that prompt too and reused the frozen run. The difference between revised and frozen was zero with a paired 95% bootstrap interval of −15.8 to +15.8 percentage points. This sample leaves room for a meaningful gain or loss.

[All attempts](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/attempts.csv) · [Final scores](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/scores.csv) · [Paired differences](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/pairs.csv) · [Decisions](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/decisions.csv) · [Check the numbers](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/verify.py) · [Measurement notes](https://github.com/jlacroix82/local-ai-lab/blob/b8e04d9fa8d06b1f1a08ee0c84d01d7b5530ebdf/data/deepseek-1214-rsi/2026-12-15-r5/README.md)
