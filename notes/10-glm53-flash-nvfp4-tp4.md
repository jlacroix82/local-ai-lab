# GLM-5.3-Flash NVFP4 finished more checked work at eight workers

- **Status** — Measured
- **Run date** — 2026-11-30
- **Run ID** — `2026-11-30-tp4-2ghz`
- **Suggested section** — Lab Notes
- **Source revision** — [Knapcio’s switched NVFP4 recipe](https://github.com/knapcio/GLM-5.3-Flash-4x-DGX-Spark-TP4/tree/770d1153062aa916b06591411c61d5c593ea0f03) · [Mia’s November 11 TensorFold recipe](https://github.com/MiaAI-Lab/GLM-5.3-Flash-DGX-Sparks-1104/tree/80be4d6882837d8e0840827ae2aab6124fd48da3)

## Before, after, and outside reference

![C8 code and prose decode for local EXL3, local NVFP4 and the publisher NVFP4 reference](../media/glm53-flash-nvfp4-tp4-scorecard.png)

| Metric | Ours · TensorFold EXL3 | Ours · NVFP4 6,919 | Outside · Knapcio NVFP4 |
| --- | ---: | ---: | ---: |
| C8 code decode | 195.08 tok/s | 249.21 tok/s | 267.5 tok/s |
| C8 prose decode | 198.34 tok/s | 198.30 tok/s | 231.1 tok/s |
| Checked Hermes results | 24/24 | 24/24 | No matched pack |
| Checked jobs/hour | 452.71 | 624.85 | No matched pack |
| First usable Hermes tool | 6.99 s | 10.33 s | No matched pack |
| Lowest rank RAM | 35.69 GiB | 16.91 GiB | No matched reading |

Local decode medians use three waves per cell under our 2 GHz caps. The publisher ran one wave per workload with a 2.2 GHz GPU cap and different deployment settings. The local comparison includes the cost in first-tool latency and available RAM. [Local decode CSV](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/decode.csv) · [Publisher clock run](https://github.com/knapcio/GLM-5.3-Flash-4x-DGX-Spark-TP4/blob/770d1153062aa916b06591411c61d5c593ea0f03/docs/results/2026-09-29-clocks.md)


## Finding

On four Sparks capped at 2 GHz, the larger NVFP4 prefill budget reached **249.2 code tok/s at C8**, up **28%** from the local TensorFold EXL3 control. Both passed all 24 Hermes jobs. NVFP4 finished **625 checked jobs/hour versus 453**, while EXL3 reached the first usable tool sooner.

## Setup

- **Hardware** — Four 128 GB NVIDIA GB10 systems, TP4 over switched dual-rail RoCE, with the load client on a separate machine. CPU and GPU ceilings were 2 GHz. The available-RAM floor was 8 GiB, with 80°C GPU and 90°C ACPI cutoffs.
- **Model** — GLM-5.3-Flash with EXL3 4 bpw weights and 8-bit dense and head settings for TensorFold. The vLLM profile used NVIDIA NVFP4 experts and the pinned recipe’s lossless 8-bit dense layout. Both used DFlash2 from the same draft revision, with 4-bit draft linears on TensorFold and an FP8 conversion on vLLM. [EXL3 checkpoint](https://huggingface.co/Mia-AiLab/GLM-5.3-Flash-EXL3-4bpw-TensorFold/tree/76c0b5173166d2795dd48860f45d8224817f894c) · [NVFP4 checkpoint](https://huggingface.co/nvidia/GLM-5.3-Flash-NVFP4/tree/09b04e5e74bca08ca8549fc736d4cdd8624bfde3) · [DFlash2 draft](https://huggingface.co/incoai/GLM-5.3-Flash-DFlash2/tree/bf582e4eacc1810f76656d1811693ff6c6737d2a)
- **Runtime** — The TensorFold 1.1.9 control was a local rebuild with eight slots. The two patched vLLM runs used 32 slots, a 0.70 startup reservation, FP8 KV fixed at 16 GiB per rank, and the same corrected chat template. The vLLM batched-token budget changed from 6,919 to 4,615. All three had a 262,144-token request limit. One rank loaded the vLLM checkpoint over a read-only file mount during startup. [TensorFold base](https://github.com/bertholomus/TensorFold/tree/f350cd3ea253a042e205746928271f9d8f71a82d) · [Runtime and rank identities](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/runtime.json)
- **Workload** — SparkDash 1.8.8 ran three waves per C1/C8 and code/prose cell at temperature zero, thinking off, and 256 native output tokens per stream. All eight streams overlapped in every C8 decode wave. Separately, eight Hermes workers ran ten repository fixes and fourteen tool jobs in three waves. The jobs used low reasoning effort, temperature zero, normal reply stopping, and a 20-turn, 180-second agent policy. [Pinned DecodeBench collector](https://github.com/MiaAI-Lab/sparkDash/blob/754f40a7454fed1d26d47d1d68dd7bef930ce5ca/server/collectors/DecodeBench.js)

## Results

| Metric | TensorFold EXL3 | NVFP4 6,919 | NVFP4 4,615 | Unit and measurement conditions |
| --- | ---: | ---: | ---: | --- |
| C1 code decode | 110.21 | 101.43 | 101.35 | Native tok/s, median of 3 waves |
| C1 prose decode | 64.88 | 60.27 | 66.59 | Native tok/s, median of 3 waves |
| C8 code decode | 195.08 | 249.21 | 238.13 | Native tok/s, median of 3 waves |
| C8 prose decode | 198.34 | 198.30 | 197.87 | Native tok/s, median of 3 waves |
| Checked Hermes jobs | 24/24 | 24/24 | 24/24 | 10 repository fixes and 14 tool jobs per profile |
| Checked jobs/hour | 452.71 | 624.85 | 524.43 | Eight workers, 3 waves |
| First usable Hermes tool | 6.99 | 10.33 | 10.72 | Seconds, median across 24 jobs |
| Minimum available RAM | 35.69 | 16.91 | 17.18 | GiB across four ranks |
| Peak GPU / ACPI | 62 / 67.1 | 59 / 63.7 | 60 / 64.8 | °C across four ranks |

Decode rate divides the generated tokens after the first token of each stream by the elapsed time from the earliest first token to the latest last token. Checked jobs/hour uses total wave time and verified completions. Peak overlapping Hermes output streams were 2–3 on EXL3 and 7–8 on both NVFP4 profiles with the same eight workers. [Per-stream decode](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/decode.csv) · [Checked jobs and timings](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/hermes.json)

Knapcio reported **267.5 code and 231.1 prose tok/s** from one C8 wave per workload at a 2.2 GHz GPU cap. Our best code median was **6.8% lower**. The clock cap, deployment settings and repeat count differ. [Published run and method](https://github.com/knapcio/GLM-5.3-Flash-4x-DGX-Spark-TP4/blob/770d1153062aa916b06591411c61d5c593ea0f03/docs/results/2026-09-29-clocks.md)

### Cache reuse and foreground delay

Replaying the same 59,436-token history on the larger NVFP4 profile reused 57,600 tokens and brought the first tool forward from **33.14 to 3.03 seconds**. The replay passed. The first attempt passed the repository tests and reached the 20-turn limit before completing the conversation. The smaller profile passed both attempts. EXL3’s first attempt reused 4,096 tokens and missed a routing regression check. Its replay passed. [History trials](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/context-and-foreground.json)

Under a fresh roughly 53K-token background request, median first-tool time was **26.89 seconds** with the larger NVFP4 budget and **24.66 seconds** with the smaller one. The smaller budget was slightly slower in two of three paired trials. Short requests sent half a second after the long request still produced their first token after it. All foreground jobs and all NVFP4 background markers passed. [Foreground trials](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/context-and-foreground.json)

## Evidence and reproduction

- For the short screen, use the pinned SparkDash settings from Setup. Keep the same prompt generator and collect all three waves per cell. The CSV retains native counts, send and token offsets, and finish reasons. [Decode CSV](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/decode.csv)
- For NVFP4, start with the pinned switched recipe, its target and draft conversion paths, the recorded startup and KV settings, and the thinking-off patch on a copy of the template. Use the same patch for both budgets. [Recipe build steps](https://github.com/knapcio/GLM-5.3-Flash-4x-DGX-Spark-TP4/tree/770d1153062aa916b06591411c61d5c593ea0f03#build) · [Runtime configuration](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/runtime.json) · [Template patch](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/thinking-off.patch)
- Both timed NVFP4 runs passed all 20 protocol cases and the live cache-boundary probe. Both rails sent and received traffic on all four ranks. The runs recorded zero swap-out. The evidence includes per-rank data, failures and protocol outcomes. [Qualification and guard receipts](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/qualification.json)

## Limitations

The 0.78 startup reservation asked for 94.92 GiB and the tightest rank had 90.39 GiB free. The 24 GiB KV retries hit a readiness timeout and then a swap-out guard. At 16 GiB the stock template passed 12/20 protocol checks because reasoning leaked into visible replies. Closing the reasoning block in the prompt and omitting the effort line for thinking-off requests brought the live score to 20/20. [Earlier attempts](https://github.com/jlacroix82/local-ai-lab/blob/8e92e2b73fb7e28e9c25fc2cee6dce641d2f1562/data/glm53-flash-nvfp4-tp4/2026-11-30-tp4-2ghz/qualification.json)

This is a serving-stack comparison with different target quantizations and draft formats. Each NVFP4 budget ran on one boot with three decode waves per cell. The first NVFP4 6,919 prose wave reached 142.69 tok/s and remains in the evidence. The initial Hermes requests matched after allowing for the date line added when the run crossed midnight. The two NVFP4 runs matched directly. The long-history results are one pair per profile. The EXL3 foreground probe’s background requests inherited the Hermes guide and returned one of three expected markers, so its foreground timings are descriptive. The three paired NVFP4 foreground trials leave the effect of the smaller budget inconclusive.
