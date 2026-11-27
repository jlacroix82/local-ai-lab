# Lab Note 07 measurement files

The work used four GB10 systems with 2 GHz caps. The fixed speed waves used 256 native output tokens per request. The single-pair admission diagnostic used 384. Coding, tool and vision attempts used normal stopping. [Lab Note 07](../../notes/07-qwen-flash-next-two-tp2.md) · [Runtime identities](runtime.json)

| Evidence | Files |
| --- | --- |
| Serving and draft sweep | [FP8 waves](fp8-serving-waves.csv) · [FP8 summary](fp8-serving-summary.csv) · [TP2 waves](tp2-serving-waves.csv) · [TP2 admission](tp2-single-pair-admission.csv) |
| Foreground latency and cache reuse | [Prefill waves](prefill-checked-waves.csv) · [FP8 gateway](gateway-salt-cases.csv) · [TP2 affinity](tp2-session-affinity.csv) · [Context proof](context-proof.csv) |
| Checked tasks and vision | [TP2 work](tp2-checked-work.csv) · [Retrieved context](retrieval-checked-tasks.csv) · [Vision pilot](vision-pilot.csv) · [Hermes final-turn probe](hermes-final-turn.csv) |
| Hardware and recovery | [TP2 guards](tp2-node-guards.csv) · [RoCE counter deltas](fabric-cpu-deltas.csv) · [GPU energy and soak](gpu-energy-and-soak.csv) · [Trace summary](trace-summary.csv) · [Startup](startup.csv) |

The FP8 label `baseline-fresh` denotes the restart control used in the headline comparison. End-to-end rates include queueing and prefill. TP2 first-token arrays list one latency in seconds per offered request. A negative common decode interval means the last stream began after an earlier stream had already finished. The brief trace was a separate C4 capture. Its kernel durations can overlap and include synchronization waits. Rank labels identify positions within the four-node test. GPU energy is integrated device telemetry.
