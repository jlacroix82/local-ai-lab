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
