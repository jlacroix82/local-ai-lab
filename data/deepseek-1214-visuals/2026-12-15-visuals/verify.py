"""Verify the published measurements and, in a checkout, the two embedded GLBs."""
import base64
import csv
import hashlib
import json
import random
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
assert __debug__, 'Run with assertions enabled'


def rows(filename):
    with (ROOT / filename).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def load(filename):
    return json.loads((ROOT / filename).read_text(encoding='utf-8'))


def check_charts():
    summaries = load('chartqa-summary.json')
    arms = ('plain-off', 'plain-low', 'explicit-off', 'explicit-low')
    groups = defaultdict(dict)
    for r in rows('chartqa.csv'):
        case = groups[r['case_id']]
        assert r['arm'] in arms and r['arm'] not in case
        assert r['finish'] == 'stop' and r['passed'] in {'0', '1'}
        assert all(v['kind'] == r['kind'] and v['sample'] == r['sample'] for v in case.values())
        case[r['arm']] = r
    assert len(groups) == 168 and all(len(v) == 4 for v in groups.values())
    pilot = [c for c in groups.values() if c['plain-off']['sample'] == 'pilot']
    fresh = {k: c for k, c in groups.items() if c['plain-off']['sample'] == 'heldout'}
    assert len(pilot) == 48 and len(fresh) == 120
    assert sum(int(c['plain-low']['archived_inkling_low']) for c in pilot) == 19
    assert [sum(int(c[a]['passed']) for c in pilot) for a in arms] == [39, 21, 39, 43]
    for c in fresh.values():
        assert sorted(v['order'] for v in c.values()) == list('1234')
    for arm, expected, tokens in zip(arms, [105, 68, 108, 110], [391, 35024, 384, 40184]):
        data = [c[arm] for c in fresh.values()]
        s = summaries[arm]
        assert sum(int(x['passed']) for x in data) == s['correct'] == expected
        assert sum(int(x['output_tokens']) for x in data) == s['tokens'] == tokens
        assert round(statistics.median(float(x['seconds']) for x in data), 3) == s['seconds_median']
        for kind, field in [('human', 'human'), ('augmented', 'generated')]:
            part = [x for x in data if x['kind'] == kind]
            assert Counter(x['order'] for x in part) == {str(n): 15 for n in range(1, 5)}
            assert sum(int(x['passed']) for x in part) == s[field]
        print(arm, expected, 'of 120,', tokens, 'output tokens')
    pairs = {}
    for measure, s in summaries.items():
        if ' vs ' not in measure:
            continue
        after, before = measure.split(' vs ')
        changes = defaultdict(list)
        for name, c in fresh.items():
            delta = int(c[after]['passed']) - int(c[before]['passed'])
            changes[c[after]['kind']].append(delta)
            if delta and after.startswith('explicit') and before.startswith('plain'):
                pairs[name, after.split('-')[1]] = 'gain' if delta == 1 else 'loss'
        strata = [changes['human'], changes['augmented']]
        diff = sum(strata, [])
        assert [diff.count(n) for n in (1, -1, 0)] == [s['gains'], s['losses'], s['tied']]
        assert round(sum(diff)*100/120, 2) == s['delta_pp']
        randomizer = random.Random(1214)
        draws = sorted(sum(sum(randomizer.choices(part, k=60)) for part in strata)*100/120 for _ in range(10000))
        assert [round(draws[i], 2) for i in (249, 9749)] == s['ci95_pp']
    changed = rows('changed-grades.csv')
    assert {(r['id'], r['thinking']): r['switch'] for r in changed} == pairs
    reasons = Counter(r['comparison'] for r in changed if r['thinking'] == 'low' and r['switch'] == 'gain')
    assert sorted(reasons.values()) == [3, 5, 7, 29]
    assert sum(n for reason, n in reasons.items() if reason.startswith('same numeral')) == 41
    image = rows('image-pilot.csv')
    assert len(image) == 20 and all(r['outcome'] == 'correct' and r['finish'] == 'stop' for r in image)
    assert sorted(Counter(r['category'] for r in image).values()) == [4]*5
    assert round(statistics.median(float(r['seconds']) for r in image), 2) == .44


def check_artifacts():
    scenes = rows('scenes.csv')
    assert len(scenes) == 2
    for i, scene in enumerate(scenes):
        actions = [t for t in rows('turns.csv') if t['scene'] == scene['scene']]
        assert len(actions) == int(scene['turns'])
        assert sum(int(t['tokens']) for t in actions) == int(scene['tokens'])
        assert sum(int(t['reasoning_tokens']) for t in actions) == int(scene['reasoning_tokens'])
        assert round(float(scene['wall_seconds'])) == [2315, 2677][i]
        assert actions[-1]['finish'] == 'stop' and scene['submitted'] == '4'
        assert scene['browser_loaded'] == '1' and scene['clean_html'] == '0'
        assert int(scene['same_glb']) == 1-i
    checks = load('checks.json')
    assert checks['train']['same_glb'] and checks['train']['wrote_render'] and not checks['train']['wrote_viewer']
    assert checks['train']['supplemental_elapsed_s'] >= checks['train']['supplemental_timeout_s']
    assert round(checks['plane']['greatest_extent_ahead_m'], 2) == 27.18
    assert checks['plane']['missing_edit_argument'] == 60
    assert checks['graphics']['throughput']['labels'] == 14
    markers = checks['graphics']['throughput']['markers']
    assert len(markers) == 8 and max(m['pixel_error'] for m in markers) == .005
    gallery = ROOT.parents[2] / 'docs' / ROOT.parent.name / 'index.html'
    if gallery.is_file():
        data = re.findall(rb'<script type="application/octet-stream">([^<]+)</script>', gallery.read_bytes())
        assert len(data) == len(scenes)
        for blob, scene in zip(data, scenes):
            glb = base64.b64decode(blob, validate=True)
            assert len(glb) == int(scene['glb_bytes'])
            assert hashlib.sha256(glb).hexdigest() == scene['glb_sha256']
        print('Both gallery GLBs match the originals.')


def check_motion():
    s = load('motion-check.json')
    for mode, expected in s['modes'].items():
        samples = [r for r in rows('motion-mm.csv') if r['mode'] == mode]
        assert len(samples) == 481 and [int(r['sample']) for r in samples] == list(range(481))
        assert float(samples[-1]['seconds']) == 2
        peaks = {k: max(float(r[k]) for r in samples) for k in s['blender_peak_mm']}
        assert len(peaks) == 10
        for group, field, maximum in [('head', 'crossheads', 'max_crosshead_mm'), ('pin', 'wheel_pins', 'max_wheel_mm')]:
            errors = [v for k, v in peaks.items() if k.startswith('head') == (group == 'head')]
            assert sum(v <= s['limit_mm'] for v in errors) == expected[field]
            assert abs(max(errors) - expected[maximum]) < .0001
        if mode == 'as_exported':
            assert all(abs(v - s['blender_peak_mm'][k]) < 1 for k, v in peaks.items())
        print(mode, expected['wheel_pins'], '/ 8 crank pin checks,', expected['crossheads'], '/ 2 slider checks')


if __name__ == '__main__':
    check_charts()
    check_artifacts()
    check_motion()
    print('All checks passed.')
