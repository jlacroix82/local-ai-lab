# Matched Canvas game comparison method

Each of ten original briefs ran once on each of three model configurations.
The coordinator supplied a frozen system prompt, the same JavaScript
authoring contract and the same brief text to all three configurations.
`briefs.json` contains the exact ten design directions. The submitted user
prompt for each brief is the contract with trailing whitespace removed,
followed by `\n\nMatched design direction\n\n`, the brief's `direction` and a
final newline. The retained user and system prompt hashes identify the
input pair. The public files omit the system prompt's private skill text.

## Generation and repair

- The model returned a `createGame(api)` function with the game rules, Canvas
  drawing and keyboard routes for a win and a loss. Each original request
  used temperature 0.25, top-p 0.95 and a 5,600-token output limit. The
  authoring stage exposed zero interactive tools to the model. The
  coordinator handled all packaging and browser checks.
- The shared runtime and CSS supplied input, the HUD, reset, responsive
  sizing and the deterministic 60 Hz test clock. Their published copies
  match the code embedded in the accepted packages. The normal browser entry
  point used its regular animation clock.
- DeepSeek used the provider-default response mode. Scored Qwen requests used
  direct-answer mode after service recovery. Inkling used low reasoning
  for the first scored response, and the repair requests asked for reasoning
  effort `none`. Per-attempt receipts retain the streaming flags and in-flight
  limits where recorded. Checkpoint hashes, quantization, exact serving
  topology and clock limits were unavailable for this handoff.
- A failing game could receive one model repair request. Later tester
  intervention either supplied a different legal input route with identical
  game bytes or changed the game code. The additional Inkling recovery began
  with the `createGame(api)` function header already in the response. It
  belongs to a separate delivery stage. Attempt numbers identify stage slots
  and can skip values. `model_repair_requests` and
  `extra_model_prefill_requests` count actual recorded model requests.

## Browser acceptance

1. Open the packaged page in isolated Chromium. Capture console errors and
   block unexpected nonlocal traffic. Count a launch once the game reports
   ready. Require the initial game phase to be `play` before running routes.
2. Use browser key events with the deterministic clock. Require a visible or
   HUD change on the winning route before the terminal state, both expected
   win and loss states, and a restart to the initial board from each state.
   Model-declared routes were limited to 40 segments, and independently
   supplied routes could use 160. Both were capped at 900 ticks per route.
3. Check a 390 × 844 browser viewport and an on-screen button's hold and
   release. Open the normal time-driven entry point separately. Require
   distinct screenshots for opening, in-progress, win and loss states.
4. Match each selected `play.html` hash to the archived browser and offline
   readback records. The delivered contact sheet contains one archived
   comparison image per brief and shows the final selected variants.

`results.json` contains the actual recorded outcomes for first and later
attempts with separate package hashes wherever a package was built. The
`input_progress` check covers the recorded board or HUD change. Separate
movement mechanics and numeric scoring assertions are marked `not_tested`.
The timing field measures a model request through its response and includes
failed or truncated completions in the median. Elapsed time to a first
playable build was not measured. The ten earlier Qwen transport attempts and
the separate Inkling format probes remain outside the scored first-response
sample. The published handoff includes general-purpose starter code,
synthetic briefs, screenshots and allowlisted evidence fields.
