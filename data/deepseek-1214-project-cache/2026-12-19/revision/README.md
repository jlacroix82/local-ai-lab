# Reusing the project after a change saved 31 seconds for eight coding agents

When a small, trusted edit falls near the start of a long project, try keeping the snapshot stable and sending a precise replacement at the end. On standard chat, eight Hermes agents returned the last tested patch in **6.91 seconds instead of 37.89**. Including worker startup, the medians were **11.96 and 43.11 seconds**. Each wave had one 32K input per worker and started with the project already in the server cache.

Local AI Lab result · 19 December 2026 · No serving changes. The ordinary chat route needed no new tokenizer, GPU code or inference engine to get this benefit.

![Matched early project edits with ordinary chat and the experimental token route](../../../../media/deepseek-1214-project-cache/single-edit.png)

## What the agent did

An initial task fixed an exporter that added sent rows instead of subtracting them. Each worker then received a new issue asking it to embed the current project row limit in another function. The original code used 99. The project's settings file supplied a six-digit limit. That value changed between tasks. The first fix had to remain intact.

The ordinary rewrite arm sent the entire project with the corrected setting in place. The append arm sent the original packet plus an explicit instruction to replace line 1 of the named settings file. The instruction stated that it superseded the old value. The unchanged control kept the original limit and asked the same second question. Each arm had its own cold opening on a private salt. The second task kept that salt. Both approaches sent the full context over HTTP. The saving came with a large change in reported server reuse.

The resulting one-line patch had to match the target, pass twelve boundary checks and six arithmetic regressions, perform exactly one save and return the correct receipt. Stale-value controls substituted the old limit into the test fixture and had to fail. We verified all saved source and evaluator hashes across the two request routes where the same cases were run.

## What we observed

For ordinary chat at eight workers, an edit about 10% into the prompt reduced reported reuse to zero. Appending the explicit replacement restored a median **99.23% of opening tokens**. The unchanged diagnostic delivered 99.35% reuse and a 7.00-second median last receipt. First-tool execution for rewritten versus appended source was 23.74 versus 1.75 seconds. All four paired waves favored appending. Timings begin when workers are ready unless otherwise specified. The first tool is a median across workers and the last receipt counts the slowest worker. The reported percentage savings are medians of four paired percentage changes. Different arm medians need not have the identical ratio.

A separately timed token-input route reached 5.61 seconds with the correction appended, versus 37.61 seconds for rewriting the input. It also included local token reuse within the session. The two routes ran at different times. Use the within-route comparison to judge the edit representation. The first task and the worker setup are excluded from the chart's timings. [Both clocks are in the paired table](paired.csv).

With one worker on the token route, moving the edit to 50% or 90% let the rewrite retain 25.0% or 75.1% of the opening tokens. Near the end, the setup-inclusive difference narrowed to 7.69 versus 7.36 seconds. These percentages describe the cache behavior observed on this server. They are not a general rule about changed line positions.

## Scope and constraints

Each route and position used four paired blocks with reversed order. There were 240 primer jobs and 240 second jobs, of which 80 were unchanged controls and 160 were changed settings. All 160 changed settings passed the source, tool, test and stale-value checks, including 128 at eight workers. This is one synthetic function with changing numbers in Python project context. Moving the value to the end can also make it easier to find. The model was explicitly told how to interpret the change. This trial does not measure retrieval of arbitrary edits, patch conflicts or long histories. Never retain removed secrets or stale access rules in the prompt. If the base cannot be verified or instructions conflict, use the current clean source.

Official DeepSeek V4.1 Flash 1214, mixed FP8/FP4 weights. Patched vLLM 0.29.1rc1.dev187+gaf1c01499, adaptive DSpark with five draft positions, 131,072-token window, 6 GiB KV per rank. Eight ThinkStation PGX GB10 nodes in TP8 over switched 200 Gb/s RoCE. Separate PGX client. Temperature zero, top-p one, seed 1234, thinking off and natural completion. The CPU and GPU caps were 2 GHz. Minimum sampled available memory per serving node across these six panels was 10.86 GiB, above the 8 GiB floor. Maximum GPU and ACPI readings were 61°C and 64.3°C. Zero serving-node swap-outs, OOM kills, preemptions or duplicate saves.

[Pair inputs and medians](hermes-edits.csv) · [All attempts by wave](all-waves.csv) · [Receipt hashes](verification.csv) · [Health record](guards.csv) · [Engine, method and tokenizer failures](../confirmation/README.md)
