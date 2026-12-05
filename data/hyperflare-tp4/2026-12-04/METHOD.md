# Hyperflare TP4 benchmark method

The tests ran on December 4, 2026. Both Hyperflare profiles used four 128 GB GB10 systems with dual-rail switched 200 Gb/s RoCEv2 and a separate client. CPU and GPU clocks were capped at 2 GHz. The kernel free-page reserve was 2 GiB per rank. The per-rank guards used an 8 GiB available-memory floor and cutoffs of 80°C GPU and 90°C ACPI. The driver was `580.178.04` and the kernel was `7.0.0-1024-nvidia` on all four ranks.

## Model and serving settings

- The measured Local Inference Lab `gb10` revision was `ecc7fdb4e72a52036ad520f2d2fab4fb2431d523`. Native verification reported signed core `881849d5418fe36ee47581acbdf640e9513d7f5428d1e2375fa6823c3b90ba47` and signed envelope SHA-256 `54ecfae2bbaad41eb400ad19d761caab4a538a32943bc2d0ec14efe49087ae31`. All 200 rank-file checks passed. The head opened its own files on ext4 and companion data came from rank-local SSDs during inference.
- The exporter describes this as DeepSeek V4.1 Flash 1017 with compact W4A8 expert decode, an NVFP4 draft head and an FP8 Markov head. The signed preparation metadata names a local checkpoint and omits the original upstream revision. The verified identity is the packaged core. The original package revision stopped resolving publicly before publication. The December 5 publisher card revision below lists the same core ID and provides the performance reference. [Pinned publisher card](https://huggingface.co/local-inference-lab/DeepSeek-V4.1-Flash-1017-FLARE/blob/83d81800620ce1ad3a6b0dbf0b091276f348726d/README.md)
- The ARM64 package was `0.1.0~git20261130123923.8da73911-1`. The native executable SHA-256 was `b2e94e65757de02f898a576b130d7fff8540a01ff462578d5beb97e5617916df`. [Runtime source](https://github.com/NVIDIA/hyperflare-inference/tree/8da73911d70d0fd694c3bb81fbc6edd4bfe4d189)
- Both local boots used adaptive MTP with up to seven drafts, a balanced scheduler, 32 slots and a 1,048,576-token configured context. The startup reported 1,048,576 logical KV tokens per rank, a 1.0 GiB physical allocation and 99 snapshot slots. Engram used disk-backed rows, four I/O workers and resident scales. `--embedding-table-cache-size` selected 1 GiB or 8 GiB per rank. GPU KV prefix checkpoints were enabled, with the host RAM prefix tier at zero.
- The tests sent temperature zero. The server advertised a fixed temperature of 1.0, top-p 1 and disabled top-k. Flare clamped the request to those settings. The fixed-work and Hermes lanes explicitly turned thinking off. The publisher's runner used the core's default thinking mode. The Pico reference used greedy sampling with thinking off. [Pinned sampling handler](https://github.com/NVIDIA/hyperflare-inference/blob/8da73911d70d0fd694c3bb81fbc6edd4bfe4d189/helios/src/server/request.rs#L632) · [Pinned Pico method](https://github.com/jlacroix82/local-ai-lab/blob/65ac020a6d204727e870320818b7e793cb4dfb2f/notes/08-pico-dfly2-vs-dspark.md)

For a repeat, use the publisher's multi-host launch procedure for the exact verified package and apply these serving controls. The publisher's default KV pool is larger than the one used here. [Multi-host procedure at the tested runtime commit](https://github.com/NVIDIA/hyperflare-inference/blob/8da73911d70d0fd694c3bb81fbc6edd4bfe4d189/docs/multi-host.md)

```text
--tensor-parallel 4 --roce-switch-only --memory-limit=-18G
--max-concurrency 32 --kv-cache-limit context --scheduler-policy balanced
--prefix-cache-memory 0 --embedding-table-storage disk
--embedding-table-workers 4 --embedding-table-resident-scales
--embedding-table-cache-size 1GiB
--mtp-draft-tokens 7 --mtp-adaptive-verification --mtp-adaptive-verification-alpha 1.0
```

## Measurements

| Evidence | Workload and metric |
| --- | --- |
| [Sustained decode](sustained-decode.csv) | The pinned publisher runner used 8K contexts, C1/C4/C16/C32, a 2,048-token response cap and a 30-second window after readiness. Each local configuration ran one sweep. The local CSV gives the matching client and server native output count. Rows marked `publisher_mean` use the publisher's 22 GiB cache and 8,242,944-token KV pool. Request traces and clock caps for those published measurements were unavailable. |
| [Fixed work by wave](fixed-work-waves.csv) and [by request](fixed-work-requests.csv) | 8,192 distinct-prefix input tokens and 256 native output tokens per request with EOS ignored. Code asks for Python and prose asks for structured explanatory writing. The median of three waves is reported per cell. Whole-wave throughput includes the interval from the first send through the last terminal response. The decode-span rate excludes one token per stream and starts at the first stream's first generated token. `all_started_before_first_response_end_s` ends at the first terminal response. Event gaps come from the client stream. |
| [Prefill](prefill.csv) | Three trials at each length per profile used zero cached KV tokens. Effective input tok/s divides the exact native input count by client time to first generated token. The exact replay repeats the first 128K token sequence and checks its visible output. The suffix-replacement probe changed the ending of the input. Engram row reuse can occur on requests with zero KV cache reuse. |
| [Context ladder](context-ladder.csv) | The 8 GiB profile ran one C1 retrieval attempt at each native input length after the text and tool gate. The key appeared at a zero-based token offset of roughly one-third of the input. Each successful cold run used zero cached prompt tokens, returned the exact key and stopped naturally with six output tokens. The earlier 256K attempt with a one-token prefix hit appears separately. |
| [Hermes waves](hermes-waves.csv) and [jobs](hermes-jobs.csv) | The frozen suite runs two serial jobs at C1 and one eight-job wave at C8, with coding and tool tasks represented equally. From worker release to completed scoring, the wall clock includes prefill, model turns, tools and checks. Only strict passes count in the jobs/hour numerator. The `independent_final_check_passed` field records a passing patch or correct final fixture state even when strict call order failed. |
| [Sieve samples](sieve.csv) | Five samples per local profile using the publisher runner's short Sieve code mode. This lane measures streamed code generation speed and records the finish reason. |
| [Resource readbacks](resources.csv) and [RoCE counters](roce-counters.csv) | Sample counts, available memory, temperatures, GPU frequency, swap counters and guard events by rank. RoCE byte deltas cover the labelled workload interval. The two rails have anonymized numeric labels. |

Before timing, both local profiles passed exact text, streamed automatic and forced tool probes with one write each, and a separate pilot of four independently tested Python fixes and four tool-effect tasks. All **468** fixed-work requests finished. The C16 1 GiB waves followed C4 and C8, while the 8 GiB run went directly from C1 to C16. That gives the two profiles different cache histories going into C16.

The historical Pico DSpark run used the same frozen user tasks on four capped GB10s on November 27. The Flare Hermes checkout was `a6d60eda2aa6d0bf59189a79647ca8e35600a141` and Pico used `8fc0374447313e276f6b9a2764bfc750190c966a`. The wrappers rendered slightly different native input lengths, and the sampling policies differed. Each C8 row represents one wave. [Pinned publisher runner](https://github.com/local-inference-lab/llm-inference-bench/tree/13ffdf582ef271645a8b75fa7902ecf15f600c24) · [Previously published Pico jobs](https://github.com/jlacroix82/local-ai-lab/blob/65ac020a6d204727e870320818b7e793cb4dfb2f/data/pico-dfly2-hermes/hermes-jobs.csv)

## Qualification failures and limits

- The draft-off launch failed before GPU allocation. The tested signed `--mtp-only` export includes speculative graphs and requires a different export for an ordinary decode control. Its deployment manifest describes TP4.
- Multi-host serving rejected the 1 GiB RAM-backed host prefix tier. The measured profile uses the supported setting with GPU KV checkpoint reuse.
- The first cold 8K attempt timed out on a RoCE collective while the head's data was behind FUSE. The same signed package and request passed after the head's local files were put on ext4. Boot order and filesystem cache state differed between launches, leaving the cause of that timeout unresolved.
- The first 8 GiB smoke prompt asked for literal hyphens and also requested no punctuation. The alphanumeric repeat passed both text and tool checks. That initial window produced no benchmark timings.
- The first 256K response returned the correct key with one cached token. The harness coupled exact retrieval to a strict zero-cache gate, so the next lengths were skipped. The retry tracked the two outcomes independently and all three rungs passed with zero cached prompt tokens.

Prompt text, tool arguments, raw response streams, machine addresses and credentials remain out of the public evidence packet. The numeric CSVs retain the failures and use relative times. One near-1M retrieval at C1 establishes a capacity data point. Concurrent long-context serving and repository-quality coding at that length need dedicated tests.
