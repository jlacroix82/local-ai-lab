# What one long prompt does to seven active agents

*Lab Note 06 · November 25, 2026*

I sent one fresh long prompt while seven warm Qwen Flash Next streams were already generating on four DGX Sparks. At 188K input tokens, the seven streams went from 235 to 13 aggregate tok/s over a matched window. In a separate wave of naturally completed Hermes jobs, the same arrival increased the time to verify seven patches from 74 to 170 seconds. All seven patches passed.

A follow-up A/B tested a 2,048-token per-request prefill limit. It reduced the median longest pause from 3.81 to 0.92 seconds with a fresh 32K prompt, and from 5.47 to 1.06 seconds with a fresh 100K prompt. The 32K first-token wait increased from 13.91 to 14.83 seconds.

## How I measured it

Qwen Flash Next FP8 ran with vLLM, TP4/EP4, native MTP with three draft tokens, eight sequence slots and an 8,192-token global batch budget. Each GB10 held a 2 GHz CPU and GPU cap. The request limit was 524,288 tokens and the shared KV pool reported about 1.14 million tokens. The 188K run used seven ~12K warm prefixes and one 188K arrival. [Runtime settings and versions](../data/qwen-flash-next-runtime.json)

Before each speed wave, I sent seven one-token priming requests sequentially, each with its own cache identity. The measured wave replayed all seven prompts together. The fresh request used a different identity. I waited for actual native tokens from every warm stream before sending the eighth request. I matched the control window to the shorter of the two periods available for comparison and counted server-native tokens. The gap is the longest client-observed interval between events that carried native tokens. The warm replies had a 1,024-token fixed output budget. The eighth reply stopped naturally after returning an independently checked handoff code.

In the Hermes lane, each of seven isolated agents read, edited and tested a Python fixture. I checked each resulting patch outside the writable workspace and required exactly one write. The agent replies stopped naturally. The cold prompt arrived during the second model turn. Jobs/hour is the rate observed within one seven-job wave.

## Original scheduler

| Fresh input | Warm tok/s alone → with arrival | Longest warm gap alone → with arrival | Hermes jobs/hour alone → with arrival |
| ---: | ---: | ---: | ---: |
| 32K | 252 → 17 | 0.13 → 2.64 s | 421 → 337 |
| 100K | 219 → 11 | 0.40 → 3.76 s | 374 → 236 |
| 188K | 235 → 13 | 0.14 → 4.96 s | 342 → 148 |

These are one-pair screening measurements at each length. All 42 scored Hermes jobs passed. Some patches used an equivalent alternative form. Native output also varied across otherwise matched fixed-work controls. Both RoCE rails carried data on every node. Peak GPU and ACPI temperature were 59°C and 62.2°C, and minimum available memory was 16.33 GiB. [Original speed measurements](../data/qwen-flash-next-mixed-decode-baseline.csv)

## Testing a smaller prefill chunk

I added a 2,048-token per-request prefill limit and kept the global scheduler budget at 8,192. The model, runtime image, parallelism, speculation and hardware limits were held fixed. Each profile ran in its own time block. A restart can affect performance even when the image and settings match.

| Warm input per stream | Fresh input | Matched repeats | Warm tok/s | Longest warm gap | Fresh request TTFT |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 12K | 32K | 3 | 10.8 → 33.7 | 3.81 → 0.92 s | 13.91 → 14.83 s |
| 12K | 100K | 3 | 7.2 → 30.2 | 5.47 → 1.06 s | 52.29 → 47.63 s |
| 64K | 32K | 1 | 10.2 → 33.6 | 4.12 → 0.92 s | 15.42 → 15.05 s |

Arrows run from the default to the 2,048-token limit. Each row reports the median of the recorded pairs. The rate uses the common window across the two profiles. Each gap spans its observed interference window. Cache reuse, exact output agreements, and the per-repeat variability are included with the measurements. At 12K per stream the candidate reused about 86% of the input versus 73% on the default. In the 64K mixed wave it reused about 84% versus 88%, and warm delivery still sped up. [Paired timings](../data/qwen-flash-next-prefill-matched.csv) · [All fixed-work waves](../data/qwen-flash-next-prefill-waves.csv)


## Checked Hermes work with the smaller chunk

| Fresh input | Condition | Passed, default → 2,048 | Jobs/hour, default → 2,048 |
| ---: | --- | ---: | ---: |
| 32K | control | 7/7 → 7/7 | 314 → 492 |
| 32K | arrival | 7/7 → 7/7 | 279 → 390 |
| 100K | control | 7/7 → 7/7 | 336 → 481 |
| 100K | arrival | 7/7 → 7/7 | 215 → 302 |

These waves use natural stopping and a synthetic repair graded with independent tests. One wave per cell is a screening measurement.

The candidate controls also ran faster. Relative to each profile's own control, 32K added 10.0 s on the default and 13.5 s with the smaller chunks, and 100K added 42.1 s on the default and 31.0 s with the smaller chunks.

[Hermes wave checks](../data/qwen-flash-next-prefill-hermes.csv)


## Staggered Hermes replay

I started seven agents at 1.25-second intervals. The paced arm waited to send the separate 100K request until at most three requests remained active, with a 15-second wait limit. Fresh TTFT includes any admission wait.

| Cold admission | Waves | Repairs passed | Warm jobs/hour | Admission wait | Fresh TTFT |
| --- | ---: | ---: | ---: | ---: | ---: |
| immediate | 2 | 14/14 | 231 | 0.02 s | 43.80 s |
| paced | 2 | 14/14 | 248 | 15.06 s | 59.40 s |

The 15-second limit expired in every paced wave with more than three requests still active. In this replay the gate mostly added a delay before sending.

[Staggered wave receipts](../data/qwen-flash-next-prefill-staggered.csv)


## Recheck after rollback

Replaying the first 32K packet across the default, candidate and restored default gave gaps of 2.71 → 0.92 → 4.34 seconds and fresh first-token times of 11.60 → 14.83 → 15.24 seconds.
The seven-job Hermes wave with a cold arrival took 90.3 → 64.7 → 77.5 seconds across those profiles.


## Resource readings

The lowest observed available memory was 14.47 GiB. Peak GPU and ACPI temperatures were 58°C and 61.8°C. [Per-rank samples summarized by profile](../data/qwen-flash-next-prefill-resource.csv)
