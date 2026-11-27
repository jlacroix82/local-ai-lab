# Two Qwen replicas on four DGX Sparks

*Lab Note 07 · November 26, 2026*

I ran Qwen Flash Next across four DGX Sparks, first as one FP8 TP4 deployment and then as two independent NVFP4 TP2 replicas. At eight simultaneous requests, the two-replica setup reached **248 code tok/s and 200 prose tok/s end to end**. That was **32% and 58% higher** than the freshly restarted FP8 reference on the same four machines. The CPU and GPU stayed capped at 2 GHz throughout.

![C8 end-to-end native output throughput. FP8 TP4 measured 188 code tok/s and 126 prose tok/s. Two NVFP4 TP2 replicas measured 248 code tok/s and 200 prose tok/s.](../media/qwen-flash-next-two-tp2-c8.png)

## Serving comparison

The FP8 reference used vLLM with TP4/EP4 and three MTP draft tokens. The two replicas used the RadixArk NVFP4 checkpoint and a pinned ARM64 SGLang build. Each replica used a 0.78 static memory fraction and eight configured request slots. The comparison changes the serving engine, weight precision, and layout together. [Exact runtime identities](../data/qwen-flash-next-two-tp2/runtime.json) · [FP8 weights](https://huggingface.co/Qwen/Qwen3.8-Flash-Next-FP8/tree/236dfdf285828023ca3bcd3f37366c58a3469b13) · [NVFP4 weights](https://huggingface.co/RadixArk/Qwen3.8-Flash-Next-NVFP4/tree/7b719225242aacd3dbd3f9407468c2ee9a9d2594) · [SGLang recipe](https://github.com/sgl-project/sglang/blob/main/docs/cookbook/autoregressive/Qwen/Qwen3.8-Flash-Next.mdx)

Each speed cell had two waves. The prompts matched at roughly 1,024 native input tokens, temperature was zero, and thinking was off. Each request generated exactly 256 native output tokens. The reported rate divides total native output by elapsed time from first send to last completion. The four C8 waves on the split setup had four requests per replica and eight active streams during a shared decode interval. [FP8 waves](../data/qwen-flash-next-two-tp2/fp8-serving-waves.csv) · [TP2 waves](../data/qwen-flash-next-two-tp2/tp2-serving-waves.csv)

A single TP2 pair often queued one request when eight arrived together. In a separate 384-token code diagnostic, I sent seven requests and waited for them to start decoding before sending the eighth. All eight decoded together in **3/3** staggered waves and **0/3** simultaneous waves. Median end-to-end throughput was **147 → 186 tok/s**. Generated text differed on some prompt matches. [Admission diagnostic](../data/qwen-flash-next-two-tp2/tp2-single-pair-admission.csv)

Both replicas completed the same two independently graded Hermes repository fixes. Each also streamed a tool call, saved the expected fixture state once, and used the tool result in its final reply. In a separate test, I sent one cold **258,036-token** prompt to each replica simultaneously. Both passed the exact-answer check, reaching first output in **104.4 and 105.0 seconds**. The single-request FP8 reference took **136.0 seconds** on the same input length. [Checked work](../data/qwen-flash-next-two-tp2/tp2-checked-work.csv) · [Context tests](../data/qwen-flash-next-two-tp2/context-proof.csv)

## Foreground latency under long prefills

I repeated the prefill experiment from [Lab Note 06](06-qwen-flash-next-prefill-under-load.md) with a foreground Hermes repair and three background requests whose answers were independently checked. The 2,048-token per-request limit kept the FP8 global batch budget at 8,192 and MTP at three draft tokens. In the protected runs I started one background request and held the other two until the foreground attempt ended.

| Background input per request | FP8 profile | Policy | Median first tool | Verified foreground patches | Background jobs/hour |
| ---: | --- | --- | ---: | ---: | ---: |
| 32K | Default | Shared | 33.21 s | 2/2 | 127.9 |
| 32K | 2,048 limit | Shared | 21.05 s | 1/2 | 125.6 |
| 32K | Default | Protected | 8.19 s | 2/2 | 133.8 |
| 100K | Default | Shared | 129.25 s | 1/1 | 68.1 |
| 100K | 2,048 limit | Shared | 22.06 s | 1/1 | 81.0 |
| 100K | Default | Protected | 37.78 s | 0/1 | 57.4 |

The 100K results are single waves. Every background answer in the table passed. I kept incomplete foreground attempts in the denominators. The clean restart also mattered for short prompts. The default reported 155 C8 code tok/s after extended uptime and 188 after a restart. The 2,048 limit measured 191 on the same short screen, where the individual prompts fit under the limit. [Mixed waves](../data/qwen-flash-next-two-tp2/prefill-checked-waves.csv) · [All FP8 speed cells](../data/qwen-flash-next-two-tp2/fp8-serving-summary.csv)

## Keep the session on its warm replica

I ran an isolated gateway with routes to both TP2 replicas. Across three cache identities, replaying the 32K prompt on the same replica reused **32,768 native tokens**. Median first output went from **11.90 to 0.52 seconds**. Replaying the prompt on the other replica or changing the cache salt caused a cold request. All 12 replies passed the answer check, and streamed cache usage matched the server counters. The FP8 gateway replay reused 24,800 tokens and improved from 11.12 to 3.29 seconds. [TP2 affinity checks](../data/qwen-flash-next-two-tp2/tp2-session-affinity.csv) · [FP8 gateway checks](../data/qwen-flash-next-two-tp2/gateway-salt-cases.csv)

## Retrieved context and checked work

Local BGE-M3 retrieval reduced the three repository packets from about 100K to 10.5–10.8K tokens. The relevant file was selected in all three tasks. Across Qwen, DeepSeek via Pico, and Inkling, each context arm finished **5 of 9** graded attempts. The clock starts once the context packet is ready. A verified attempt finished with a passing evaluator and exactly one applied edit.

| Model | Median time to first tool, full → retrieved | Verified tasks, full → retrieved |
| --- | ---: | ---: |
| Qwen FP8 | 51.35 → 8.56 s | 1/3 → 1/3 |
| DeepSeek via Pico | 15.88 → 4.79 s | 2/3 → 2/3 |
| Inkling 2 Mini | 65.71 → 6.82 s | 2/3 → 2/3 |

Qwen scored **20/20** and Inkling **19/20** in the separate vision fixture pilot. In a separate Hermes probe, asking for a final summary after tests passed closed two routing repairs in **46–51 seconds**. The comparable routing task hit the agent turn limit across the four standard FP8 MTP settings even though its patch passed independent tests. [Retrieval attempts](../data/qwen-flash-next-two-tp2/retrieval-checked-tasks.csv) · [Vision cases](../data/qwen-flash-next-two-tp2/vision-pilot.csv) · [Verified final turns](../data/qwen-flash-next-two-tp2/hermes-final-turn.csv)

## Drafting, heat, and recovery

With the smaller prefill limit held fixed on FP8, three MTP drafts led code throughput and two led prose. Turning speculation off produced the shortest median first-token time in the fixed C8 waves.

| MTP draft tokens | C8 code | C8 prose | Median first token, code / prose |
| ---: | ---: | ---: | ---: |
| 0 | 138.6 tok/s | 117.0 tok/s | 2.57 / 2.53 s |
| 1 | 143.4 tok/s | 120.8 tok/s | 4.10 / 3.85 s |
| 2 | 175.7 tok/s | 147.2 tok/s | 4.17 / 3.25 s |
| 3 | 191.4 tok/s | 131.0 tok/s | 3.52 / 3.56 s |

The 945-second FP8 canary soak finished **10/10 patches and 30/30 background answers**. The minimum observed available RAM was 24.0 GiB and the peak GPU temperature was 61°C. The four GPU sensors integrated 79.1 kJ during the mixed soak. A separate four-rank trace showed longer NCCL all-reduce kernel times on the workers, which can include synchronization waits. Both RoCE rails carried traffic during the soak and during the dual-replica run. NVFP4 held at least 15.3 GiB available RAM, with peaks of 60°C GPU and 64.6°C ACPI. [Soak and GPU energy](../data/qwen-flash-next-two-tp2/gpu-energy-and-soak.csv) · [Four-rank trace summary](../data/qwen-flash-next-two-tp2/trace-summary.csv) · [RoCE counters](../data/qwen-flash-next-two-tp2/fabric-cpu-deltas.csv) · [TP2 node readings](../data/qwen-flash-next-two-tp2/tp2-node-guards.csv)

I corrected the TP2 launch after the first container fell back to TCP without the RDMA devices. I also removed a streaming token-ID flag that the pinned SGLang API rejected. The scored runs used verified RoCE and server-reported native token usage. The build logged a potential TileLang data race during compilation. The passing context, tool, and repository tests cover this pilot. I restored the FP8 TP4 deployment and verified the launcher hashes and a generated reply. [Startup measurements](../data/qwen-flash-next-two-tp2/startup.csv) · [Measurement files](../data/qwen-flash-next-two-tp2/)
