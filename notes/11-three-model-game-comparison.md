# Two of 30 first attempts passed the full browser game check

*Lab Note 11 · Thirty browser games from ten matched briefs*

- **Status** — Measured on one sample per model and brief
- **Run date** — 2026-11-26 batch start
- **Run ID** — `2026-11-26-matched-canvas`
- **Suggested section** — Lab Notes
- **Source revision** — [Shared Canvas runtime and stylesheet](https://github.com/jlacroix82/local-ai-lab/tree/28f2aac7d507b4ed7f65e771b91cf4c840e87175/data/three-model-game-comparison/2026-11-26-matched-canvas/starter)

## Finding

Across ten matched briefs, 19 of 30 initial outputs reached the browser's ready state and two passed the full check. Five had passed by the second model response. All 30 final packages passed the browser checks after the later recovery stages. Testers changed game code in 13 of those packages.

[View all 30 delivered games side by side, one brief per row](https://github.com/jlacroix82/local-ai-lab/blob/28f2aac7d507b4ed7f65e771b91cf4c840e87175/media/three-model-game-comparison/30-game-contact-sheet.png)

## Setup

- **Hardware** — Isolated Chromium on one ARM64 Linux validation worker. Exact inference hardware counts, accelerator memory, and power or clock limits were unavailable in the comparison receipts.
- **Models** — Served IDs were `deepseek-v4.1-flash`, `qwen3.8-flash-next`, and `inkling-2-mini-native`. Checkpoint revisions and quantization were not recorded. DeepSeek used the provider-default response mode, Qwen used direct-answer mode, and Inkling's scored first responses used low reasoning.
- **Runtime** — A shared JavaScript Canvas starter supplied input, the HUD, reset, and viewport sizing. The verification route used a deterministic 60 Hz clock and real keyboard events. The checker also opened the ordinary browser entry point and exercised an on-screen button at 390 × 844.
- **Workload** — Ten identical original briefs per model with frozen prompts, no interactive authoring tools, and an initial 5,600-token output cap. Temperature was 0.25 and top-p was 0.95. A failed initial candidate could receive one model repair request before the later recovery work. [Exact briefs](https://github.com/jlacroix82/local-ai-lab/blob/28f2aac7d507b4ed7f65e771b91cf4c840e87175/data/three-model-game-comparison/2026-11-26-matched-canvas/briefs.json) · [Shared authoring contract](https://github.com/jlacroix82/local-ai-lab/blob/28f2aac7d507b4ed7f65e771b91cf4c840e87175/data/three-model-game-comparison/2026-11-26-matched-canvas/authoring-contract.md)

## Results

| Metric | DeepSeek V4.1 Flash | Qwen 3.8 Flash Next | Inkling 2 Mini |
| --- | ---: | ---: | ---: |
| Scored first requests | 10 | 10 | 10 |
| First requests with answer text | 10 | 10 | 9 |
| First outputs reaching browser ready state | 9 | 6 | 4 |
| Passed the full check on the first attempt | 0 | 0 | 2 |
| Passed by the second model response | 2 | 0 | 3 |
| Final packages without tester code edits | 7 | 2 | 8 |
| Final packages passing browser checks | 10 | 10 | 10 |
| Median first-request time, seconds | 24.9 | 63.3 | 138.9 |

The full check required progress during play, reaching both win and loss, and restoring the initial board after each ending. A tester route supplied a different legal sequence of inputs to the same game bytes. In a separate Inkling recovery stage, supplying the opening JavaScript function header contributed to five delivered variants. Two of those five also needed tester code edits.

| Matched brief | DeepSeek V4.1 Flash | Qwen 3.8 Flash Next | Inkling 2 Mini |
| --- | --- | --- | --- |
| Light routing | Tide Station · tester edit | Tide Station · tester edit | Tide Station · tester route |
| Tug salvage | Sunset Salvage · tester edit | Tidewrack Salvage · tester route | Eddy Haul · prefill and tester route |
| Garden traversal | Copper Courier · tester route | Garden Courier · tester edit | Seed Courier · first attempt |
| Turn-based stealth | Violet Archive Heist · tester route | Archive Lanes · tester edit | Quiet Vault · prefill and tester edit |
| Crate logistics | Orchard Crates · tester edit | Orchard Delivery · tester edit | Orchard Switch · prefill and tester edit |
| Rail dispatch | Night Junction · tester route | Night Dispatch · tester edit | Junction Dispatch · tester route |
| Fragile-ice route | Thin Ice Courier · model repair | Thin Ice Courier · tester edit | Ice Crossing · model repair |
| Harbor defense | Storm Harbor · model repair | Storm Harbor Watch · tester edit | Harbor Ward · prefill and tester route |
| Inertial recovery | Signal Run · tester route | Signal Drift · tester route | Orbital Yield · prefill and tester route |
| Visual rhythm | Lantern Beat · tester route | Lantern Signal · tester edit | Lantern Beat · first attempt |

Early failures included truncated code, invalid input traces, and traces that missed the expected ending. Ten earlier Qwen transport attempts are recorded outside the scored sample. A separate Inkling default-mode probe hit its output limit without yielding code. The route-only Qwen harbor build exposed a further gap. It could win while idle. The selected repair lost in the idle check and won during active play, including a run that took damage.

## Evidence and reproduction

- The receipt lists 30 variants and their first and later attempts, including generation and browser outcomes, intervention stages, and separate package hashes. A digest identifies each checked build while the separate final screenshots show the selected packages. [Per-attempt evidence](https://github.com/jlacroix82/local-ai-lab/blob/28f2aac7d507b4ed7f65e771b91cf4c840e87175/data/three-model-game-comparison/2026-11-26-matched-canvas/results.json)
- The method specifies how to reconstruct each user prompt, apply the common runtime, and run the browser checks. [Method and acceptance conditions](https://github.com/jlacroix82/local-ai-lab/blob/28f2aac7d507b4ed7f65e771b91cf4c840e87175/data/three-model-game-comparison/2026-11-26-matched-canvas/methods.md)

## Limitations

The first-attempt check includes the model's supplied win and loss input traces. A bad trace can fail even when a tester later shows that the original game is playable. Movement and numeric scoring did not have separate assertions across all genres. Tester input routes could use longer traces, and some builds received additional model or tester work. The final results measure delivered playability under that assisted workflow.

The request timings cover different response modes, service scheduling and recovery conditions. The trial did not measure elapsed time to a first playable build or repeat runs across identical serving configurations. Physical-phone tests, sustained play, and independent judgments of fun or visual quality remain open. The public evidence contains synthetic briefs, the generic starter, checksums and screenshots. The full game packages and raw private inputs are excluded.
