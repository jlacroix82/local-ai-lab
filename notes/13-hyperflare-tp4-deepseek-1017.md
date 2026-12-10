# DeepSeek 1017 on Hyperflare TP4 reached near-1M cold context

- **Status** — Measured serving, retrieval and a checked Hermes pilot
- **Run date** — 2026-12-04
- **Run ID** — `hyperflare-tp4-2026-12-04`
- **Suggested section** — Lab Notes
- **Source revision** — [Hyperflare at `8da73911`](https://github.com/NVIDIA/hyperflare-inference/tree/8da73911d70d0fd694c3bb81fbc6edd4bfe4d189) · [Signed core and exact run settings](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/METHOD.md)

## Before, after, and outside reference

![C16 and C32 sustained decode for both local Engram profiles and the publisher reference](../media/hyperflare-tp4/scorecard.png)

| Metric | Ours · 1 GiB Engram | Ours · 8 GiB Engram | Outside · 22 GiB Engram |
| --- | ---: | ---: | ---: |
| C16 sustained decode | 317.6 tok/s | 291.3 tok/s | 342.6 tok/s |
| C32 sustained decode | 442.8 tok/s | 466.8 tok/s | 500.8 tok/s |
| C8 Hermes checked | 6/8 | 5/8 | No matched pack |
| Lowest rank RAM | 25.32 GiB | 18.40 GiB | No matched reading |

The sustained workload uses an 8K prompt. The publisher used a larger KV pool and did not publish the exact clocks or request traces. Our 8 GiB profile gained at C32, while 1 GiB led at C16 and retained more memory. [Local method and evidence](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/METHOD.md) · [Publisher card](https://huggingface.co/local-inference-lab/DeepSeek-V4.1-Flash-1017-FLARE/blob/83d81800620ce1ad3a6b0dbf0b091276f348726d/README.md)


## Finding

Four capped DGX Sparks served **1,040,384 cold input tokens** and retrieved an exact key placed one-third of the way into the prompt. The 8 GiB Engram cache lifted sustained C32 decode and gave up about 7 GiB of available RAM. The 1 GiB profile led at C16, and the historical Pico DSpark run finished more checked Hermes jobs at C8.

![Three charts show sustained decode at C1 through C32 for both local Engram caches and the publisher reference, cold retrieval taking 25.6, 52.9 and 113.5 seconds, and 306.4, 286.9 and 432.5 checked Hermes jobs per hour for Flare 1 GiB, Flare 8 GiB and Pico DSpark.](../media/hyperflare-tp4/hyperflare-tp4-2026-12-04.png)

## Setup

- **Hardware** — Four 128 GB GB10 systems, dual switched 200 Gb/s RoCEv2 rails, 2 GHz CPU and GPU caps and an 8 GiB available-memory floor.
- **Model** — The production-signed Local Inference Lab DeepSeek V4.1 Flash 1017 GB10 package at `ecc7fdb4e72a52036ad520f2d2fab4fb2431d523`. The verified identity is the signed package. The publisher's current card lists the same core ID and the outside baseline. [Publisher card at `83d81800`](https://huggingface.co/local-inference-lab/DeepSeek-V4.1-Flash-1017-FLARE/blob/83d81800620ce1ad3a6b0dbf0b091276f348726d/README.md)
- **Runtime** — Native ARM64 Hyperflare with TP4, adaptive MTP up to seven drafts, an approximately 1.05M-token logical KV pool per rank and disk-backed Engram with resident scales. The cache comparison used **1 GiB** and **8 GiB** of Engram row cache per rank.
- **Workload** — Published-method 8K sustained decode, cold and replay prefill, capped code and prose waves, a C1 retrieval ladder and naturally completed Hermes coding and tool jobs. Both Flare profiles used the core's effective temperature of 1.0.

## 1 GiB versus 8 GiB Engram

| Sustained 8K decode | 1 GiB | 8 GiB | Publisher mean, 22 GiB |
| --- | ---: | ---: | ---: |
| C1 | 63.4 tok/s | 69.8 tok/s | 74.5 tok/s |
| C4 | 147.0 tok/s | 148.8 tok/s | 169.1 tok/s |
| C16 | 317.6 tok/s | 291.3 tok/s | 342.6 tok/s |
| C32 | 442.8 tok/s | 466.8 tok/s | 500.8 tok/s |

Each local cell measured about 30 seconds of native output after readiness. All 32 streams were decoding in both timed C32 cells. The publisher used an 8.24M-token KV pool per rank. Its exact request traces and clock settings were unavailable. In a separate cold fixed-work test, all **468** requests completed. With 1 GiB, C32 code produced **177.2 tok/s end to end** at 256 output tokens per request. The median wave's last stream waited **30.27 s** for its first token. [Pinned benchmark runner](https://github.com/local-inference-lab/llm-inference-bench/tree/13ffdf582ef271645a8b75fa7902ecf15f600c24) · [Fixed-work waves](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/fixed-work-waves.csv)

| Local measurement | 1 GiB | 8 GiB |
| --- | ---: | ---: |
| Cold 8K time to first token | 0.859 s | 0.862 s |
| Cold 32K time to first token | 3.137 s | 3.145 s |
| Cold 128K time to first token | 12.446 s | 12.433 s |
| Cold 128K effective input rate | 10,532 tok/s | 10,542 tok/s |
| Exact 128K replay time to first token | 63.1 ms | 63.5 ms |
| C16 capped code, end to end | 157.5 tok/s | 152.7 tok/s |
| C16 capped prose, end to end | 135.0 tok/s | 137.1 tok/s |
| Minimum sampled available RAM | 25.32 GiB | 18.40 GiB |

Three cold repetitions per length used zero KV prefix hits. The exact replays reused all **131,072** input tokens and returned the original visible output. Engram evictions across the three 128K trials fell from **47,893 to 36** with 8 GiB. The last two trials' combined Engram reads fell from **149 MiB to 0.15 MiB** as they reused rows from the same source text. First-token latency held around 12.4–12.5 s. I kept **1 GiB** as the baseline because it preserved more headroom and the larger cache had mixed throughput results. [Prefill receipts](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/prefill.csv) · [Resource readbacks](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/resources.csv)

## Near-1M context

| Native input tokens | First token | Effective input tok/s | Exact retrieval |
| ---: | ---: | ---: | --- |
| 262,144 | 25.60 s | 10,239 | Pass |
| 524,288 | 52.94 s | 9,903 | Pass |
| 1,040,384 | 113.52 s | 9,165 | Pass |

Each C1 retrieval used the 8 GiB profile, zero cached prompt tokens and a natural six-token answer. Across the ladder the lowest sampled available RAM was **19.18 GiB**. GPU and ACPI peaks were **69°C** and **72.9°C**. Both RoCE rails carried traffic on every rank, with zero increase in the port receive-error counters. [Context-ladder CSV](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/context-ladder.csv) · [RoCE counters](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/roce-counters.csv)

## Hermes compared with Pico

| C8 on the same 64K tasks | Strictly passed | Wave time | Checked jobs/hour | Median first executed tool, passing jobs |
| --- | ---: | ---: | ---: | ---: |
| Hyperflare MTP7, 1 GiB | 6/8 | 70.51 s | 306.4 | 52.62 s |
| Hyperflare MTP7, 8 GiB | 5/8 | 62.74 s | 286.9 | 52.46 s |
| Historical Pico DSpark | 8/8 | 66.59 s | 432.5 | 60.87 s |

Flare got to the first executed tool sooner among passing jobs. Pico completed every job under the strict rules. With 1 GiB, one patch failed the fixture's code rules and another called the checker before saving. With 8 GiB, all eight jobs reached the correct final state, and three failed the workflow check for extra or out-of-order calls. The checker recorded one persisted write per job. Each C8 cell was one wave, with slightly different rendered prompt lengths, different Hermes commits and different effective sampling across Pico and Flare. [Wave CSV](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/hermes-waves.csv) · [Per-job checks](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/hermes-jobs.csv) · [Original Pico note](https://github.com/jlacroix82/local-ai-lab/blob/65ac020a6d204727e870320818b7e793cb4dfb2f/notes/08-pico-dfly2-vs-dspark.md)

## Evidence and reproduction

The evidence commit includes the launch settings, all benchmark CSVs and the plotted values. [Evidence directory](https://github.com/jlacroix82/local-ai-lab/tree/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04) · [Per-request speed timings](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/data/hyperflare-tp4/2026-12-04/fixed-work-requests.csv) · [Chart at the evidence commit](https://github.com/jlacroix82/local-ai-lab/blob/ca31aaac7043631530f5b1b8b3c8deffada6026e/media/hyperflare-tp4/hyperflare-tp4-2026-12-04.png)

## Limitations

The first cold 8K request timed out on a RoCE collective with the head's local files behind FUSE. The ext4 layout passed the same request. Boot order and filesystem cache state differed between launches. The first 8 GiB smoke test also had conflicting punctuation instructions. An initial 256K probe returned the correct key with one cached token and stopped at the harness gate. The corrected ladder tracked exact retrieval and cache state independently.

The cache comparison used one sustained sweep per setting and different workload order before C16. The Hermes results are a pilot with a historical control. Near-1M correctness covers one exact-key retrieval at C1. Repository coding and concurrent requests at that input length remain unmeasured. The tested signed export provides TP4 and MTP graphs, so an eight-rank test or a draft-off comparison needs another export.
