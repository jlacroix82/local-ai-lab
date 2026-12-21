# James’s Local AI Lab

I run local AI on hardware I can measure. I’m interested in how long it takes to get a patch that passes tests, whether an agent’s tool calls do what they should, and what happens when several people share a model. The experiments include the settings and the evidence behind the numbers.

## Benchmark comparisons

The [comparison index](docs/comparisons.md) collects local before-and-after measurements and links to published references where available.

## Lab Notes

Use the [results handoff template](docs/results-handoff-template.md) to prepare new findings and evidence for the lab tracker.

- **[20 · Testing on save took NemoChonk from 0 to 16 verified repairs](notes/20-one-vs-eight.md)** On one PGX, eight Hermes agents skipped testing even when the code was right. Automatic verification closed the gap on those eight repeated fixes. DeepSeek TP8 already passed them all. [Explore the comparison](https://jlacroix82.github.io/local-ai-lab/one-vs-eight/)
- **[19 · Eight coding agents spent half as long on a changing project](notes/19-deepseek-1214-project-cache.md)** Keeping a stable project snapshot cut the wait for an initial repair and three updates from 164.80 to 78.15 seconds, including startup.
- **[18 · Giving one developer a head start on a shared DeepSeek server](notes/18-deepseek-1214-overnight.md)** With eight cold projects, a first read cut the wait for a passing check from 46.51 to 14.27 seconds and added about one second to the group.
- **[17 · Can DeepSeek learn to fix its own code?](notes/17-deepseek-1214-rsi.md)** Across 24 rounds the retry strategies tied at 228/620 in the middle phase, then the selected rule fixed 23/60 fresh issues versus 19/60 at higher cost and with more regressions. [Explore all 24 rounds](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-rsi/)
- **[16 · DeepSeek built a 747 and a steam engine](notes/16-deepseek-1214-visuals.md)** The locomotive missed all eight rod checks, and a formatting change raised ChartQA from 68 to 110 out of 120 with low thinking. [Explore the 3D models](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-visuals/).
- **[15 · DeepSeek 1214 at 128 concurrent requests](notes/15-deepseek-1214-tp8.md)** Eight Sparks at 2 GHz sustained 832.8 tok/s at C128. Moving the shared files ahead of each assignment cut the median Hermes first-tool wait from 41.4 to 9.6 seconds.
  - [December 18 · Returning to a long project](notes/15-deepseek-1214-tp8.md#december-18-follow-up) — Eight checked fixes took 10.04 seconds, down from 72.29. Immediate repeats took about 10 seconds either way.
- **[14 · Kimi K3.1 Pro near 1M on Tessera TP8](notes/14-kimi-k31-tessera-tp8-context.md)** Eight capped Sparks passed 1,046,515-token retrieval, and the prefix-reuse build reached first visible output in 3.45 seconds on exact replay.
- **[13 · DeepSeek 1017 on Hyperflare TP4](notes/13-hyperflare-tp4-deepseek-1017.md)** Four capped Sparks passed a 1,040,384-token cold retrieval test, and the 1 GiB versus 8 GiB Engram runs show how decode and checked Hermes work scaled.
- **[12 · Amazon Ergo from one to eight GB10s](notes/12-amazon-ergo-gb10.md)** Resident TP8 reached 19.04 aggregate code tok/s at C16 and passed a coding task with 522,625 input tokens.
- **[11 · Thirty browser games from ten matched briefs](notes/11-three-model-game-comparison.md)** Two of 30 first attempts passed the full browser check, and all 30 delivered variants passed after model repairs, tester routes, or tester code edits.
- **[10 · GLM-5.3-Flash at eight workers](notes/10-glm53-flash-nvfp4-tp4.md)** On four Sparks capped at 2 GHz, NVFP4 raised checked Hermes throughput from 453 to 625 jobs/hour while TensorFold EXL3 reached the first tool sooner.
- **[09 · What a smaller tool catalog changes for Hermes](notes/09-hermes-tool-catalog.md)** At C8 on four capped GB10s, Qwen reached the first usable tool in 14.25 seconds with discovery versus 24.62 seconds with the full catalog. The full catalog completed more correct jobs per hour.
- **[08 · DFly2 and DSpark on Pico at 64K](notes/08-pico-dfly2-vs-dspark.md)** Both profiles passed all ten Hermes jobs on four capped GB10s. At C8, DSpark finished the eight jobs in 66.6 seconds and the DFly2 prototype took 99.3 seconds.
- **[07 · Two Qwen replicas on four DGX Sparks](notes/07-qwen-flash-next-two-tp2.md)** Two NVFP4 TP2 replicas reached 248 code and 200 prose tok/s at C8 on the same four Sparks, with 2 GHz CPU and GPU caps.
- **[06: What one long prompt does to seven active agents](notes/06-qwen-flash-next-prefill-under-load.md)** On Qwen TP4, a 2,048-token prefill limit cut the median longest decode pause from 5.47 to 1.06 seconds during a fresh 100K prompt.
- **[05: Inkling 2 Mini on one GB10 at 2 GHz](notes/05-inkling2-mini-gb10.md)** DSpark raised end-to-end C16 code output from 131 to 192 tok/s. The note includes first-token latency, prefix reuse, and checked coding and tool work.
- **[04: Will full GLM-5.3 K4 fit on four Sparks?](notes/04-glm53-k4-tp4-preflight.md)** The weights passed a small CPU split check. The TensorFold launch estimate exceeded the available memory, even with a compact core.
- **[03: When a finished turn waits for its batch](notes/03-pico-independent-turns.md)** Independent completion reduced the warm foreground tool wait on Pico TP4 from 28.7 seconds to 0.82 seconds.
- **[02: How many Hermes workers when someone is waiting?](notes/02-hermes-worker-tradeoff.md)** Eight background workers reached the first usable foreground tool call sooner. Sixteen cleared the same background queue faster.
- **[01: When batching helps local AI](notes/01-when-batching-helps.md)** Batching improved a synchronized short benchmark by 21.6%. In a separate replay of staggered agent traffic, it barely changed throughput.

## Find a project by hardware

| Hardware | What to read | Where it stands |
| --- | --- | --- |
| 1 DGX Spark / GB10 | [Qwen3-TTS independent test](https://github.com/jlacroix82/qwen3-tts-dgx-spark-independent-test) | Independent audio reproduction on one Spark. |
| 1 DGX Spark / GB10 | [FreeToken field guide](https://github.com/jlacroix82/freetoken-gb10-guide) | Historical setup; check the documented environment. |
| 2 DGX Sparks / GB10 | [Muse Spark Open on two Sparks](https://github.com/jlacroix82/muse-spark-open-2x-dgx-spark) | Measured serving recipe using llama.cpp RPC. |
| 8 DGX Sparks / GB10 | [DeepSeek 1017: concurrency, latency, and agent tests](https://github.com/jlacroix82/DeepSeek-V4.1-Flash-1017-SGLang-TP8-8x-DGX-Spark) | Original SGLang measurements and later vLLM and Hermes studies. The portable SGLang rebuild is still unqualified. |
| 8 DGX Sparks / GB10 | [DeepSeek 1017 in VeloGB10](https://github.com/jlacroix82/veloGB10-TP8-DeepSeek-1017) | Independent experimental port based on [sf-stav/veloGB10](https://github.com/sf-stav/veloGB10), with measured results and limitations. |

For agent workflows, see [Hermes dispatch and warm context](https://github.com/jlacroix82/DeepSeek-V4.1-Flash-1017-SGLang-TP8-8x-DGX-Spark/blob/07d2569b71fc11899752a87721a3c79cf3afe40d/docs/HERMES_BATCHING.md). For desktop and serving tools, see [vLLM and SGLang adapters for NVIDIA Personal AI Router](https://github.com/jlacroix82/pair-multi-engine) and [Unsloth Desktop on ARM64 Linux](https://github.com/jlacroix82/unsloth-desktop-aarch64).

## Upstream recipes I follow

- [DeepSeek 1017 on two Sparks with TensorFold](https://github.com/jlacroix82/DeepSeek-V4.1-Flash-1017-EXL3-TensorFold-2x-DGX-Spark), from [Elevatormusic’s recipe](https://github.com/Elevatormusic/DeepSeek-V4.1-Flash-1017-EXL3-TensorFold-2x-DGX-Spark).
- [DeepSeek V4.1 Flash on three or four Sparks with SGLang](https://github.com/jlacroix82/DeepSeek-v4.1-Flash-DGX-Sparks), from [Mia’s AI Lab](https://github.com/MiaAI-Lab/DeepSeek-v4.1-Flash-DGX-Sparks).
- [spark-ds41f for DeepSeek V4.1 Flash](https://github.com/jlacroix82/spark-ds41f), from [Christopher Owen’s recipe](https://github.com/christopherowen/spark-ds41f).

These links are to forks I follow. The original authors’ recipe numbers belong to their setups.

## How to read the results

A capped benchmark measures how quickly a server generates a fixed amount. A trace replay shows how it handles a recorded pattern of requests. A checked coding or tool task measures whether the work succeeded and how long that took. Each note says which question it answers and links to the original method and results.

If you reproduce a result or get a different one, include your hardware, exact model and engine versions, clock settings, and workload. Share it in [GitHub Issues](https://github.com/jlacroix82/local-ai-lab/issues) or join the [NVIDIA forum discussion](https://forums.developer.nvidia.com/t/deepseek-v4-1-flash-on-8x-dgx-spark-tp8-ep8-concurrency-results/387537).
