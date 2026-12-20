# Can eight ThinkStation PGX machines help speed up their own coding agents?

Eight Hermes workers on a cached project returned one round of tested changes in **6.91 s instead of 37.89 s** after a small edit. Counting the first uncached job and startup for three successive edits gave **78.15 s versus 164.80 s**. The faster workflow kept a verified project snapshot at the beginning of the prompt and put the latest approved change at the end. It used the standard chat path.

Local AI Lab · 19 December 2026 · Run `2026-12-19` · Measured in a controlled harness, no rollout

## Which evidence answers which question?

| Question | Data and interpretation |
| --- | --- |
| Can eight agents use the current value after several changes? | [Initial load, three updates and client scheduling](followup/README.md) · [Paired totals](followup/including-first-job-paired.csv) · [Saved settings](followup/row-limits.csv) |
| How much does the location of a single edit matter? | [10%, 50% and 90% trials](revision/README.md) · [Chart data](revision/hermes-edits.csv) |
| Does changing how the client sends tokens help? | [Initial screen](screen/README.md) · [Confirmations, new tasks and failures](confirmation/README.md) · [Shadow control](shadow/README.md) |
| Can a GPU patch speed up the model? | [Component timings, correctness and controller interruptions](confirmation/components.md) · [Experimental diff, both paths off](confirmation/combined.patch) |
| How fast was the original deployment? | [Fixed-length generation, prefill and scheduling](baseline/README.md) · [Each short burst](baseline/waves.csv) · [Matched outside method and receipt references](baseline/ref/refs.json) |
| Did the service stay healthy? | [Final Hermes replay and the two gateway restarts](followup/service.md) · [Per-rank observations](followup/nodes.csv) · [Both logical rails](followup/rails.csv) |

The TP8 service received timing summaries and suggested scheduling, token reuse and kernel choices. The experimenter implemented and reviewed changes. Independent programs timed runs, checked the saved files and enforced safety limits. DeepSeek had no shell or deployment authority. The weights stayed fixed. The stable-snapshot comparison was a client experiment. There was no model training or deployment of the experimental GPU patch.

## What ran

- Eight Lenovo ThinkStation PGX systems with NVIDIA GB10 and 128 GB unified memory each. TP8 over switched RoCE, two logical paths sharing a physical 200 Gb/s port per rank. A separate PGX ran the client and isolated GPU replays. CPU and GPU capped at 2 GHz. The serving floor was 8 GiB available per machine. Temperature cutoffs were 80°C GPU and 90°C ACPI.
- Official [DeepSeek V4.1 Flash 1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) with the original mixed FP8/FP4 weights. Tokenizer JSON SHA-256 `c90dfa01249db1be4245780a052ede752e1361c612ac6d08e2bdada7d599476b`.
- Patched vLLM V1 `0.29.1rc1.dev187+gaf1c01499` based on [spark-ds41f-1107](https://github.com/christopherowen/spark-ds41f/tree/759419e964f76b9df154a9828ebe1dd3760687a4/releases/spark-ds41f-1107) with the 1214 grammar and tokenizer changes. [Builds by rank](builds.csv) and [source trees](sources.csv) come from the [preceding deployment record](https://github.com/jlacroix82/local-ai-lab/tree/801d0384d2fc634e758cbcf8b632418370ce1e66/data/deepseek-1214-overnight/2026-12-18-19). All eight launch configuration hashes matched at the start and end of the eight-hour study. Two image IDs were in use. [GPU source hashes](confirmation/eligibility-a.json).
- GPU Engram, TileLang, Sparknet, 2 MiB all-reduce threshold, adaptive DSpark with five draft positions. Context limit 131,072 tokens including output, 128 slots, 8,192 batched tokens, 7,168 active prefill tokens. Automatic KV type, 6 GiB of KV per rank and a shared pool of 6,165,971 reported tokens. Prefix caching enabled.
- For the edit study, disposable Hermes workers used a stable path, fresh repository state, three fixture tools, temperature zero, top-p one, seed 1234 and thinking off. Agent limits were eight iterations and 370 seconds per job. The replies ended naturally within the context window. The fixed 128-output-token speed test was a different workload. Its rates are a serving baseline and do not quantify the impact of a project edit.

## Reconstruct the test

[Fixture and procedure](followup/fixture.md) includes an example patch, the three ways we sent the input, the task order and checks. The [test template](followup/checks.tmpl) and [source fingerprints](followup/harness-hashes.json) refer to the frozen multi-edit task. The [interruption ledger](confirmation/interruptions.csv) keeps the invalid warm comparison and the faulty primer outside the completed sets. Real repositories may involve conflicts, deletions or changing permissions. We tested one trusted change at a time.

To audit the exported tables, use Python 3.10 or later from the root of a checkout at the evidence commit.

```sh
python3 data/deepseek-1214-project-cache/2026-12-19/verify.py
```

The script checks [file digests](SHA256SUMS), reconciles wave results with worker timings, reconstructs reference file hashes and recomputes the comparisons. It does not make network requests or execute model-generated code. The release contains measured records and the calculation procedure. The original launcher, server traces, agent conversations, tool IDs, private repository paths and credentials stay off GitHub.

## Which jobs count?

The eight-hour window ran from 10:54:29 to 18:54:29 Eastern. Its [coverage](followup/coverage.csv) totals 5,189 jobs in completed panels. These include 608 opening jobs and 4,581 other jobs. The count includes repetitions of the same tasks. Eleven attempts from two interrupted panels are separate. The pre-study Bonelli-style burst tests, initial agent scheduling tests, shadow run, GPU replays, canaries and end-of-window production check also sit outside this total. The eight hours include preparation and audits. Dividing the count by eight would not estimate serving capacity.

| Per-worker measurements | Completed jobs including primers |
| --- | ---: |
| [Client screen](screen/worker-jobs.csv) | 663 |
| [Client confirmation and new tasks](confirmation/worker-jobs.csv) | 2,127 |
| [Single revision](revision/worker-jobs.csv) | 480 |
| [Startup, scheduling, later controls and repeated changes](followup/worker-jobs.csv) | 1,919 |

Each row is a worker attempt. `wave` identifies the corresponding receipt group. `slot` identifies a worker within the group and `task` indexes its fixture. `opening` and `cached` count first-request input and cache hits. `out` counts native generated tokens across that attempt. `first_fragment_ms` starts at the first request and ends at a generated content or tool fragment. The other three time columns start at the shared worker release. `tool_ms` ends at read execution, `tested_ms` at the next request after the checks and `done_ms` at the final receipt. Times are rounded to a microsecond. Commands and results were checked against each other and against the saved file. The wave tables retain full precision.

A wave is a group of jobs offered together or on a defined schedule. It need not be one GPU batch. `last_done` counts seconds from release to the last receipt. `total_done` includes worker preparation as well. Hit percentages are token-weighted within a wave. A paired reduction takes the median of 100 × (1 − trial time / control time) over intact pairs. Small samples support a local decision and cannot characterize tails or broad coding quality. Rates extrapolated from active intervals exclude idle gaps between trials. Energy and sustained fleet throughput under a production arrival trace were not measured.
