# Lab Note 08 measurement files

This comparison used DeepSeek 1017 on four GB10s with the 2 GHz CPU and GPU caps and the 8 GiB available-memory floor. There are ten checked Hermes attempts per drafter. The two C1 jobs ran separately and the C8 jobs ran together. [Lab Note](../../notes/08-pico-dfly2-vs-dspark.md) · [Runtime identities and controls](runtime.json)

| File | What it records |
| --- | --- |
| [Wave summary](hermes-summary.csv) | Native output and checked work by profile and concurrency, with elapsed time from worker release through result checking |
| [Hermes jobs](hermes-jobs.csv) | Paired fixture IDs, first-turn native input and cached tokens, completion tokens across all turns, per-job timing, finish reasons and checks |
| [Draft worker](draft-worker.csv) | Proposal and socket-read medians at each observed active-entry count for anchors after position 64,000 |
| [Resources](resources.csv) | Available memory, peak clocks and temperatures, and transmit activity on both RoCE rails by rank during each serving window |

Each job’s first model output clock starts at its first request. Its first tool and elapsed clocks start when that job begins after release. Wave output and checked-work rates divide the total tokens or checked jobs by total wave time, including prefill, tool execution and checks. C1 uses the sum of the two serial wave times. Each first turn was cold, and later turns could reuse context. Rank numbers identify positions in the test deployment.
