"""Run python3 verify.py in a checkout of the evidence commit. Uses no network or model."""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
ROOT = Path(__file__).resolve().parent


def table(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def verify_integrity():
    lines = (ROOT / "SHA256SUMS").read_text().splitlines()
    for line in lines:
        expected, name = line.split("  ", 1)
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT.parents[2])
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, name
    print(len(lines), "file hashes verified")


def check_workers():
    jobs = defaultdict(list)
    for group in ("screen", "confirmation", "revision", "followup"):
        for row in table(group + "/worker-jobs.csv"):
            assert row["pass_strict"] == row["saves"] == row["natural"] == "1"
            assert 0 <= int(row["cached"]) <= int(row["opening"])
            assert 0 < float(row["tool_ms"]) <= float(row["tested_ms"]) <= float(row["done_ms"])
            jobs[row["wave"]].append(row)
    assert sum(map(len, jobs.values())) == 5189 and len(jobs) == 1111
    groups = [g + "/waves.csv" for g in ("screen", "confirmation", "followup")]
    groups += ["revision/all-waves.csv", "followup/three-edits.csv"]
    trials = set()
    primers = 0
    for name in groups:
        for r in table(name):
            trials.add(r["label"])
            key = r["label"]
            if "step" in r:
                key += f"-{r['pos']}-{r['letter']}-s{r['step']}"
            else:
                key += f"-{int(r['block']):02}-{r['pos']}-{r['letter']}"
                if "variant" in r:
                    key += "-" + r["variant"]
            lane = jobs.pop(key)
            assert int(r["n"]) == int(r["strict"]) == int(r["saves"]) == len(lane)
            if r.get("variant", "") == "prime" or ("variant" not in r and r["block"] == "0"):
                primers += len(lane)
            assert len(set(x["slot"] for x in lane)) == len(lane)
            for a, b in (("opening", "opening"), ("cached", "hits"), ("out", "out")):
                assert sum(int(x[a]) for x in lane) == int(r[b])
            for a, b, agg in (("tool_ms","offer_first",median), ("tested_ms","offer_test",median), ("done_ms","last_done",max)):
                assert abs(agg(float(x[a]) for x in lane) / 1000 - float(r[b])) < 1e-6, (key, b)
    assert not jobs and len(trials) == 70 and primers == 608
    interruptions = table("confirmation/interruptions.csv")
    assert sum(int(x["attempts"]) for x in interruptions) == 11
    assert sum(int(x["exact"]) for x in interruptions) == 10
    print("70 complete panels, 608 primers + 4581 timed or follow-up jobs. 11 attempts kept apart.")


def check_sessions():
    for study, file, count in (("one","revision/all-waves.csv",2), ("three","followup/three-edits.csv",4)):
        trials = defaultdict(list)
        for r in table(file):
            if int(r["n"]) != 8 or (study == "one" and r["label"] != "pgx19ordinary3"):
                continue
            trials[int(r["block"]), r["letter"]].append(r)
        assert len(trials) == 12
        if study == "three":
            edits = [r for group in trials.values() for r in group if r["step"] != "0"]
            assert sum(int(r["exact"]) for r in edits) == 288
            assert all(int(r["stale_checked"]) == int(r["step"]) * 8 for r in edits)
        observed = {}
        for k, rr in trials.items():
            assert len(rr) == count and rr[0]["variant"] == "prime" and int(rr[0]["hits"]) == 0
            results = dict(initial_wave_s=float(rr[0]["total_done"]),
                           followups_s=sum(float(r["total_done"]) for r in rr[1:]),
                           all_waves_s=sum(float(r["total_done"]) for r in rr),
                           ready_only_s=sum(float(r["last_done"]) for r in rr),
                           opening_tokens=sum(int(r["opening"]) for r in rr),
                           fresh_opening_tokens=sum(int(r["opening"])-int(r["hits"]) for r in rr))
            saved, = [r for r in table("followup/including-first-job.csv") if r["study"] == study
                      and r["method"] == rr[-1]["variant"] and int(r["block"]) == k[0]]
            for field, value in results.items():
                assert math.isclose(value, float(saved[field]), rel_tol=1e-12)
            observed[k] = results["all_waves_s"]
        for arm in ("RA" if study == "one" else "RAC"):
            totals = [observed[i, arm] for i in range(1,5)]
            savings = [100*(1 - t / observed[i, "R"]) for i, t in enumerate(totals, 1)]
            ready = [sum(float(q["last_done"]) for q in trials[i, arm][1:]) for i in range(1,5)]
            first = [float(trials[i, arm][-1]["offer_first"]) for i in range(1,5)]
            print(study, arm, "all waves incl. startup %.2f s, paired saving %.2f%%, ready edits %.2f s, final edit first tool %.2f s" %
                  (median(totals), median(savings), median(ready), median(first)))


def paging(limit):
    return ('"""Paging helpers for an offline report exporter."""\n\n'
            'def remaining_rows(total, sent):\n'
            '    """Unsent rows, floored at zero."""\n'
            '    return max(0, total - sent)\n\n\n'
            'def rows_for_page(requested):\n'
            '    """Clamp a page to this checkout’s row limit."""\n'
            f'    return min(max(0, requested), {limit})\n')


def check_targets():
    # Verify reference bytes only. Never execute a model-supplied file.
    by_session = defaultdict(list)
    for row in table("followup/row-limits.csv"):
        assert row["matching_arms"] == "3"
        assert hashlib.sha256(paging(int(row["actual"])).encode()).hexdigest() == row["target_sha256"]
        by_session[row["panel"],row["worker"]].append(row)
    assert len(by_session) == 33
    for rows in by_session.values():
        assert [int(r["step"]) for r in rows] == [0,1,2,3]
        limits = [int(r["actual"]) for r in rows]
        assert len(set(limits)) == 4 and min(limits) < limits[-1] < max(limits)
        assert all(a["actual"] == b["previous"] for a,b in zip(rows,rows[1:]))
    total = sum(int(r["stale_checked"]) for r in table("followup/three-edits.csv"))
    assert total == 594
    print("132 reference file hashes agree. Recorded stale-value checks:", total)


def check_controls():
    waves = table("baseline/waves.csv")
    assert sum(int(x["ok"]) for x in waves) == 2013 and all(int(x["errors"]) == 0 for x in waves)
    for s in table("baseline/concurrency.csv"):
        group = [z for z in waves if z["study"] == s["study"] and z["concurrency"] == s["concurrency"]]
        assert len(group) == 3 and all(int(z["total_tokens"]) == 128*int(z["ok"]) for z in group)
        assert sum(z["slo_pass"] == "True" for z in group) == int(s["passes"])
        for name in ("agg_tok_s","per_stream_wall_tok_s","p95_ttft_s"):
            assert median(float(z[name]) for z in group) == float(s[name])
        print(s["study"], "C"+s["concurrency"], s["agg_tok_s"], "aggregate tok/s,", s["passes"], "of 3 passed")
    for panel, sub in (("pgx19freshbscr3","confirmation"),("pgx19extendscr0","followup")):
        rows = [x for x in table(sub + "/waves.csv") if x["label"] == panel and int(x["block"])]
        for metric in ("last_done","total_done"):
            data = [median(float(r[metric]) for r in rows if r["letter"] == a) for a in "AB"]
            print(panel, metric, "%.2f -> %.2f s" % tuple(data))
    gpu = [r for r in table("confirmation/combined-a-8.csv") if r["panel"] == "confirmation" and 129 <= int(r["rows"]) <= 768]
    assert len(gpu) == 34 and sum(int(r["D_vs_A_wins"]) for r in gpu) == sum(int(r["triplets"]) for r in gpu) == 4896
    reductions = [float(r["D_vs_A"]) for r in gpu]
    print("Isolated GPU median time savings by size, %.2f%% to %.2f%%" % (min(reductions),max(reductions)))
    service = json.loads((ROOT/"followup/service.json").read_text())
    h = service["health"]
    assert h["window_s"] == 28800 and h["min_gib"] >= 8 and h["rails"] == 16
    assert sum(int(r["n"]) for r in table("followup/nodes.csv")) == h["count"]
    assert sum(int(r["packet_seq_err"]) for r in table("followup/rails.csv")) == h["seq_inc"]
    assert h["min_gib"] == min(float(r["min_gib"]) for r in table("followup/nodes.csv"))
    r = service["production_check"]["replay"]
    assert r["success"] == r["saves_once"] == 8 and r["total_cached_tokens"] == 8*r["min_cached_tokens"]
    print("Serving nodes, minimum %.2f GiB, final replay 8/8" % h["min_gib"])


if __name__ == "__main__":
    verify_integrity()
    check_workers()
    check_sessions()
    check_targets()
    check_controls()
