# Does a returning developer get a checked fix sooner?

Eight Hermes workers on warm, separate 128K projects finished in a median **9.98 seconds** using client-side token reuse, compared with **15.62 seconds** on ordinary chat. Full client encoding on every turn took **10.96 seconds**. Most of that difference was already present when the client sent token IDs to the completions interface. Reusing tokens added another improvement. This screen supports more testing. It does not establish what caused the difference inside vLLM.

Initial screen, December 19, 2026. All 624 timed attempts and 39 untimed opening attempts passed. The 624 repeat two source-edit families across eight fixture lanes. All timed waves in each cell generated the same total native output tokens. The results describe this specific workflow. General programming accuracy remains untested.

| Workers | Input per worker | Normal chat A | Full encoding B | Reuse C | Native first D |
|---:|---:|---:|---:|---:|---:|
| 1 | 32K | 3.40 | 3.46 | 3.35 | 2.99 |
| 4 | 32K | 5.41 | 5.03 | 4.82 | 4.84 |
| 8 | 32K | 7.73 | 6.69 | 6.40 | 7.02 |
| 1 | 64K | 3.68 | 4.13 | 3.40 | 3.68 |
| 4 | 64K | 6.35 | 5.87 | 5.32 | 5.56 |
| 8 | 64K | 9.46 | 7.96 | 7.45 | 9.12 |
| 1 | 128K | 5.04 | 5.23 | 4.11 | 4.19 |
| 4 | 128K | 8.54 | 7.80 | 6.76 | 7.31 |
| 8 | 128K | 15.62 | 10.96 | 9.98 | 10.39 |

Seconds from simultaneous release of ready workers until the last returned receipt and evidence capture, median of four repeats. Includes generation and sandboxed tests. Excludes worker preparation and final process teardown. The screening design rotates ABDC, BCAD, CDBA and DACB, changing the starting sequence across cells. Paired percentage savings in [paired.csv](paired.csv) use the median of four within-block differences as a fraction of that block’s control. They can differ from the ratio of the two column medians. The single-worker issue can vary across context sizes. Read comparisons within a row.

## What happened

Hermes received a long, read-only Python source packet and a request to repair a single line. The worker read the faulty line using a tool, saved one change, called a test tool and returned the exact receipt. One issue needed to reject incomplete chunks. Another needed to use the element at rank minus one. The harness checked the streamed call identities and arguments, test markers, one save, exact file tree and final receipt. Source context was repeated. The given tools returned the actual faulty function. This tests tool use with a long prompt. It cannot establish retrieval across a whole project.

All modes used the same opening request within a cell, per-lane cache isolation and a fresh worker and repository per replay. D started with a native chat request and built a checked index concurrently before using token inputs for follow-ups. B and C used token inputs from the first turn. C started empty on the client and reused an unchanged span in subsequent turns. The private adapter handles only this three-tool fixture. It reassembles markup and checks the complete tool before emitting chat events. First-tool time measures actual tool execution. The chat and completions endpoints can differ in grammar, parsing, scheduling and validation. Input and generated token IDs matched on all four turns of an independent replay, [recorded here](matched-inputs.json). The raw endpoint puts prompt IDs under each choice. The initial top-level reader missed them. A reused intent filename also stopped the first pilot after its primer. Both failures were retained and corrected before these comparisons.

For one 64K worker C reached the first tool in 1.50 s versus A at 1.33 s even though C finished the whole job sooner. At eight 64K workers the corresponding medians were 2.22 and 3.04 s. A single worker can pay a different price for moving tokenization off the server.

## Serving and safeguards

Official DeepSeek V4.1 Flash 1214 revision `8108c1f477ea07125394e8be834696f6f9b13cfe`, mixed FP8/FP4 weights. Engine patched vLLM `0.29.1rc1.dev187+gaf1c01499` from spark-ds41f-1107 with 1214 grammar and tokenizer changes. Eight ThinkStation PGX GB10 systems, TP8, switched 200 Gb/s RoCE, TileLang and Sparknet. Adaptive DSpark with five draft positions. Context 131,072, 6 GiB KV per rank, 128 slots, 2 GHz CPU and GPU limits. An independent PGX ran the client. Temperature zero, top-p one, seed 1234, thinking off, natural completion within remaining context. The 32K, 64K and 128K targets were 32,768, 65,536 and 128,000 input tokens.

Across the nine panels the lowest available memory on a serving host was 10.87 GiB against the 8 GiB floor. GPU temperature peaked at 59°C and the board sensor at 61.8°C. All 16 logical RoCE paths carried traffic. No swap-out, OOM or preemption occurred. Sequence counters advanced. The recorded CQ and out-of-buffer errors were zero. See [guards](guards.csv), [waves](waves.csv), [encoding](tokenizer.csv) and [hashes of private receipts](receipts.csv). Jobs per hour in waves.csv are rates extrapolated from an individual wave. Sustained rates remain unmeasured.

## GPU work is separate

On a separate capped GB10, the two-stage version of the packed BF16 vocabulary projection cut the paired median CUDA time at 160, 320 and 640 rows by 24.9%, 26.1% and 29.8%. A second seed and reverse capture order gave 24.9%, 29.4% and 29.3%. Every primary shape won 48/48 paired comparisons per run. Each matched set covered all four variants with eight CUDA graph replays per timing. All tested logits matched the deployed-source control bit-for-bit. These row counts would represent 32, 64 and 128 sessions only if every session supplied five positions. Their frequency in production is unknown.

A is the four-stage control, B the prior three-stage change, C that change with a smaller final tile for some shapes and D the two-stage variant. Splitting the tail lost on one holdout shape. Neither of two separate small-projection screens yielded a qualified change. Input matrices were synthetic. The source hashes of all four control kernels matched the recorded CUDA on every serving rank. Controller and serving PyTorch versions differ. No kernel was installed. A live change requires a new serving window.

[Initial GPU timing](large1-summary.csv) · [Fresh GPU timing](large2-summary.csv) · [Checks](large2-correctness.csv) · [Small inputs](gpu1-summary.csv) · [Second small screen](gpu2-summary.csv)
