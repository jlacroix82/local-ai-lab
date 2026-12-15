# DeepSeek 1214 TP8 measurements, December 14–15, 2026

The chart uses [chart.csv](chart.csv). Public tables omit network addresses, launch paths, credentials and prompts from local tasks. Each profile is one separate start.

| Name | What varied |
| --- | --- |
| base32, base64, cap96, cap128 | 32, 64, 96 or 128 slots. The long-prefill split changed to 7,936, 7,680, 7,424 and 7,168 tokens respectively to leave space for the corresponding graph sizes. Each used 2 GiB KV per GPU and adaptive cost 0.035. |
| v020, v055 | Same 128 slots and 2 GiB as cap128. Only the adaptive verification cost changed, to 0.020 or 0.055. |
| kv4, kv8 | Same 64 slots as base64. Only the KV allocation changed, to 4 or 8 GiB per GPU. |

## How to read the files

- [identity.csv](identity.csv) and [guards.csv](guards.csv) describe each start. The counts of tokenization, protocol and association cases are passes. Memory is the smallest sampled MemAvailable across ranks and time. Swap-out is a fleet total from loading. Packet sequence counters increased, including during inference. There were no recorded completion-queue or out-of-buffer errors. The measurements do not isolate the effect of reordering.
- [sustained.csv](sustained.csv) contains all 24 closed-loop runs. Full tests used a 60 s warmup and ten 30 s bins. Short screens used a 24 s warmup and three 30 s bins. Native output deltas within the timed interval give aggregate tok/s. Total requests include warmup and drain. Latencies are in seconds, and p95 first-token times use requests started in the timed window. The bin intervals describe within-run variation only. A new request starts when the previous one finishes.
- [code.csv](code.csv) contains 72 waves, three per row. The median rate uses native output divided by elapsed time from first send to last completion, including prefill and client work. All 4,947 responses hit 512 tokens. The 16 source tasks repeat with different tags above 16 requests. Each first-at-width text comparison is a self-comparison. [verification.csv](verification.csv) directly compares the other two costs with the 128-slot default at each width. Program fields apply to the full C128 test only.
- [programming.csv](programming.csv) uses the original HumanEval Python problems in file order via chat, first attempt only. The prompt called for a complete function and imports. The grader extracted the first Python block or raw source and ran the original tests offline. The corrected grader passed all 164 reference solutions before use. An earlier calibration omitted four helpers. The original test for problem 33 includes a self-comparison. No reply cap, a 240 s request timeout and separate CPU grading after generation. Wall is generation time in seconds. Checked includes evaluation. These are local results.
- [checked-work.csv](checked-work.csv) and [strict-misses.csv](strict-misses.csv) cover fresh Hermes workers, no output cap. The original controls and a separate shared-repository experiment used four tested Python fixes and four stateful tool jobs per eight workers. The latter used common displayed paths and explicit receipt wording in both layouts. Physical state and tests stayed separate. Only the job ID moved. The replay kept the same files warm. Later waves increased workers with the reusable prefix. Job rates are successful jobs divided by measured wave time in hours, excluding setup. Repeated fixture tasks are correlated. A worker can be executing a tool between model calls.
- [cache.csv](cache.csv) measures refreshes during a fill of 64 distinct long sessions in groups of eight. [untouched.csv](untouched.csv) uses four different old contexts and four different recent ones. This check was added after the 2 GiB run. The hit rate counts reused prompt tokens. Times are in seconds.

## Method

Use [Sonar at d430736](https://github.com/christopherowen/Sonar/tree/d430736ed3af6821bf131b711add441b155a8d68) and the [frozen upstream workload](https://github.com/christopherowen/spark-ds41f/blob/759419e964f76b9df154a9828ebe1dd3760687a4/config/sonar.json). The full checks used 256 mixed prompts, seed 0, a fresh cache salt, greedy decoding, thinking off and 256 forced output tokens. The prompt set SHA-256 was `f5efd3d7a272672d9d039370d0a551ede96617e01ffde7d9a8fa17889cf1c7a0`. Short code prompts follow the [Mia lab recipe](https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-4x-DGX-Sparks/tree/86cfb7dfaf4d1f9378aac800f918b9b50bf45ff0). See the linked Lab Note for the tested deployment and external references. The exact private serving image and local Hermes fixtures are unavailable for independent reproduction.

Run `python3 verify.py` from this directory to check the chart and totals using only the CSVs.
