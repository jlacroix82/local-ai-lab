"use strict";

const params = new URLSearchParams(window.location.search);
const qaMode = params.has("qa");
document.documentElement.classList.toggle("embed", params.has("embed"));
const shell = document.getElementById("shell");
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d", { alpha: false });
const title = document.getElementById("title");
const pitch = document.getElementById("pitch");
const phaseLabel = document.getElementById("phase");
const progress = document.getElementById("progress");
const message = document.getElementById("message");
const actions = document.getElementById("actions");
const restart = document.getElementById("restart");
const held = new Set();
const taps = new Set();
const touches = new Map();
const labels = new Map();
let game;
let state;
let ticks = 0;
let failure = null;
const permitted = new Set(["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Space", "Enter", "KeyA", "KeyD",
    "KeyQ", "KeyE", "Digit1", "Digit2", "Digit3", "Digit4"]);
const displayKeys = {
    ArrowLeft: "←", ArrowRight: "→", ArrowUp: "↑", ArrowDown: "↓", Space: "Space", Enter: "Enter",
    KeyA: "A", KeyD: "D", KeyQ: "Q", KeyE: "E", Digit1: "1", Digit2: "2", Digit3: "3", Digit4: "4"
};

function fail(error) {
    failure = error instanceof Error ? error.message : String(error);
    shell.dataset.state = "error";
    phaseLabel.textContent = "Build error";
    message.textContent = failure;
    console.error(failure);
}

function boundedString(value, max) {
    return typeof value === "string" && value.trim().length > 0 && value.length <= max;
}

function ingest() {
    const value = game.read();
    if (!value || !["play", "won", "lost"].includes(value.phase) ||
        !boundedString(value.progress, 90) || !boundedString(value.hint, 200)) {
        throw new Error("read() must return a valid phase, progress string and game hint.");
    }
    state = { phase: value.phase, progress: value.progress, hint: value.hint };
    const phaseText = { play: "In play", won: "Complete", lost: "Try again" }[state.phase];
    if (phaseLabel.textContent !== phaseText) phaseLabel.textContent = phaseText;
    if (progress.textContent !== state.progress) progress.textContent = state.progress;
    if (message.textContent !== state.hint) message.textContent = state.hint;
    shell.dataset.phase = state.phase;
}

function draw() {
    if (ctx.reset) ctx.reset();
    ctx.save();
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = "#101d26";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    try { game.draw(ctx); } finally { ctx.restore(); }
}

function down(key) {
    return held.has(key) || [...touches.values()].includes(key);
}

function release() {
    held.clear();
    touches.clear();
    taps.clear();
    for (const node of actions.querySelectorAll("button")) node.dataset.pressed = "false";
}

function reset() {
    if (!game || failure) return;
    try {
        release();
        game.reset();
        ticks = 0;
        ingest();
        draw();
    } catch (error) { fail(error); }
}

function tick() {
    if (!game || failure) return;
    if (state.phase === "play") {
        game.step({ down, tap: key => taps.has(key) });
        ticks++;
        ingest();
    }
    taps.clear();
}

function register(code, caption) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.key = code;
    button.setAttribute("aria-label", caption);
    const key = document.createElement("kbd");
    key.textContent = displayKeys[code];
    button.append(key, document.createTextNode(caption));
    button.addEventListener("pointerdown", event => {
        if (event.button !== 0) return;
        event.preventDefault();
        if (!down(code)) taps.add(code);
        touches.set(event.pointerId, code);
        button.dataset.pressed = "true";
        button.setPointerCapture(event.pointerId);
    });
    function stop(event) {
        touches.delete(event.pointerId);
        button.dataset.pressed = String(down(code));
    }
    button.addEventListener("pointerup", stop);
    button.addEventListener("pointercancel", stop);
    button.addEventListener("lostpointercapture", stop);
    button.addEventListener("click", event => {
        if (event.detail === 0) taps.add(code);
    });
    actions.append(button);
}

function snapshot() {
    return { ...state, ticks, failure, keys: [...new Set([...held, ...touches.values()])].sort() };
}

try {
    game = createGame(Object.freeze({ width: canvas.width, height: canvas.height, dt: 1 / 60 }));
    if (!game || !boundedString(game.title, 80) || !boundedString(game.pitch, 220) ||
        ![game.reset, game.step, game.draw, game.read].every(fn => typeof fn === "function") ||
        !Array.isArray(game.controls) || !game.controls.length || game.controls.length > 12) {
        throw new Error("The game did not implement the starter contract.");
    }
    for (const item of game.controls) {
        if (!Array.isArray(item) || item.length !== 2 || !permitted.has(item[0]) ||
            labels.has(item[0]) || !boundedString(item[1], 44)) {
            throw new Error("Invalid or duplicate game control.");
        }
        labels.set(item[0], item[1]);
        register(item[0], item[1]);
    }
    title.textContent = game.title;
    pitch.textContent = game.pitch;
    document.title = game.title;
    reset();
    if (!failure) shell.dataset.state = "ready";
} catch (error) { fail(error); }

window.addEventListener("keydown", event => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.target === restart) return;
    if (event.code === "KeyR") {
        if (!event.repeat) reset();
        return;
    }
    if (!labels.has(event.code)) return;
    event.preventDefault();
    if (!held.has(event.code)) taps.add(event.code);
    held.add(event.code);
});
window.addEventListener("keyup", event => { held.delete(event.code); });
window.addEventListener("blur", release);
window.addEventListener("pagehide", release);
document.addEventListener("visibilitychange", () => { if (document.hidden) release(); });
restart.addEventListener("click", reset);

if (qaMode) {
    window.__studioTest = {
        snapshot,
        about() {
            return { title: game?.title, pitch: game?.pitch, controls: [...labels.keys()], routes: game?.qa };
        },
        step(count) {
            if (!Number.isInteger(count) || count < 0 || count > 900 || failure) return snapshot();
            try {
                for (let index = 0; index < count; index++) tick();
                draw();
            } catch (error) { fail(error); }
            return snapshot();
        }
    };
} else {
    let last = null;
    let spare = 0;
    function animate(now) {
        if (failure) return;
        if (last === null || document.hidden) last = now;
        spare = Math.min(spare + Math.max(0, now - last), 83);
        last = now;
        try {
            while (spare >= 1000 / 60) {
                tick();
                spare -= 1000 / 60;
            }
            draw();
        } catch (error) { fail(error); }
        if (!failure) requestAnimationFrame(animate);
    }
    if (!failure) requestAnimationFrame(animate);
}
