"""Recount the released data, using Python 3.10+ and the standard library."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
from random import Random
from statistics import median

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run without -O to enable the consistency checks.")


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def tally(records, *keys):
    return [sum(int(x[k] or 0) for x in records) for k in keys]


def uncertainty(records, mapping):
    groups = defaultdict(list)
    for x in records:
        groups[mapping[x["issue"]]].append(int(x["candidate"]) - int(x["fixed"]))
    pairs = [(sum(v), len(v)) for _, v in sorted(groups.items())]
    observed = sum(d for d, n in pairs)
    counts = Counter({0: 1})
    for diff, _ in pairs:
        new = Counter()
        for value, count in counts.items():
            new[value - diff] += count
            new[value + diff] += count
        counts = new
    p = sum(n for x, n in counts.items() if abs(x) >= abs(observed)) / sum(counts.values())
    rng = Random(236018)
    draws = []
    for _ in range(10000):
        sample = rng.choices(pairs, k=len(pairs))
        draws.append(100 * sum(x for x, _ in sample) / sum(n for _, n in sample))
    draws.sort()
    return round(draws[249], 4), round(draws[9749], 4), round(p, 9)


panels = rows("rounds.csv")
assert set(range(1, 25)) == {int(x["round"]) for x in panels}
ids = rows("issues.csv")
assert len(ids) == len({x["issue"] for x in ids}) == 869
assert len({x["project"] for x in ids}) == 17
assert {x["issue"] for x in ids if x["first_round"] == "13"} == {
    x["issue"] for x in ids if x["issue"].startswith("D")
}
waves = rows("r1-13/r01-queue.csv")
assert len(waves) == 8
assert all(int(x["passed"]) == 161 and int(x["same_grade"]) == 164 for x in waves)
for field, target in [("wall", -1.03), ("first_p95", 5.16)]:
    blocks = [{x["arm"]: float(x[field]) for x in waves[j:j + 2]} for j in range(0, 8, 2)]
    assert round(median((b["model"] / b["FIFO"] - 1) * 100 for b in blocks), 2) == target
timings = [x for x in rows("r1-13/r01-kernel.csv") if x["shape"] == "draft128" and x["arm"] == "v2"]
assert sorted((float(x["control_us"]), float(x["candidate_us"])) for x in timings) == [
    (7.85475, 3.8225), (14.304, 11.968)]
early = rows("r1-13/paired.csv")
distinct = set()
for x in panels:
    if not 2 <= int(x["round"]) <= 13:
        continue
    cohort = [t for t in early if t["panel"] == x["panel"]]
    assert len(cohort) == len({t["item"] for t in cohort}) == int(x["trials"])
    assert tally(cohort, "start", "control", "candidate") == [
        int(x[k]) for k in ("start_pass", "control_pass", "candidate_pass")]
    assert sum(t["control"] < t["candidate"] for t in cohort) == int(x["candidate_only"])
    assert sum(t["control"] > t["candidate"] for t in cohort) == int(x["control_only"])
    if x["scope"] == "featured contrast" and x["stage"] == "final":
        assert all(t["start"] <= min(t["control"], t["candidate"]) for t in cohort)
        assert not distinct.intersection(t["item"] for t in cohort)
        distinct.update(t["item"] for t in cohort)
        r, = [s for s in rows("recovery.csv") if s["round"] == x["round"]]
        for a, b in zip(("trials", "start_pass", "control_pass", "candidate_pass", "control_only", "candidate_only"),
                        ("issues", "first", "control_solves", "tested_solves", "control_only", "tested_only")):
            assert x[a] == r[b]
assert len(distinct) == 620
assert tally(rows("recovery.csv"), "first", "control_solves", "tested_solves", "control_only",
             "tested_only") == [158, 228, 228, 13, 13]
print("24 rounds, 869 distinct issue labels across 17 projects. R6–13 both 228/620, 13 unique each.")
late = rows("r14-24/attempts.csv")
assert len({(x["issue"], x["sample"], x["run"]) for x in late}) == len(late) == 2703
assert {x["issue"] for x in ids} == (
    {x["item"] for x in rows("r1-13/r02-r05-jobs.csv") if x["round"] == "5"} |
    {x["item"] for x in early if int(x["round"]) > 5} | {x["issue"] for x in late})
assert all(x["first"] <= min(x["fixed"], x["candidate"]) for x in late)
scores = rows("r14-24/scores.csv")
for x in scores + rows("r14-24/samples.csv"):
    part = [t for t in late if t["run"] == x["run"] and t["sample"] == x.get("sample", t["sample"])]
    assert len(part) == int(x.get("n", x.get("attempts")))
    assert tally(part, "first", "fixed", "candidate") == [
        int(x.get("first", x.get("opening"))), int(x["fixed"]), int(x["candidate"])]
    assert sum(t["fixed"] < t["candidate"] for t in part) == int(x.get("wins", x.get("gained")))
    assert sum(t["fixed"] > t["candidate"] for t in part) == int(x.get("losses", x.get("lost")))
for x in rows("r14-24/learning.csv"):
    r, = [s for s in scores if s["stage"] == "dev" and s["round"] == x["round"]]
    assert int(r["candidate"]) - int(r["fixed"]) == int(x["extra_solved"])
    assert int(x["extra_solved"]) - max(0, int(x["more_regressing_issues"])) == int(x["score"])
blind = [x for x in late if x["issue"].startswith("B")]
assert len(blind) == 180 and tally(blind, "fixed", "candidate") == [57, 55]
final = [x for x in late if x["run"] == "confirmation"]
assert len({x["issue"] for x in final}) == 60 and len(final) == 180
assert tally(final, "first", "fixed", "candidate") == [35, 58, 69]
assert tally([x for x in final if x["sample"] == "0"], "first", "fixed", "candidate") == [12, 19, 23]
for arm, exp in [("fixed", [70, 69, 6, 11, 41]), ("candidate", [24, 108, 10, 16, 28])]:
    broken = [x for x in final if int(x[arm + "_broken_checks"] or 0)]
    assert tally(final, arm + "_unchanged", arm + "_graded") + [
        len({x["issue"] for x in broken}), len(broken), *tally(broken, arm + "_broken_checks")] == exp
    cost, = [x for x in rows("r14-24/procedures.csv") if x["run"] == "confirmation" and x["strategy"] == arm]
    assert int(cost["n"]) == len(final) + 2 * int(cost["retries"]) == 470
    seconds = float(cost["generation_s"]) + float(cost["grading_s"])
    print(arm, "charged seconds", round(seconds, 2), "passing attempts per charged hour",
          round(3600 * tally(final, arm)[0] / seconds, 1))
summary, = [x for x in scores if x["run"] == "confirmation"]
for by, keys in [("issue_order", ("lower_pp", "upper_pp", "paired_p")),
                 ("shared_file_group", ("file_lo", "file_hi", "file_p"))]:
    order = {x["issue"]: int(x[by]) for x in rows("r14-24/final-groups.csv")}
    result = uncertainty(final, order)
    assert result == tuple(float(summary[k]) for k in keys)
    print(by, "95% interval (pp), two-sided p", result)

edits = [r for r in rows("r14-24/draft-batches.csv") if r["run"] == "confirmation" and r["stage"] == "edit"]
outside = [sum(int(r[f"a{i}"]) for i in range(6, 17)) for r in edits]
assert (len(edits), max(outside), sum(outside)) == (24, 26420, 32381)
print("Counts and paired checks passed.")
