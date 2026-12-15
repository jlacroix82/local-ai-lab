"""Recompute chart entries and totals from the public CSVs."""
import csv
from pathlib import Path
from statistics import median

def rows(name):
    with Path(__file__).with_name(name + ".csv").open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))

def match(records, point):
    (entry,) = [r for r in records if r["arm"] == point["profile"] and r["c"] == point["requests"]]
    return entry

mixed = rows("sustained")
code = rows("code")
assert sum(int(r["n_sent"]) for r in mixed) == 12063
assert sum(int(r["requests"]) for r in code) == 4947
for point in rows("chart"):
    m = match(mixed, point)
    c = match(code, point)
    assert float(m["seconds"]) == 300 and m["verified"] == "True"
    assert m["tps"] == point["mixed_tok_s"]
    assert m["per_user_p50"] == point["median_user_mixed_tok_s"]
    assert round(1000 * float(m["ttft_p95"])) == int(point["p95_mixed_ttft_ms"])
    assert c["whole_wave_median"] == point["code_wave_tok_s"]
    assert m["chris1209"] == point["earlier_1017_sonar_tok_s"]
assert all(r["passed"] == "161" and r["stops"] == r["same_text_as_cap128"] == "164" for r in rows("programming"))
work = rows("checked-work")
for layout, passed, jobs in [("hermes", 63, 68), ("repo-agents", 424, 424)]:
    group = [r for r in work if r["layout"] == layout]
    assert sum(int(r["strict"]) for r in group) == passed
    assert sum(int(r["jobs"]) for r in group) == jobs
    assert all(r["jobs"] == r["saved_once"] for r in group)
for wave in ["early8", "late8", "replay8"]:
    print(wave, median(float(r["first_tool_median"]) for r in work if r["wave"] == wave))
print("Chart values and totals verified")
