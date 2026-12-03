# Amazon Ergo’s packed experts ran on GB10

- **Status** — Measured preflight
- **Run date** — 2026-12-01
- **Run ID** — `2026-12-01-gb10-preflight`
- **Suggested section** — Lab Notes
- **Source revision** — [Amazon Ergo MXFP4 at 5700ec7d](https://huggingface.co/Amazon-FMR/Ergo/tree/5700ec7df58ec686f71aff5705e640c03aa530f9). The [runtime record](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/METHOD.md) pins both ARM64 image manifests.

## Finding

Two experts from the released Amazon Ergo checkpoint ran in packed MXFP4 on one GB10. At one input row and one routed expert, Marlin took **0.230 ms** versus **0.666 ms** for a dequantized BF16 control. The combined output differed from an independent FP32 reference by **0.32% relative RMS**. The unmodified vLLM image also generated eight tokens from a small synthetic Ergo checkpoint with explicit Marlin. The stock SGLang configuration stopped at its capability check on SM121.

## Setup

- **Hardware** — Single-rank probes on 128 GB GB10 systems. CPU and GPU caps were 2 GHz, the available-memory floor was 8 GiB, and the GPU and ACPI cutoffs were 80°C and 90°C.
- **Model** — Two layer-1 experts from the official MXFP4 checkpoint and a separate synthetic four-layer checkpoint for the engine test. The official release has 65 shards totaling **583.07 GiB**, including **535.50 GiB** of packed routed-expert weights and scales. At EP8 that component alone accounts for **66.94 GiB per rank** before dense weights, KV cache and working buffers.
- **Runtime** — SGLang release image at `2bbb1c9c8748` and vLLM release image at `76fa1e0c83d2`. The vLLM probe used Triton attention, the Marlin expert backend, eager execution and no speculation.
- **Workload** — An isolated expert operation with released weight slices, a 48-token synthetic prefill followed by eight greedy tokens, and an offline parser replay using the official tokenizer.

## Results

| Expert inputs | Packed MXFP4 Marlin | Dequantized BF16 control | Relative RMS error against FP32 |
| --- | ---: | ---: | ---: |
| 1 row, 1 route | 0.230 ms | 0.666 ms | 0.320% |
| 1 row, 2 routes | 0.388 ms | 1.330 ms | 0.279% |
| 8 rows, 2 routes per row | 0.421 ms | 1.322 ms | 0.302% |

The kernel timings are medians of seven groups of 24 calls after warmup. Both paths include expert-output normalization and the weighted sum. The packed paths also returned identical raw expert rows when supplied different router weights, which is required before applying each route’s normalization. The BF16 control uses ordinary PyTorch matrix multiplications. The probes ran with the resident workloads still loaded and checked for idle requests before admission.

![The three single-device expert shapes took 0.230, 0.388 and 0.421 milliseconds in Marlin, versus 0.666, 1.330 and 1.322 milliseconds in BF16.](../media/amazon-ergo-gb10/expert-latency.png)

In vLLM, the 90th-percentile absolute log-probability difference was **0.0875** across 55 token positions, below the preset **0.10** gate. The largest difference was **0.9938**. All **six** offline protocol checks passed, including two streamed calls with Unicode and nested arguments and one fixture save per call.

The patched SGLang run also generated all eight tokens. The cold attempt hit the scheduler watchdog during compilation. The first retry generated tokens but exposed a prompt-score alignment bug in the evaluator. With a retained compile cache and scoring aligned by token position, all 55 positions were compared. The 90th-percentile absolute log-probability difference was **0.0527** and the largest difference was **1.9820**. [SGLang results and retries](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/sglang-synthetic.json)

## Evidence and reproduction

- [Expert latency CSV](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/expert-latency.csv), [raw kernel timings and numerical checks](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/packed-experts.json), and [checkpoint and shard identities](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/checkpoint.json).
- [vLLM synthetic token scores](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/vllm-synthetic.json) and [offline parser results](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/offline-protocol.json).
- [Attempt ledger](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/attempts.csv), [safety readings](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/data/amazon-ergo-gb10/2026-12-01-gb10-preflight/safety-summary.json) and [figure](https://github.com/jlacroix82/local-ai-lab/blob/b9a43683d0e0d57393c177dce9ddf3b2557d5aa3/media/amazon-ergo-gb10/expert-latency.png).

## Limitations

The expert chart measures a selected component on one GB10, with up to two routes per input row. The trained checkpoint uses eight routes per token. The synthetic checkpoint and authored tokenizer streams exercise runtime and parser behavior. Real generated tool calls, checked coding work, full-checkpoint memory fit, multi-node RoCE and token throughput remain unmeasured.

The trial preserved two SHA-256-verified release shards and paused staging after intermittent management connectivity. A TP8 serving comparison still needs the complete checkpoint, a staged runtime on every rank and reliable control of the cluster.

## December 1 follow-up on the full checkpoint

- **Status** — TP8 speed matrix and TP4 short probes measured. TP4 stopped at the longer C4 warm-up.
- **Run IDs** — `ergo-lab-tp8-191851` and `ergo-lab-tp4-212233`.

All 65 shards of the 583.07 GiB release passed SHA-256 verification. TP8 kept the full model resident and completed all 12 timed waves on eight GB10s. The code workload reached **4.22 tok/s at C1** and **11.47 aggregate tok/s at C4**. The earlier four-layer checkpoint experiment was a separate loading check. [Pinned checkpoint](https://huggingface.co/Amazon-FMR/Ergo/tree/5700ec7df58ec686f71aff5705e640c03aa530f9)

The full-model screen used 2 GHz CPU and GPU caps, a 2 GiB KV cache per rank, an 8,192-token configured context limit, eager Marlin and Triton attention. Speculation and prefix caching were disabled. The client sent 1,024 native prompt tokens and requested 64 forced output tokens. Each cell reports the median of three waves with all requested tokens received. [Method and runtime](../data/amazon-ergo-gb10/2026-12-01-tp4-tp8/METHOD.md)

| Prompt and load | TP8 decode tok/s | TP8 whole-wave tok/s | TP8 time to first token |
| --- | ---: | ---: | ---: |
| C1 code | 4.22 | 3.78 | 1.59 s |
| C1 prose | 4.19 | 3.87 | 1.54 s |
| C4 code | 11.47 | 10.53 | 7.65 s |
| C4 prose | 11.25 | 10.28 | 8.51 s |

All four streams overlapped in every C4 wave. Both RoCE rails carried transmit and receive traffic on all eight ranks, with zero increase in receive errors. Minimum sampled available RAM was 16.83 GiB. Peak GPU and ACPI temperatures were 51°C and 55.2°C.

Both Python repairs passed their independent tests. Both tool cases returned `SAVED` with zero tool calls, and the fixture recorded zero saves. These four cases are a small behavior check. They use natural completions while the speed waves use forced output lengths.

### Startup attempts and TP4

The first TP8 startup rejected four ranks that had 93.03–96.12 GiB of CUDA free memory against the 97.35 GiB startup requirement. The second stopped when host-wide swap-out crossed the experiment's 32 MiB cumulative cap during loading. The measured TP8 run used a lower startup requirement, incremental file-cache advice and separate startup and serving swap-out limits. The explicit KV allocation stayed at 2 GiB per rank.

The full checkpoint exceeds the RAM capacity of four nodes. The 32-layer SSD-backed profile reached the API, produced its first native token 70.28 seconds after a 128-token request and tripped the head's swap guard before finishing the eight-token warm-up. The client disconnected at 84.55 seconds after receiving one token. The 42-layer profile raised head RAM availability by about 22 GiB during startup. Its first attempt stopped on a short host swap burst at 45.78 GiB free. The successful startup used the revised stall-aware guard. The event record retains the failed attempts.

### First completed TP4 probes

The 42-layer SSD-backed run reached API readiness in **47 minutes 19 seconds**. vLLM reported 57.20 GiB of model memory per rank, down from 78.45 GiB in the earlier 32-layer profile. This run completed all three short probes. At C4 it streamed all 32 requested tokens in 205.50 seconds, with four overlapping decode streams and identical eight-token sequences across the four responses.

| C1 input tokens | Layout | First token | Total time | Decode tok/s |
| ---: | --- | ---: | ---: | ---: |
| 128 | TP4, SSD-backed | 131.15 s | 199.32 s | 0.103 |
| 128 | TP8, resident | 3.06 s | 6.84 s | 1.854 |
| 1,024 | TP4, SSD-backed | 221.57 s | 273.49 s | 0.135 |
| 1,024 | TP8, resident | 1.57 s | 3.24 s | 4.188 |

Each paired C1 probe used the same input IDs and returned the same eight output IDs. The resident layout finished about 29 times sooner at 128 input tokens and 84 times sooner at 1,024. Each result is a single warm-up probe. Both the rank count and expert residency differ between layouts.

![At 1,024 input tokens, total latency was 273.49 seconds on SSD-backed TP4 and 3.24 seconds on resident TP8, with identical eight-token outputs.](../media/amazon-ergo-gb10/tp4-tp8-probes.png)

On TP4 both coding requests hit the 240-second client timeout before a completed patch could be scored. Both tools returned `SAVED` with zero tool calls or saves, matching the observed TP8 behavior. These probes evaluate this runtime and the specified prompts and timing conditions.

### Where TP4 stopped

At C4 and 1,024 input tokens per request, three TP4 warm-up streams timed out before their first token at about 240 seconds. The fourth returned one token before vLLM raised `RPC call to sample_tokens timed out` at about 300 seconds. The four-request wave delivered zero complete responses. The warm-up gate stopped TP4 before it began the 64-output speed matrix. TP8 completed that matrix at C1 and C4.

The final TP4 run had at least 36.73 GiB of available RAM in the sampled traces. GPU and ACPI temperatures peaked at 51°C and 58.4°C. NCCL selected both RoCE devices on all four ranks. The run ended at the engine timeout, with the memory and temperature guards clear. The saved port-counter deltas cover the completed TP8 run.

### Follow-up evidence

- Native token rates, whole-wave timing and fixture outcomes. [TP8 speed waves](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/waves.csv) · [Checked tasks](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/checked-tasks.csv)
- Short paired probes and the longer TP4 warm-up failure. [Probe timings](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/short-probes.csv) · [Paired output checks](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/probe-token-parity.json) · [TP4 C4 failure](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/tp4-c4-failure.json)
- Build and checkpoint identities, run conditions, rank telemetry and the patches used for the measured layouts. [Method](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/METHOD.md) · [Run identities and telemetry](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/environment.json) · [SSD expert patch](https://github.com/jlacroix82/local-ai-lab/blob/127f1736dc17258384556da94795b93e9fa363c7/data/amazon-ergo-gb10/2026-12-01-tp4-tp8/ssd-expert-loading.patch)

## December 2 follow-up on topology, context and DSpark

- **Run dates** — December 2–3, 2026, Eastern time
- **Status** — Measured with fit limits and request deadlines recorded

TP8 was the only tested layout with enough RAM to keep the full 583.07 GiB checkpoint resident. I used the same first four layers for a separate scaling control on one, two, four and eight GB10s. TP4 led that control at C4. All 48 control waves completed, and both RoCE ports carried traffic on each participating multi-node rank. The CPU and GPU caps stayed at 2 GHz. [Test method and exact runtime identities](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/METHOD.md).

| Layout | Ideal weight GiB/rank, full checkpoint | Four-layer C1 code tok/s | Four-layer C4 aggregate code tok/s |
| --- | ---: | ---: | ---: |
| TP1 | 583.07 | 27.00 | 72.01 |
| TP2 | 291.53 | 51.30 | 127.77 |
| TP4 | 145.77 | 57.77 | 177.99 |
| TP8 | 72.88 | 56.66 | 168.78 |

![The four-layer control peaked at 178 tok/s on TP4 C4. Resident full-model TP8 rose to 19 code tok/s at C16.](../media/amazon-ergo-gb10/ergo-topology-2026-12-02.png)

The resident full model at TP8 delivered **4.03, 7.07, 11.36, 15.66 and 19.04 aggregate code tok/s** at C1, C2, C4, C8 and C16. Each cell used 1,024 input tokens and exactly 64 generated tokens per request. All 16 streams overlapped in the six C16 code and prose waves. Median first-token time for code was 1.63 seconds at C1, 10.00 at C8 and 24.89 at C16. Minimum headroom was 13.31 GiB, and the hottest sampled GPU and ACPI readings were 64°C and 66.6°C. [Wave summaries](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/speed-cells.csv) · [Thermal and memory evidence](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/environment.json).

### Full-checkpoint TP2 on SSD

The two-node trial loaded the full official checkpoint with 56 of 63 routed layers backed by local SSD on each rank. API readiness took **1 h 55 min 36 s**. vLLM reported 54.14 GiB of model memory per rank, and the test created 238 GiB of local scratch per rank. Minimum available memory was 34.54 GiB over startup and serving and 40.19 GiB during serving. Peak GPU and ACPI readings were 48°C and 51.6°C. [Startup and guard receipts](https://github.com/jlacroix82/local-ai-lab/blob/d036ae0cbfcef0bd89065a5bade8f2b4b64f985f/data/amazon-ergo-gb10/2026-12-02-topology-suite/tp2-ssd-receipt.json) · [Exact runtime identities](https://github.com/jlacroix82/local-ai-lab/blob/d036ae0cbfcef0bd89065a5bade8f2b4b64f985f/data/amazon-ergo-gb10/2026-12-02-topology-suite/environment.json).

At 16 input tokens and C1, TP2 took **105.65 s to first token** and **219.68 s** to deliver eight output tokens at **0.061 tok/s** during decode. Its eight token IDs matched the earlier TP4 SSD probe, which finished in 99.38 s at 0.175 tok/s. At 128 input tokens, the first token took 230.88 s and the runner recorded a deadline after 306.07 s with four of eight requested tokens. The test stopped at the C1 gate. The teardown reclaimed the 238 GiB of per-rank test scratch and verified the canonical checkpoint identity. [Probe timings and partial stream outcome](https://github.com/jlacroix82/local-ai-lab/blob/d036ae0cbfcef0bd89065a5bade8f2b4b64f985f/data/amazon-ergo-gb10/2026-12-02-topology-suite/tp2-ssd-screen.csv) · [Output parity and cleanup receipt](https://github.com/jlacroix82/local-ai-lab/blob/d036ae0cbfcef0bd89065a5bade8f2b4b64f985f/data/amazon-ergo-gb10/2026-12-02-topology-suite/tp2-ssd-receipt.json).

### Prompt processing and foreground latency

The median server-observed cold prefill rates were **630 code and 623 prose tok/s at 2K**, and **456 code and 469 prose tok/s at 16K**, with zero cache hits in all 12 trials. The 262,144-token profile accepted 261,120 native input tokens. The raw one-token prompt reached first output in 706.40 seconds cold, 1.17 seconds on replay and 0.68 seconds on the 27-token append. Replay returned a different first token at 32K, 64K and near 256K. The 128K replay matched its cold first token. [Cold prefill evidence](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/prefill.csv) · [Cache and context evidence](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/context.csv).

![At 261,120 native tokens, the first token took 706 seconds cold, 1.17 seconds on replay and 0.68 seconds after appending 27 tokens.](../media/amazon-ergo-gb10/ergo-context-cache-2026-12-02.png)

The short foreground request reached its first token in **1.25 seconds** at the idle median and **140.86 seconds** behind three cold 16K requests. The engine recorded **135.99 seconds** of median queue time in the loaded case. Each condition had three probes. [Foreground receipts](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/foreground.csv).

### DSpark and checked work

The official DSpark draft ran at 8K with the same target weights, 2 GiB KV allocation and four sequence slots as the saved 8K draft-off control. On the same inputs, C1 code rose from **4.22 to 11.43 tok/s**, C1 prose from **4.19 to 12.65**, C4 code from **11.47 to 13.89**, and C4 prose from **11.25 to 19.22**. The control and candidate ran in separate boots. The executable code pilot passed all three fixes in both profiles, with identical visible code and 190 total generated tokens in each. Time for those three checked results was **50.74 seconds** on the resident base and **10.29 seconds** with the draft. The base used the longer-context profile for this code pilot. Exact output token IDs matched in 15 of 30 separate fixed-output comparisons with the saved 8K control. [Draft checkpoint](https://huggingface.co/Amazon-FMR/Ergo-dspark/tree/dd6ea892381880c614a3b6167efb37ebd6dc781f) · [Speculation evidence](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/draft-evidence.json).

The original state-changing tool prompts returned `SAVED` and produced zero saves in both profiles. The draft-off public pilot scored 6/6 on the selected HumanEval cases and 6/8 on strict IFEval. Every one of those public pilot replies stopped naturally. [Checked coding, tool and public pilot results](https://github.com/jlacroix82/local-ai-lab/blob/22f06e1506c1aea3b98e3712c99098c4d80764db/data/amazon-ergo-gb10/2026-12-02-topology-suite/quality-pilots.json).

### Natural chat follow-up

The fresh draft-off boot reached 4.04 tok/s at C1 code and 11.31 tok/s at aggregate C4 code on those same 1K/64 requests. Only 17/30 output-token sequences matched between the two draft-off boots, the same count observed between the fresh control and the draft run. The fresh boot had the 256K context and isolated cold requests. Both observations include variation across boot and workload scheduling. [Matched controls](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/draft-evidence.json).

The result-dependent tool fixture streamed the required nested arguments, including Unicode and null, and saved exactly once with auto selection in both thinking modes. The assistant used the fixture's generated receipt. With thinking off the first complete executable tool call arrived in 13.51 seconds. Forced selection emitted a valid call but ended with `stop`, so the fixture recorded zero effects for that case. BFCL simple Python scored 20/24, with four replies that returned zero calls. The five-case MATH-500 sample scored 4/5 and included one 240-second client read timeout. [Protocol and public cases](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/quality-pilots.json).

The chat coding fixture places two parts of a ledger specification far apart in the prompt and checks the generated Python against an independent evaluator. All measured replies ended naturally.

| Actual native input tokens | First attempt | Cached replay |
| ---: | --- | --- |
| 32,610 | Passed in 101.71 s, zero cached tokens | Passed in 31.48 s, 32,576 cached tokens |
| 130,913 | Failed signed rounding in 317.32 s, zero cached tokens | Same failure in 24.31 s, 130,880 cached tokens |
| 260,961 | Passed in 798.51 s with 25,984 cached tokens | Passed in 27.12 s, 260,928 cached tokens |

The 32K replay produced different visible text with the same parsed Python structure. A separate cold run with a new cache identity passed and matched the first cold reply. At 130,913 tokens the model chose floor division for a negative value, and the held regression check caught it in both cache states. The near-256K replies matched exactly and passed. The first near-256K coding attempt caught a shared prefix from an earlier case, and the separate raw capacity probe verified a zero-cache input at 261,120. [Checked context measurements](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/checked-context.csv).

### Short 400-token prompts

The corrected prompt reader completed three code and three prose waves at both C1 and C4 using the pinned SparkDash prompt generator. The C1 code prompt contained 58 native tokens and the prose prompt 29. Median decode was **4.12 code and 4.15 prose tok/s at C1** and **16.14 code and 16.10 prose tok/s aggregate at C4**. Median C4 time to first token was 1.26 seconds for code and 1.01 seconds for prose. One C4 code stream had a repetitive output tail and remains in the totals. The first attempt at this lane stopped during prompt import and produced no timed waves. [Short decode rows and method](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/speed-cells.csv).

The separate C1 style medians were **3.91 tok/s for JSON**, **3.92 for rewrite**, **3.91 for explanation**, and **3.95 for story**, over three waves each. Rewrite used an 80-token output. The other style samples used 300. These are matched format and timing checks for Ergo. [Style rows](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/speed-cells.csv).

During the follow-up, minimum sampled available memory was 13.10 GiB and peak GPU and ACPI temperatures were 62°C and 63.2°C. Both RoCE ports carried traffic on all eight ranks. The port with the smaller send-plus-receive counter on each rank accounted for 48.6–49.4% of its total. Both original Qwen routes returned checked replies after the window. [Guard receipts](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/environment.json) · [Fabric counters](https://github.com/jlacroix82/local-ai-lab/blob/0380f09e454560634854825d86121177ec7349e4/data/amazon-ergo-gb10/2026-12-02-topology-suite/roce-counters.csv).

### Extended TP8 context and expert parallelism

The 8K expert-parallel-off control exited before API readiness on all eight ranks. This Ergo build applies normalization to each expert's complete output before combining the selected experts. Its implementation requires expert parallelism when TP exceeds one. [EP-off rank outcomes](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/ep-off-evidence.json).

The separate C1 profile with expert parallelism enabled used 8.25 GiB of KV per rank and a 1,048,576-token limit. The engine reported 1,073,286 effective cache tokens, equivalent to 1.02 requests at the configured limit. The 522,625-native-token Python task passed cold in **1,976.74 s** and on replay in **27.35 s** with 522,624 cached tokens. Cold server prefill took **1,950.81 s** at **267.90 native input tok/s**. Replay reached the engine's first token in 0.261 s. The two replies contained different Python code, and both passed the same independent evaluator. [Extended checked context](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/checked-context.csv).

The follow-up submitted **1,046,913 native input tokens** and shared 522,490 initial IDs with the 512K prompt. The live cache lookup queried all 1,046,913 tokens and returned zero hits. The client timed out during cold prefill after **3,700.24 s**, with the last active sample at 75.7% KV pool occupancy. This leaves 522,625 tokens as the longest checked completion in this campaign. The verified source configuration uses a 512-token local-attention window between global-attention layers. Losing the cached local tail when the earlier prompt was rewritten is a plausible explanation for the miss. [Extended checked context](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/checked-context.csv) · [Live cache counter deltas](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/extended-cache-observations.json) · [Pinned model configuration](https://huggingface.co/Amazon-FMR/Ergo/blob/5700ec7df58ec686f71aff5705e640c03aa530f9/config.json).

Minimum available memory during the extended run was 10.88 GiB. Peak GPU and ACPI temperatures were 72°C and 75.5°C. The request ended at the client read deadline with the memory and thermal guards clear. [Extended-profile guard evidence](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/environment.json).

A separate four-layer TP2 control reproduced the cache distinction. Extending a 4,096-token prompt to 7,800 tokens by exact append reused all 4,096 tokens in each of three waves. Rewriting the last 135 tokens of the earlier prompt before extending reused zero tokens in each of three waves, despite sharing the first 3,961 IDs. Median first-token times for the follow-ups were 0.536 seconds for append and 1.060 seconds for rewrite. All 18 probes completed across the cold, replay and follow-up phases. Both original Qwen routes passed their recovery checks after the TP8 window and stayed online during the TP2 control. [Append and rewrite receipts](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/prefix-followup-control.csv) · [Service recovery evidence](https://github.com/jlacroix82/local-ai-lab/blob/1ce8854ebb7c016dbc57ca1569360f0a6181f947/data/amazon-ergo-gb10/2026-12-02-topology-suite/environment.json).
