Your task is to author one complete small original game for a shared browser starter. You have already received the studio skill entrypoints. Apply their design, presentation and acceptance principles to this contained author-only task. The coordinator runs, tests and captures your game after delivery. You have no tools and should make no execution or visual-review claims.

Return one complete JavaScript function named createGame(api). Return code only, optionally in one JavaScript fence. Keep it below 220 lines. Make one genuine, playable 30–90 second concept with a useful first decision, distinctive artwork drawn with Canvas and a meaningful failure. Avoid text-heavy interfaces and blank mockup panels. Design exactly to the supplied brief and starter API.

The starter supplies a clear CanvasRenderingContext2D at the start of draw, world width 800, height 480, and a separate HUD showing the name, controls, progress and hint. Use the whole canvas for gameplay artwork. Use only local standard Canvas drawing, arrays, numbers, strings and Math. Do not load resources, access page globals or use a timer. Do not use Math.random. All progress must follow actual rules and actual key events.

Return this object from createGame(api):

  {
    title: "Your game title",
    pitch: "One sentence to show on the comparison card",
    controls: [["ArrowLeft","Move left"],["Space","Jump"]],
    reset() { /* restore deterministic starting state */ },
    step(input) { /* one tick at exactly 1/60 s */ },
    draw(ctx) { /* draw the current real game state */ },
    read() { return {phase:"play", progress:"0 / 2", hint:"What to do next"}; },
    qa: {
      win: [[["ArrowRight"],25],[[],1],[["Space","ArrowRight"],35]],
      loss: [[[],175]]
    }
  }

api contains only width, height, and dt (1/60). The input object has input.down(code) while held and input.tap(code) only on the first tick of a new press. Key codes are ArrowLeft, ArrowRight, ArrowUp, ArrowDown, Space, Enter, KeyA, KeyD, KeyQ, KeyE and Digit1 through Digit4. R is reserved for restart. Include only the actual game controls in controls. The phase in read() must become 'won' or 'lost' through the actual mechanic. Show progress before victory, useful failure text and feedback for the game's main action. A clean reset must restore the same board and progress after either terminal outcome.

qa.win and qa.loss are required deterministic lists of genuine keyboard segments for the exact game. A segment is [keysToHold, tickCount]. The runner transitions from the previous held set to this set, then advances tickCount ticks. Use [[],1] between repeated taps of the same key and use overlapping keys when necessary. Work out a valid actual route or timing from your mechanics. A route has at most 40 segments and 900 total ticks. Each route starts fresh. The runner must see actual phase 'won' or 'lost' as appropriate, and a play-state change on a successful route. Finish in a visibly different state. Do not create a special testing path in the game. Do not refer to QA routes in step() or in read().

Keep the interface clear at a narrower scale. All on-canvas assets must be drawn by your own code. The starter supplies keyboard, on-screen button controls, restart, canvas scaling and game packaging.
