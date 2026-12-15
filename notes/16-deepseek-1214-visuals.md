# DeepSeek built a 747 and a steam engine. Did the wheels turn?

Lab Note 16 · December 15, 2026 · Measured on eight DGX Sparks · Run `2026-12-15-visuals`

**[Open the interactive 3D gallery](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-visuals/)** · [Download the same gallery for offline use](https://raw.githubusercontent.com/jlacroix82/local-ai-lab/110984226019c96b0c882284a99dab4bca45c904/docs/deepseek-1214-visuals/index.html) · [Browse the evidence](https://github.com/jlacroix82/local-ai-lab/tree/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals)

After the [128-request throughput test](15-deepseek-1214-tp8.md), I gave the same local DeepSeek V4.1 Flash 1214 two Blender assignments. It got one brief per scene and could inspect its own renders. The locomotive looked good enough that I nearly missed the biggest problem.

DeepSeek said the rods stayed connected. Its calculation showed almost zero error. When I paused the exported animation, **all eight rod connections had come apart**. The biggest gap between a rod and its crank pin was 66 cm.

![The two original 3D renders, travel poster, data graphic and chart scores, including failed checks](../media/deepseek-1214-visuals/overview.png)

## Try it on the locomotive

Open the [locomotive](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-visuals/#train), select **Inspect in 3D**, then **Wheels**. Drag the slider halfway across. Select **Test fixes** to compare the same instant. The change only affects playback in the gallery.

| Submitted animation | Diagnostic playback |
|---|---|
| ![Rod ends separated from their pins at the halfway point](../media/deepseek-1214-visuals/wheels.png) | ![The same frame with the wheel axis and rod rotation changed in memory](../media/deepseek-1214-visuals/diagnostic.png) |

I sampled 481 points across a two-second cycle. I used the benchmark’s 10 mm tolerance and checked the two sliding joints separately. Three.js and Blender agreed after I activated all 26 animation clips. The first Blender import played only some of them, which would have made the linkage look better than it was.

| What changed in playback | Rod connections within 10 mm | Sliding joints within 10 mm | Largest crank pin gap |
|---|---:|---:|---:|
| Original export | **0/8** | **0/2** | 660 mm |
| Change the axis on six driving wheels | 8/8 | 0/2 | 0.71 mm |
| Reverse the two main rods’ rotation only | 0/8 | 2/2 | 660 mm |
| Apply both changes | 8/8 | 2/2 | 0.71 mm |

The model checked the equation for the rods. Its animation rotated the wheels around the wrong axis and gave the main rods the wrong rotation sign. Both problems survived its own checks. Only the first row counts as the model’s score. The smaller wheels stayed untouched in every replay.

[All 1,924 sampled poses](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/motion-mm.csv) · [Blender cross-check and joint dimensions](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/motion-check.json)

## Could I rebuild the scenes?

Both submissions included a build script, a 3D file, a render and a working browser page. I copied each build script into an empty folder and asked it to regenerate everything.

| One attempt each | [Boeing 747](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-visuals/#plane) | Steam locomotive |
|---|---:|---:|
| Time to first exported model | 10m 32s | 16m 08s |
| Total time including tools | 38m 35s | 44m 37s |
| Model turns | 154 | 145 |
| Output tokens including reasoning | 176,997 | 192,867 |
| Triangles | 100,023 | 101,190 |
| Model and render rebuilt from script alone | Yes | No |
| Browser page rebuilt from script alone | No | No |

The 747 rebuilt byte for byte as a 3D file. The cockpit glazing breaks up, a wingtip is cropped and a set of panel outlines floats as far as 27.18 m ahead of the nose. Rotate the aircraft to see them. The agent also omitted a required argument on 60 of 84 text edits, so the tool interface cost it time.

The locomotive script failed on a missing helper. With all four Python files present it reproduced the exact 3D file and a fresh render. That separate rebuild reached the 235-second limit during additional rendering. It had not produced the web page.

The [public One-Shot 3D Bench results](https://huggingface.co/datasets/cfahlgren1/oneshot-3d-bench/blob/6ed20f3b4b569dfb4c8ff760eed72a8c8479c64c/README.md) report 8/8 rod connections for their DeepSeek V4.1 Flash run and a 44 mm gap at the loop boundary. Their 747 also had a rebuild issue. They used a different agent, host and Blender version. This is a local adaptation with one sample per scene. It cannot establish a ranking or how frequently either failure occurs.

[File checks](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/scenes.csv) · [Per-turn timing and tokens](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/turns.csv) · [Failure details](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/checks.json)

## A formatting instruction changed the ChartQA score

On 48 development charts I saw answers like “41.78%” where the key expected “41.78”. The [scorer](https://github.com/EvolvingLMMs-Lab/lmms-eval/blob/31e9968e7c8a1c58d469f5ad497f4c8d52425927/lmms_eval/tasks/chartqa/utils.py) converts percentages to fractions. I asked for the number on the displayed scale without unit names, percent signs or thousands separators. Then I froze the instruction and tried both versions on 120 different charts.

![Scores and native output tokens for four settings on 120 fresh ChartQA cases](../media/deepseek-1214-visuals/chartqa.png)

| 120 fresh questions | Original wording | Explicit format | Output tokens with explicit format |
|---|---:|---:|---:|
| Thinking off | 105/120 | **108/120** | 384 |
| Low thinking | 68/120 | **110/120** | 40,184 |

On low thinking, 44 misses became passes and two passes became misses. **In 41 of the 44 gains, the same numeral was already there.** The first answer included a percent sign in 29 cases, unit or scale words in seven and just a thousands separator in five. Removing units can change meaning for a reader. The score mostly tells me how the model formatted answers for this grader.

For quick chart questions I’d specify the format and leave thinking off. Low thinking got two more correct at roughly 105 times the total output tokens. Its lead was 1.7 percentage points, with a paired 95% interval of −2.5 to +5.8 points. The much larger change from wording alone on low was +35 points, with an interval of +25.8 to +44.2. All 480 fresh responses ended naturally. The sample was balanced between 60 human-written and 60 generated questions.

On the original 48 questions, the earlier Inkling 2 Mini run scored 19/48, DeepSeek with thinking off scored 39/48 and low thinking scored 21/48. The new instruction moved DeepSeek low to 43/48 and off stayed at 39/48. Inkling used a different serving stack and hardware allocation.

[Explore each case](https://jlacroix82.github.io/local-ai-lab/deepseek-1214-visuals/#read) · [All 672 local DeepSeek grades](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/chartqa.csv) · [Changed outcomes](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/changed-grades.csv) · [Paired analysis](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/chartqa-summary.json)

## Drawing from data

I gave DeepSeek two single-response SVG tasks. The [travel poster](../media/deepseek-1214-visuals/north-coast.png) included a lighthouse, boat, three gulls and both captions. The path runs off the bottom edge. Its [performance chart](../media/deepseek-1214-visuals/throughput.png) reproduced all eight values and 14 labels I requested from the [TP8 measurements](https://github.com/jlacroix82/local-ai-lab/blob/c3d41d4e2ac9a9bc5787f119c3b81588860680ef/data/deepseek-1214-tp8/2026-12-15-tp8/chart.csv). It spaced worker counts as categories, so the slopes need to be read with care.

| One prompt, 4m 13s | One prompt, 2m 15s |
|---|---|
| ![North Coast sunset with a lighthouse and boat](../media/deepseek-1214-visuals/north-coast.png) | ![DeepSeek’s drawing of throughput and median per-user speed](../media/deepseek-1214-visuals/throughput.png) |

A separate [20-image pilot](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/image-pilot.csv) passed 20/20 on text recognition, forms, charts, counting and paths. That was only four cases per category.

## How I ran it

I used the [official 1214 checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/8108c1f477ea07125394e8be834696f6f9b13cfe) on eight 128 GB DGX Sparks with CPU and GPU capped at 2 GHz. The same adapted vLLM 1107 deployment from Lab Note 15 used DSpark with five draft positions, a verification cost of 0.020 and a 131,072-token session window. A local agent used Blender 4.0.2 on Linux arm64, with 40 minutes for the plane and 45 for the train. The 3D and SVG runs used high thinking at temperature 1. Chart answers used greedy decoding. I set no per-response output cap. Some requests overlapped, so timings include contention.

The lowest sampled available memory was 12.86 GiB. GPU temperature peaked at 64°C and the highest board reading was 68.1°C. All 16 RoCE ports carried writes. Packet sequence counters rose, with no completion or out-of-buffer errors recorded. I did not isolate a performance cost. A separate client memory check paused the development run before the next request. It resumed at the first unanswered question. No serving node crossed its 8 GiB floor.

[Methods and evidence at the tested commit](https://github.com/jlacroix82/local-ai-lab/tree/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals) · [Verification script](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/verify.py) · [Checksums](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/data/deepseek-1214-visuals/2026-12-15-visuals/SHA256SUMS) · [Gallery source and embedded GLBs](https://github.com/jlacroix82/local-ai-lab/blob/110984226019c96b0c882284a99dab4bca45c904/docs/deepseek-1214-visuals/index.html)
