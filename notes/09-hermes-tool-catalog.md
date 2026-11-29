# What a smaller tool catalog changes for Hermes

*Lab Note 09 · November 29, 2026 · Tests run November 28*

I ran the same 40 Hermes jobs with two tool catalogs on Qwen3.8 Flash-Next FP8 across four GB10s. At eight workers, declaring fewer tool schemas reduced the median time to the first usable tool from **24.62 to 14.25 seconds**. The full catalog completed more checked work, at **148 vs 134 correct jobs per hour**. Both catalogs passed all 20 stateful tool jobs.

![At eight Hermes workers, focused tool discovery reached the first usable tool in 14.25 seconds versus 24.62 for the full catalog. The full catalog completed 148.3 correct jobs per hour versus 134.4 with discovery. Four GB10s, CPU and GPU capped at 2 GHz, 40 matched jobs per profile.](../media/hermes-tool-catalog-c8.png)

## Qwen TP4 and tool discovery

Both profiles could use the same 24 optional fixture tools. The focused profile used Hermes's search, describe and call tools to load optional schemas when needed. The full profile declared those schemas on every request. The pack had 20 checked repository fixes and 20 stateful jobs. Twelve stateful jobs needed a lookup from one or two optional tools. Both profiles used the same calculation tool and a fresh isolated session for each attempt. Every stateful pass required the expected final result and exactly one successful save.

| Workers | Catalog | Checked jobs | Correct jobs/h | Median first usable tool | Median first prompt |
|---:|---|---:|---:|---:|---:|
| 4 | Focused with discovery | 27/40 | 106.6 | 7.68 s | 3,515 tokens |
| 4 | Full | 32/40 | 137.3 | 10.10 s | 5,711 tokens |
| 8 | Focused with discovery | 28/40 | 134.4 | 14.25 s | 3,515 tokens |
| 8 | Full | 31/40 | 148.3 | 24.62 s | 5,711 tokens |

All ten C8 waves reached eight overlapping output streams. The gap in checked jobs came from coding. At C8, both catalogs left 16 of 20 patches passing the independent tests, and eight focused and eleven full jobs also finished the conversation successfully. Several agents kept requesting checks after the tests had passed. The matched C8 completion difference was −7.5 percentage points for focused versus full, with a task-resampling interval of −20 to +5 points. The full catalog led correct jobs/hour when each matched wave was omitted in turn. A compiler install overlapped the first C4 wave, and the throughput ordering also held after that pair was omitted. [Per-job results](../data/hermes-tool-catalog/attempts.csv) · [All waves](../data/hermes-tool-catalog/waves.csv)

## Cache reuse and long requests

All six exact history replays passed and recorded prefix-cache hits. The focused first request used 11,017 native input tokens and the full first request used 13,216. Median time to first generated output moved from 4.92 to 0.99 seconds focused and from 5.92 to 0.96 seconds full.

Three distinct 31,147-token prompts arrived about half a second before the short foreground model request. Median time to the first usable tool rose from **3.83 to 41.26 seconds** with discovery and from **4.78 to 45.02 seconds** with the full catalog. All 12 foreground jobs saved correctly, and all 18 background responses returned their expected markers. Each foreground condition ran three times. [History and foreground data](../data/hermes-tool-catalog/service.csv) · [Earlier prefill experiments](06-qwen-flash-next-prefill-under-load.md)

## Inkling 2 Mini at eight Hermes workers

I ran the same pack on one GB10 with the same 2 GHz caps. The initial requests matched across all three runtime profiles. All used a 262,144-token request window. Resident vLLM used its existing 16-slot scheduler and automatic KV dtype. The two TensorFold profiles shared one pinned build, eight slots and FP8 KV.

| Profile | Checked jobs | Correct jobs/h | Median first usable tool | Minimum available RAM |
|---|---:|---:|---:|---:|
| Resident vLLM + DSpark | 37/40 | 326.4 | 8.43 s | 39.08 GiB |
| TensorFold + DSpark | 38/40 | 307.8 | 7.01 s | 22.96 GiB |
| TensorFold + DFlash2 | 37/40 | 289.5 | 7.25 s | 25.63 GiB |

All three passed every stateful tool job. TensorFold DSpark passed one additional repository fix in this pack. Resident vLLM reached eight overlapping outputs in each wave. The TensorFold output peaks were six or seven with the same eight-worker limit. Elapsed wave time includes tool execution and all failed attempts. [Per-job results](../data/hermes-tool-catalog/attempts.csv) · [All waves](../data/hermes-tool-catalog/waves.csv) · [Earlier single-GB10 tests](05-inkling2-mini-gb10.md)

## Atlas zero-argument tool calls

I patched the Qwen XML grammar in the pinned SparkQwen build so that an explicitly closed empty object can produce an empty argument body. All 11 grammar tests passed. On two GB10s, automatic and required tool-choice streaming returned a complete call with `{}`. Hermes passed one checked patch and two error-recovery jobs. Both recovery jobs retried a zero-argument read after an injected error, associated each result with the right call ID and saved exactly once. Both RoCE rails carried traffic. [Runtime pins and qualification receipt](../data/hermes-tool-catalog/runtime.json) · [Pinned Atlas source](https://github.com/Enntity/atlas/tree/8a193a8667997274096cedd62b13de0d5334c079)

## Runtime and measurement

All measured hosts used 2 GHz CPU and GPU caps, an 8 GiB available-memory floor, and 80°C GPU and 90°C ACPI cutoffs. Correct jobs/hour divides verified completions by elapsed time across the matched waves. First usable tool measures elapsed agent time to a successfully executable fixture tool. Natural jobs had no per-reply token cap and shared a 20-turn and 180-second task policy. I retained timeouts and incomplete conversations. The CSVs preserve the matched case IDs, individual timings, and counts. [Runtime and harness identities](../data/hermes-tool-catalog/runtime.json)
