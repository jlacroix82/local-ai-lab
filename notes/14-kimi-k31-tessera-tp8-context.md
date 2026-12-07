# Kimi K3.1 Pro on Tessera TP8 reached near-1M cold context

- **Status** — Measured cold context and checked retrieval
- **Run date** — 2026-12-07
- **Run IDs** — `tunectx1207-fp8-256k-d4` and `tunectx1207-int4-1m-d4`
- **Suggested section** — Lab Notes
- **Source revision** — [Tessera at `815a1757`](https://github.com/kindlingai/tessera/tree/815a1757033315f846a6bf80e71aa1c95c1cc82b) · [Build and run settings](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/METHOD.md)

## Finding

Eight capped DGX Sparks processed **1,046,515 cold input tokens** in a configured **1,048,576-token** window. Kimi returned the three linked archive values correctly and stopped normally. INT4 KV made room for the larger cache with the same model weights. The first visible token arrived after **2h 7m**.

![Cold TTFT increased from 12m 32s at 129,023 input tokens to 2h 7m at 1,046,515 input tokens. FP8 KV served the first two rungs and INT4 served the last two.](../media/kimi-k31-tessera-context/cold-context-ttft.png)

## Setup

- **Hardware** — Eight 128 GB GB10 systems, two switched RoCE rails, 2 GHz CPU and GPU caps, and an 8 GiB available-RAM floor. The temperature cutoffs were 80°C GPU and 90°C ACPI.
- **Model** — Kimi K3.1 Pro EXLR8 K1.5 at the pinned `84b2e312` quant revision, with MXFP8 dense weights. Both profiles used the same checkpoint. [Pinned weights](https://huggingface.co/kindlingai/Kimi-K3.1-Pro-exlr8-k1p5/tree/84b2e312cd722750104c1730ec89d468ef56760b)
- **Runtime** — Tessera v0.6.2 with the Kimi DSpark sharding change, depth four, 128 prefill rows, and one active slot. The FP8 run configured 262,144 total tokens. The INT4 run configured 1,048,576 total tokens and used a single checkpoint reader per rank. [Runtime identities](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/profiles.json)
- **Workload** — One cold request per length with thinking off, temperature zero, and natural completion. The model resolved three current records near the beginning, middle, and end of the prompt among 12 distractors. The API reported zero cached input tokens for every request.

## Results

| Rung | Native input tokens | KV cache | First visible token | Effective cold input tok/s | Exact retrieval |
| --- | ---: | --- | ---: | ---: | --- |
| 128K | 129,023 | FP8 | 12m 32s | 171.52 | Pass |
| 256K | 260,094 | FP8 | 25m 32s | 169.75 | Pass |
| 512K | 522,230 | INT4 | 55m 47s | 156.04 | Pass |
| Near 1M | 1,046,515 | INT4 | 2h 7m | 137.34 | Pass |

The near-1M request completed in 7,622.97 seconds. Its lowest sampled available RAM was **13.13 GiB**, and temperatures peaked at **74°C GPU and 78.1°C ACPI**. INT4 startup briefly reached **9.165 GiB** available. Both RoCE rails on all eight ranks recorded RDMA writes with zero new adapter retransmits during each request. The fleet passed both live runs without a guard trip. [Per-request CSV](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/context-ladder.csv) · [Rank resources](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/resources-by-rank.csv) · [Dual-rail counters](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/roce-by-rail.csv)

The header-only model estimated **12.87 GiB** of KV per rank at 1M with INT4 and **16.62 GiB** with FP8. Those are allocation estimates for the one-slot profile. The live 1M test used INT4. [Sizing CSV](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/metadata-sizing.csv)

## Evidence and reproduction

The evidence commit records profile and build hashes, calibrated and timed requests, normalized per-rank guard readbacks, dual-rail counters, and the chart. [Evidence directory](https://github.com/jlacroix82/local-ai-lab/tree/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07) · [Chart at the evidence commit](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/media/kimi-k31-tessera-context/cold-context-ttft.png)

## Limitations

A prior 16-slot 128K FP8 startup crossed the floor at 7.83 GiB available. An earlier BF16 C8 trial crossed it at 7.99 GiB. The single-slot results here qualify cold three-record retrieval. They leave near-1M coding quality, concurrent capacity, and warm-cache TTFT open. [FP8 startup stop](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/fp8-128k-guard-receipt.json) · [BF16 run stop](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/bf16-guard-receipt.json)
