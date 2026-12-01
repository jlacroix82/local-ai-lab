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
