#!/usr/bin/env python3
"""Freeze the lab's 50-case pilot, or independently score harness JSONL. No service access."""

import argparse
from collections import Counter
from fractions import Fraction
import json
import math
from pathlib import Path
import re
import time

from quality_cases import CATEGORIES, Order, canonical, cases, code_ok, digest, unpack

VERSION = "lab-quality-1"
STATUSES = {"ok", "timeout", "truncated", "unsupported", "guard_stop", "error", "missing", "unverified"}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def make(seed, documents, min_tokens):
    require(
        64 <= documents <= 100000 and 1 <= min_tokens <= 10000000,
        "invalid document count or native input floor",
    )
    entries = list(cases(seed, documents))
    manifest = dict(
        suite=VERSION,
        seed=seed,
        documents=documents,
        min_tokens=min_tokens,
        ids=[row["id"] for row, key in entries],
        content=digest(entries),
    )
    return manifest, entries


def build(path, seed=42, documents=512, min_tokens=8192):
    manifest, entries = make(seed, documents, min_tokens)
    path.mkdir(mode=0o700, parents=True, exist_ok=False)
    (path / "manifest.json").write_text(canonical(manifest) + "\n", encoding="utf-8")
    with (path / "cases.jsonl").open("x", encoding="utf-8") as f:
        for row, key in entries:
            f.write(canonical({**row, "pack": digest(manifest)}) + "\n")
    return digest(manifest)


def load(path):
    manifest = unpack((path / "manifest.json").read_text(encoding="utf-8"))
    expected, entries = make(manifest["seed"], manifest["documents"], manifest["min_tokens"])
    require(manifest == expected, "manifest or suite version changed")
    pack = digest(manifest)
    public = [unpack(line) for line in (path / "cases.jsonl").read_text(encoding="utf-8").splitlines()]
    require(public == [{**row, "pack": pack} for row, key in entries], "changed prompts, IDs or tools")
    return manifest, public, [key for row, key in entries]


def run_case(case, seed, complete, max_turns=8):
    """Adapter for an already guarded harness. complete(messages, tools) returns a normalized chat choice plus usage."""
    require(type(max_turns) is int and max_turns > 0, "invalid turn limit")
    started = time.monotonic()
    messages = [{"role": "user", "content": case["prompt"]}]
    result = dict(
        id=case["id"],
        pack=case["pack"],
        status="error",
        answer="",
        events=[],
        requests=0,
        missing_usage=0,
        output_tokens=0,
    )
    state = Order(int(case["id"].split("-")[1]) - 1, seed) if case["tools"] else None
    for _ in range(max_turns):
        result["requests"] += 1
        try:
            reply = complete(messages, case["tools"])
        except TimeoutError:
            result["missing_usage"] += 1
            result["status"] = "timeout"
            break
        # Let harness/guard exceptions propagate so the caller can stop the campaign.
        use = reply.get("usage") or {}
        tokens = use.get("completion_tokens")
        if type(tokens) is int and tokens >= 0:
            result["output_tokens"] += tokens
        else:
            result["missing_usage"] += 1
        if result["requests"] == 1:
            result["input_tokens"] = use.get("prompt_tokens")
            result["intact"] = reply.get("intact") is True
        end = reply.get("finish_reason")
        msg = reply.get("message") or {}
        calls = msg.get("tool_calls") or []
        if end == "length":
            result["status"] = "truncated"
            break
        if end == "stop" and not calls and isinstance(msg.get("content"), str):
            result.update(status="ok", answer=msg["content"])
            break
        if end != "tool_calls" or not calls or not state:
            break
        messages.append(msg)
        try:
            for call in calls:
                uid = call["id"]
                name = call["function"]["name"]
                args = unpack(call["function"]["arguments"])
                output = state.call(uid, name, args)
                messages.append(dict(role="tool", tool_call_id=uid, content=canonical(output)))
                result["events"].append(
                    dict(id=uid, name=name, arguments=args, result_id=uid, result=output)
                )
        except (KeyError, TypeError, ValueError, RecursionError):
            break
    else:
        result["status"] = "truncated"
        result["turn_limit"] = True
    result["elapsed_s"] = time.monotonic() - started
    return result


def check(case, key, manifest, pred):
    cat = case["category"]
    i = int(case["id"].split("-")[1]) - 1
    status = pred.get("status", "missing")
    require(status in STATUSES, f"{case['id']}: unknown status")
    for name in ("requests", "missing_usage", "output_tokens", "input_tokens"):
        x = pred.get(name)
        require(x is None or (type(x) is int and x >= 0), f"{case['id']}: invalid {name}")
    if pred.get("requests") is not None:
        require((pred.get("missing_usage") or 0) <= pred["requests"], "excess missing usage")
    elapsed = pred.get("elapsed_s")
    require(
        elapsed is None or (type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0),
        "invalid elapsed time",
    )
    info = {
        k: pred.get(k)
        for k in ("requests", "missing_usage", "output_tokens", "input_tokens", "elapsed_s")
    }
    answer = pred.get("answer", "")
    require(isinstance(answer, str), "answer must be visible text")
    answer = answer.strip()
    correct = passed = False
    reason = status
    if cat == "Tool use" and status not in ("missing", "unsupported", "guard_stop", "unverified"):
        try:
            events = pred["events"]
            require(isinstance(events, list), "missing event list")
            correct, passed, reason = Order(i, manifest["seed"]).grade(events, answer)
        except (KeyError, TypeError, ValueError, RecursionError):
            reason = "invalid event log"
        if status != "ok":
            passed, reason = False, status
            if i == 9:
                correct = False
    elif status == "ok":
        reason = "wrong answer"
        if cat == "Reasoning":
            correct = answer.casefold() == key.casefold()
        elif cat == "Math":
            if (
                re.fullmatch(r"[+-]?(?:[0-9]+(?:[.][0-9]+|/[0-9]+)?|[.][0-9]+)", answer)
                and len(answer) <= 128
            ):
                try:
                    correct = Fraction(answer) == Fraction(key)
                except (ValueError, ZeroDivisionError):
                    pass
        elif cat == "Coding":
            correct = code_ok(i, answer)
            reason = "failed regression or expression format"
        elif cat == "Long-context accuracy":
            if (pred.get("input_tokens") or 0) < manifest["min_tokens"]:
                status, reason = "unverified", "short or unverified input"
            elif pred.get("intact") is not True:
                status, reason = "unverified", "truncated or unverified input"
            else:
                try:
                    correct = canonical(unpack(answer)) == canonical(key)
                except (ValueError, RecursionError):
                    pass
                reason = "incorrect join, amount or evidence"
        passed = correct
        if pred.get("events"):
            passed, reason = False, "unexpected tool use"
    return dict(
        id=case["id"],
        category=cat,
        status=status,
        correct=correct,
        passed=passed,
        reason="passed" if passed else reason,
        **info,
    )


def score(path, predictions):
    manifest, public, keys = load(path)
    pack = digest(manifest)
    responses = {}
    with predictions.open(encoding="utf-8") as f:
        for line in f:
            pred = unpack(line)
            uid = pred["id"]
            require(uid in manifest["ids"] and uid not in responses, f"unknown or repeated case {uid}")
            require(pred["pack"] == pack, "wrong pack")
            require("status" in pred, "status required")
            responses[uid] = pred
    results = [check(c, k, manifest, responses.get(c["id"], {})) for c, k in zip(public, keys)]

    def stats(rr):
        return dict(
            planned=len(rr),
            correct=sum(x["correct"] for x in rr),
            passed=sum(x["passed"] for x in rr),
            statuses=dict(Counter(x["status"] for x in rr)),
        )

    return dict(
        pack=pack,
        suite=VERSION,
        min_tokens=manifest["min_tokens"],
        overall=stats(results),
        categories={c: stats([r for r in results if r["category"] == c]) for c in CATEGORIES},
        results=results,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True, dest="action")
    b = sub.add_parser("build")
    b.add_argument("directory", type=Path)
    b.add_argument("--seed", type=int, default=42)
    b.add_argument("--documents", type=int, default=512)
    b.add_argument("--min-tokens", type=int, default=8192)
    s = sub.add_parser("score")
    s.add_argument("directory", type=Path)
    s.add_argument("responses", type=Path)
    try:
        args = parser.parse_args()
        if args.action == "build":
            print(build(args.directory, args.seed, args.documents, args.min_tokens))
        else:
            print(json.dumps(score(args.directory, args.responses), indent=2, allow_nan=False))
    except (OSError, TypeError, ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
