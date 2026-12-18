"""Check the Local AI Lab cache study with Python 3.10+ and its standard library."""
import csv
from pathlib import Path
from statistics import median
from math import isclose
here = Path(__file__).resolve().parent
def read(file):
    with (here / (file + '.csv')).open(newline='') as f:
        return list(csv.DictReader(f))
def eq(a, b):
    assert isclose(float(a), float(b), abs_tol=1e-6), (a, b)
def filter_by(rows, **want):
    return [r for r in rows if all(r[k] == str(v) for k,v in want.items())]
def one(rows, **want):
    result, = filter_by(rows, **want)
    return result
def midpoint(rows, k):
    return median(float(r[k]) for r in rows)
def total(rows, k):
    return sum(int(r[k]) for r in rows)
def check_waves(totals, detail, field):
    groups, cases = read(totals), read(detail)
    assert len(groups) == len(set((q.get('kv_gib'), q['tag']) for q in groups))
    for r in groups:
        test = {'wave': r['tag']}
        if field:
            test['kv_gib'] = r['kv_gib']
        jobs = filter_by(cases, **test)
        n = len(jobs)
        assert len(set(x['case'] for x in jobs)) == n
        assert total(jobs, 'passed') == total(jobs, 'saves') == n == int(r['jobs']) == int(r['passed'])
        assert total(jobs, 'model_calls') == int(r['agent_calls']) == float(r['engine_completions'])
        assert float(r['preemptions']) == 0
        assert sum(int(x['first_cached']) >= 64000 for x in jobs) == int(r['first_turn_hit64k'])
        eq(midpoint(jobs, 'first_tool_s'), r['first_tool_s'])
        eq(midpoint([x for x in jobs if x['after_tests_s']], 'after_tests_s'), r['returned_checks_s'])
        eq(3600 * n / float(r['wall_s']), r['passes_per_timed_hour'])
        eq(100 * total(jobs, 'first_cached') / total(jobs, 'first_input'), r['first_turn_cached_pct'])
    assert total(groups, 'jobs') == len(cases)
    return groups, cases
assert __debug__
for kv, pool, hits in [(2,1755790,0), (4,3960763,16), (6,6165971,24)]:
    info = one(read('conditions'), kv=kv)
    assert int(info['pool_tokens']) == pool
    assert float(info['min_gib']) >= 8 and int(info['pswpout']) == int(info['oom_kills']) == 0
    jobs = filter_by(read('jobs'), kv=kv)
    assert len(jobs) == total(jobs,'saves') == total(jobs,'test_pass') == total(jobs,'passed') == 117
    assert sum(int(j['cached']) >= 64000 for j in jobs if j['wave'].startswith('return')) == hits
    waves = filter_by(read('waves'), kv=kv)
    for w in waves:
        a = filter_by(jobs, wave=w['wave'])
        assert len(a) == int(w['n']) == int(w['passed'])
        eq(midpoint(a, 'first_tool_s'), w['first_tool_s'])
    for group, stem in [('oldest','returnA'), ('middle','returnE'), ('recent','returnH'), ('cold','open'), ('immediate','warm')]:
        a = [j for j in jobs if j['wave'].startswith(stem)]
        g = one(read('summary'), kv=kv, group=group)
        eq(midpoint(a, 'first_tool_s'), g['median_first_s'])
        eq(100 * total(a, 'cached') / total(a,'first_input'), g['reused_pct'])
        eq(midpoint([w for w in waves if w['wave'].startswith(stem)], 'elapsed_s'), g['median_wave_s'])
    c8 = [w for w in waves if int(w['n']) == 8]
    assert total(c8,'passed') == 112
    timed = sum(float(w['elapsed_s']) for w in c8)
    elapsed = one(read('elapsed'), kv=kv)
    eq(timed, elapsed['eight_agent_mix_s'])
    eq(112*3600/timed, one(read('summary'),kv=kv,group='C8')['passed_per_timed_h'])
    eq(112*3600/float(elapsed['mix_including_overhead_s']), elapsed['mix_jobs_h'])
    print(kv, 'GiB', hits, 'old sessions hit of 24,', round(112*3600/timed, 1), 'jobs per timed hour')
sc, sj = check_waves('scaling', 'scaling-jobs', True)
rg, rj = check_waves('repositories', 'repositories-jobs', True)
sw, so = check_waves('soak-waves', 'soak-jobs', False)
issues = read('seeded-issues')
assert len(issues) == total(issues,'original_passes') == total(issues,'all_reject') == 8
assert total(issues,'upstream_rejects') == 7
for kv in (2,6):
    assert len(filter_by(sj, kv_gib=kv)) == 120
    assert len(filter_by(rj, kv_gib=kv)) == 56
    case = one(rg, kv_gib=kv, tag='changed')
    assert int(case['first_turn_hit64k']) == (0 if kv==2 else 8)
    print(kv, 'GiB, changed tool result, first tool, eight done',
          round(float(case['first_tool_s']), 2), round(float(case['wall_s']), 2))
    probes = filter_by(read('conversation'), kv_gib=kv)
    assert len(probes)==total(probes, 'correct')==66
    for i in range(3):
        for name, tokens in [('base',0), ('append',65536), ('tail',65536), ('early',0), ('cold',0)]:
            assert int(one(probes, wave=f'q{i}-{name}')['cached']) == tokens
        for phase in ('cold','warm'):
            q=filter_by(probes, wave=f'f{i}-{phase}')
            fg = one(q, role='short')
            bg = filter_by(q, role='background')
            assert len(bg)==7
            assert all(float(b['offset_s'])<float(fg['offset_s'])<float(b['offset_s'])+float(b['duration_s']) for b in bg)
    print('Warm scaling, seconds at 8, 16, 32', *[round(midpoint([r for r in sc if r['kv_gib']==str(kv) and r['tag'] in (f's{n}-0', f's{n}-1')],'wall_s'),2) for n in (8,16,32)])
s, = read('soak-summary')
s = {k:float(v) for k,v in s.items()}
answers = read('soak-answers')
assert s['elapsed_s'] >= 7200 and s['agents'] == len(so) == s['passes'] == s['saves']
assert len(sw) == s['agent_groups'] and total(so,'tool_results') == s['tool_events']
assert s['code'] == len(filter_by(so,task='code')) and s['state'] == len(filter_by(so,task='tool'))
assert len(answers)==s['short_answers']==total(answers,'correct')
assert total(so,'model_calls')+len(answers)==s['model_calls']
assert total(so,'native_output')+total(answers,'native_out') == s['native_output']
for key, origin in [('unchanged','none'), ('changed','date')]:
    part=filter_by(read('soak-returns'),opening_change=origin)
    assert len(part) == s[key] and sum(int(j['cached'])>=64000 for j in part)==s[key+'_hits']
    for job in part:
        record=one(so,wave=job['wave'],case=job['case'])
        assert record['first_cached']==job['cached'] and record['first_tool_s']==job['first_tool_s']
    print(key,len(part),'returns, median first tool',round(midpoint(part,'first_tool_s'),2))
for row in read('health'):
    chosen=filter_by(read('ranks'),phase=row['phase'],kv_gib=row['kv_gib'])
    assert len(chosen)==8 and total(chosen,'swapout')==total(chosen,'oom')==0
    eq(min(float(q['min_gib']) for q in chosen),row['min_gib'])
    assert float(row['min_gib'])>=8 and float(row['peak_gpu'])<80 and float(row['peak_acpi'])<90
    assert max(float(q['max_clock']) for q in chosen)<=2000
    links=filter_by(read('fabric'),phase=row['phase'],kv_gib=row['kv_gib'])
    assert len(links)==16 and all(int(q['port_xmit_data'])>0 and int(q['port_rcv_data'])>0 for q in links)
    assert total(links,'packet_seq_err')==int(row['seq'])
# Each foreground observation has a real answer. For the two overlapping probes
# in each group the seven checked workers are counted only once.
for kv in [2,6]:
    tests = filter_by(read('foreground'), kv_gib=kv)
    jobs = filter_by(read('foreground-jobs'), kv_gib=kv)
    assert len(tests) == 15 and len(jobs) == total(jobs, 'passed') == total(jobs,'saves') == 42
    assert all(0 < float(t['ttft_s']) <= float(t['visible_s']) for t in tests)
    print(kv, 'GiB alone',round(midpoint(filter_by(tests,cache='alone'),'visible_s'),3))
    for mode in ['cold','warm']:
        for rep in range(3):
            one(tests, rep=rep, cache='alone', phase='alone')
            group = filter_by(jobs,wave=mode+str(rep))
            assert len(group)==7 and total(group,'model_calls')==28
            assert all(int(x['first_cached'])==0 if mode=='cold' else int(x['first_cached'])>=64000 for x in group)
            for phase in ['opening','editing']:
                q = one(tests, cache=mode, phase=phase, rep=rep)
                assert int(q['active']) == 7 if phase=='opening' else int(q['active']) >= 4
                assert float(q['preempt'])==0 and float(q['replies'])==30 and int(q['passes'])==7
                eq(midpoint(group,'first_tool_s'),q['first_tool_s'])
        for phase in ['opening','editing']:
            samples = filter_by(tests, cache=mode,phase=phase)
            print(kv, 'GiB', mode, phase, round(midpoint(samples,'visible_s'),3))
    changes = filter_by(read('date'),kv_gib=kv)
    assert len(changes)==total(changes,'passed')==18 and all(x['finish']=='stop' for x in changes)
    for pos in ['early','late']:
        for rep in range(3):
            for stage in ('prime','repeat','updated'):
                item = one(changes,rep=rep,position=pos,stage=stage)
                hit = stage=='repeat' or (stage=='updated' and pos=='late')
                assert int(item['cached'])==(65280 if hit else 0)
        print(kv, 'GiB', pos, 'date change', round(midpoint(filter_by(changes,position=pos,stage='updated'),'visible_s'),3))
    for key in ['first','changed','replay']:
        trial = one(rg,kv_gib=kv,tag=key)
        assert int(trial['passed']) == 8
        assert int(trial['first_turn_hit64k'])==(8 if key=='replay' or (kv==6 and key=='changed') else 0)
    for item in issues:
        detail=filter_by(rj,case=item['case'],kv_gib=kv)
        assert len(detail)==7 and int(item['model_matches_original'])==14
        assert all(q['task']==item['function'] and q['first_input']=='67911' for q in detail)
boots=read('service')
assert {b['phase'] for b in boots}=={'switch','service-restart'} and len(boots)==2
for row in boots:
    for k,n in dict(kv_gib=6,ranks=8,protocol=20,tool_associations=24,tokenizer=5,primed=8,
                    alias_tasks=2,replay_passes=8,replay_saves=8,physical_reboot=0,verified_boot_config=1,
                    pool_tokens=6165971,rails=16,swapout=0).items():
        assert int(row[k])==n
    assert int(row['unauthenticated']) in [401,403] and int(row['min_reused'])>=64000
    assert float(row['min_gib'])>=8 and float(row['max_gpu'])<80 and float(row['max_board'])<90 and int(row['max_mhz'])<=2000
    assert 0 < float(row['api_s']) < float(row['hermes_ready_s'])
    eq(float(row['api_s'])+float(row['check_and_prime_s']),row['hermes_ready_s'])
    print(row['phase'],row['min_gib'],'GiB minimum available, eight warm jobs took',round(float(row['wall_s']),2),'seconds')
print('All checks passed on the published summaries and individual observations.')
