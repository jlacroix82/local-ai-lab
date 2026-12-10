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

A prior 16-slot 128K FP8 startup crossed the floor at 7.83 GiB available. An earlier BF16 C8 trial crossed it at 7.99 GiB. The single-slot results qualify cold three-record retrieval. Near-1M coding quality and concurrent capacity remain open. [FP8 startup stop](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/fp8-128k-guard-receipt.json) · [BF16 run stop](https://github.com/jlacroix82/local-ai-lab/blob/7e20e88b46c336b2500941ee013ccb08d63b31e9/data/kimi-k31-tessera-context/2026-12-07/bf16-guard-receipt.json)

## December 7 follow-up on warm prefix reuse

An exact replay of the **1,046,515-token** prompt reached visible output in **3.45 s median** across three runs. A chat turn appended to the same archive and answer reached visible output in **5.64 s**. Both returned the same checked text as the cold prime.

| Near-1M request | Native input | Cached input | First visible token | End to end |
| --- | ---: | ---: | ---: | ---: |
| Cold prime | 1,046,515 | 0 | 2h 7m 24s | 2h 7m 29s |
| Exact replay, median of three | 1,046,515 | 1,046,451 | 3.452 s | 7.313 s |
| One appended turn | 1,046,585 | 1,046,551 | 5.643 s | 9.536 s |

Exact-replay TTFT ranged from **3.420 to 3.453 s**, with 64 input tokens left uncached on each request. The appended request had 34 uncached input tokens. All five near-1M requests returned the same three archive values and stopped naturally after 36 output tokens each. A 16K calibration had already passed both reuse checks on this build. [Request and cache receipts](https://github.com/jlacroix82/local-ai-lab/blob/94b7bf52400027d89d72ec8f9710536c6ebeaeba/data/kimi-k31-tessera-context/2026-12-07-warm/requests.csv)

The follow-up kept the same weights, TP8 fleet, one slot, 1,048,576-token INT4 KV pool and 2 GHz caps. It used the v0.6.2 minimum-prefix build with reuse enabled, a 512-token minimum match, and DSpark off. The single-slot DSpark path starts its prefill at token zero. The cold prime matched the earlier near-1M request body and rendered token hash. The timed warm requests followed immediately on the same process. These measurements cover a retained prefix for one session. [Warm profile](https://github.com/jlacroix82/local-ai-lab/blob/94b7bf52400027d89d72ec8f9710536c6ebeaeba/data/kimi-k31-tessera-context/2026-12-07-warm/profile.json) · [Pinned solo DSpark prefill](https://github.com/kindlingai/tessera/blob/815a1757033315f846a6bf80e71aa1c95c1cc82b/engine/hooks/src/spec_wire.rs#L304-L336)

Across the follow-up, the lowest sampled available RAM was **10.928 GiB**. Temperatures peaked at **75°C GPU** and **79.8°C ACPI**. Both RoCE rails on all eight ranks recorded RDMA writes with zero new adapter retransmits, and the service shut down cleanly. [Resource readbacks](https://github.com/jlacroix82/local-ai-lab/blob/94b7bf52400027d89d72ec8f9710536c6ebeaeba/data/kimi-k31-tessera-context/2026-12-07-warm/resources-by-rank.csv) · [RoCE counters](https://github.com/jlacroix82/local-ai-lab/blob/94b7bf52400027d89d72ec8f9710536c6ebeaeba/data/kimi-k31-tessera-context/2026-12-07-warm/roce-by-rail.csv)

## December 10 prefill row screen

**Preliminary.** Tessera 0.6.3 used the same EXLR8-k1p5 weights, two slots, INT4 KV, BF16 wire, no speculation and no prefix reuse on eight Sparks with 2 GHz CPU and GPU caps and an 8 GiB memory floor. The only intended local change was the prefill row budget. Both local arms used the same checked archive fixtures, with zero cached tokens in each reported cold measurement. [Tessera source](https://github.com/kindlingai/tessera/tree/1422f5598fcd8f60476178db83ecacfb6450a11c)

| Cold TTFT | Before · 128 rows | After · 256 rows | Local reduction | Outside · kimi-fast v1.4.0 |
| --- | ---: | ---: | ---: | ---: |
| 8K class, about 7,171 native tokens | 28.2 s | 21.7 s | 23.1%, 3 pairs | 10.38 s at 9,103 tokens |
| 32K class, about 30,723 native tokens | 128.5 s | 94.7 s | 26.4%, 3 pairs | 41.13 s at 36,022 tokens |
| 128K class, about 129,023 native tokens | 541.8 s | 407.7 s | 24.7%, 2 pairs | 176.98 s at 143,669 tokens |

Local medians use only the same completed cold fixture repeats in each boot. The outside numbers are separate published references from six Sparks. They use different prompts, timing conditions, and network software. The third 128K cold repeat on 256 rows was never reached. The 128-row arm completed. During the 256-row arm the controller lost SSH connectivity to all eight nodes and one long interference stream ended without its terminal usage. The 512-row and FP8 wire arms produced no measurements.

![Matched local cold TTFT at 128 and 256 rows and separate 128K context references](../media/kimi-k31-tessera-context/2026-12-10-row-screen.png)

[Per-request CSV including the incomplete stream](../data/kimi-k31-tessera-context/2026-12-10-row-screen/requests.csv) · [Pinned outside benchmarks](https://github.com/knapcio/kimi-fast/blob/a1d725d761cd0a84c0b013b58262c5a875d414e7/docs/benchmarks.md) · [Lab comparison index](../docs/comparisons.md)
