"""Offline checks of the reported aggregates. Standard library, no model or network."""
from collections import Counter, defaultdict
from math import isclose
from statistics import median
import csv
from repairs import here,read,make,total,median as med

def same(x,y):
    assert isclose(float(x),float(y),rel_tol=1e-8,abs_tol=1e-6),(x,y)

def compare(name,records):
    saved=read(name)
    assert len(saved)==len(records)
    for row,z in zip(saved,records):
        assert set(row)==set(z)
        for k,v in z.items():
            if isinstance(v,float):same(row[k],v)
            else:assert row[k]==str(v),(k,row[k],v)

def retry():
    assert total(read('screen'),'count')==338
    tests=read('issues')
    assert len(tests)==len(set(x['instance'] for x in tests))==63
    assert len(set(x['repo'] for x in tests if x['panel']=='cases'))==27
    jobs=read('r25-fresh-jobs')
    assert len(jobs)==1080
    assert {v['issue'] for v in jobs}=={t['issue'] for t in tests if t['panel']=='cases'}
    attempts=defaultdict(list)
    for v in jobs:attempts[v['issue'],v['sample']].append(v)
    assert len(attempts)==180
    for vs in attempts.values():
        assert set(z['arm'] for z in vs)==set('ABCDEF') and len(set(v['first'] for v in vs))==1
    calls=read('r25-fresh-calls')
    waves=read('r25-fresh-waves')
    assert len(calls)==total(waves,'calls')==1458
    assert Counter(r['ended'] for r in calls)==dict(stop=1396,halt=61,deadline=1)
    assert total(calls,'detected')==0
    assert total(waves,'out')==total(waves,'native_complete')+total(waves,'cancel_out')==316332
    assert sum(int(x['out'] or 0) for x in calls)==total(waves,'native_complete')
    for wave in waves:
        x=[r for r in calls if all(wave[k]==r[k] for k in ('group','phase','arm'))]
        assert len(x)==int(wave['calls'])
        assert sum(int(v['out'] or 0) for v in x)==int(wave['native_complete'])
    rows,intervals=make()
    compare('retry-summary',rows);compare('paired',intervals)
    assert [r['solved'] for r in rows]==[45,65,74,81,74,70]
    assert [r['bad_regression'] for r in rows]==[15,19,30,35,32,19]
    assert rows[3]['example_pass']==65 and rows[3]['all_targets']==50
    assert all(r['recovered']==r['solved']-38 for r in rows)
    pr=read('pairs')
    assert len(pr)==142 and total(pr,'halted')==0 and total(pr,'same_review')==52 and total(pr,'same_retry_input')==64
    pre=read('preservation')
    for arm,expected in [('replay',[121,43,35,31]),('preserve',[125,46,34,31])]:
        z=[v for v in pre if v['arm']==arm]
        assert len(z)==142 and [total(z,k) for k in ('valid','solved','regressed','other_regressed')]==expected
    assert len(read('copy-scan'))==710 and total(read('copy-scan'),'signal')==1
    for typ,expected in [('normal',[11,0,2]),('guard',[10,2,0])]:
        a=[r for r in read('copy-live') if r['policy']==typ]
        q=[r for r in read('copy-live-calls') if r['policy']==typ]
        assert len(a)==3 and len(q)==24 and [total(a,k) for k in ('passes','repeated','timeouts')]==expected
        assert expected==[total(q,'solved'),sum(r['signal']=='copy-cycle' for r in q),sum(r['end']=='deadline' for r in q)]
    print('Verified paired retries, grouped intervals, regression checks and loop diagnostics.')

def admission():
    waves=read('admission')
    jobs=read('admission-jobs')
    assert len(jobs)==265 and len(waves)==30
    for v in waves:
        js=[x for x in jobs if x['scene']==v['scene'] and x['visit']==v['wave']]
        assert len(js)==8 and all(j['part']=='primary' for j in js)
        assert total(js,'strict')==int(v['strict']) and total(js,'code')==total(js,'saves')==8
        assert int(js[0]['hits'])>=64000
        assert all(int(k['hits'])==0 if v['scene']=='seven-cold' else int(k['hits'])>=64000 for k in js[1:])
        same(js[0]['offer_first'],v['first']);same(js[0]['offer_done'],v['done'])
        same(js[0]['offer_test'],v['tested']);same(v['bg_last'],max(float(k['offer_done']) for k in js[1:]))
        same(med(js[1:],'offer_done'),v['bg_median'])
        assert max(float(k['offer_done']) for k in js)<=float(v['wall'])
    for scene in ['seven-cold','all-warm']:
        for policy in ['together','read','finish']:
            v=[r for r in waves if r['scene']==scene and r['policy']==policy]
            assert len(v)==3 and total(v,'strict')==17
            print(scene,policy,'first, checked, group seconds',*[round(med(v,k),2) for k in ('first','tested','wall')])
    for scene,expected in [('other-home',[24,24]),('same-home',[17,24])]:
        assert [total([r for r in waves if r['scene']==scene and int(r['explicit'])==k],'strict') for k in [0,1]]==expected
    for warm in ['0','1']:
        z=[r for r in read('receipts-replay') if r['replay']==warm]
        assert len(z)==64 and total(z,'tool_call')==0
        assert [total([r for r in z if int(r['explicit'])==k],'passed') for k in [0,1]]==[25,32]
    x=read('transfer');d=read('transfer-jobs')
    pairs={}
    for a,goal in [('A',27),('B',32)]:
        groups=sorted([r for r in x if r['variant']==a],key=lambda r:r['pair'])
        assert len(groups)==4 and total(groups,'strict')==goal and total(groups,'patched')==total(groups,'saved')==32
        pairs[a]=groups
        for v in groups:
            js=[r for r in d if r['pair']==v['pair'] and r['variant']==a]
            assert len(js)==8 and total(js,'strict')==int(v['strict']) and total(js,'code')==total(js,'saves')==8
            assert int(js[0]['hits'])>=64000 and total(js[1:],'hits')==0
            same(js[0]['offer_first'],v['first']);same(js[0]['offer_test'],v['tested']);same(js[0]['offer_done'],v['finished'])
        print('Transfer',a,'first, checked, group seconds',*[round(med(groups,k),2) for k in ('first','tested','wall')])
    costs=[float(b['wall'])-float(a['wall']) for a,b in zip(pairs['A'],pairs['B'])]
    gains=[float(a['tested'])-float(b['tested']) for a,b in zip(pairs['A'],pairs['B'])]
    assert min(gains)>4 and min(costs)>0 and round(median(costs),2)==0.94

def streams():
    d=read('dispatch');z=read('dispatch-calls')
    assert len(d)==16 and len(z)==80 and len(set(r['policy'] for r in d))==4
    assert len(set(r['content_sha'] for r in z if r['slot']=='0'))==1
    assert sum(r['ack_ok']=='True' for r in z)==64
    for r in d:
        g=[x for x in z if x['label']==r['id']]
        assert len(g)==5 and [int(v['n']) for v in g]==[25,32781,32781,32781,14]
        assert all(v['finish']=='stop' and int(v['cache'])==0 for v in g)
        assert int(g[0]['out'])==1907 and int(r['matching'])==1 and int(r['preemptions'])==0
        same(r['code_tps'],1906/(float(g[0]['last'])-float(g[0]['first'])))
        same(r['short_s'],g[4]['offered_ttft']);same(r['code_s'],g[0]['secs'])
        same(r['background_max_s'],max(float(v['offered_done']) for v in g[1:4]))
        same(r['wall'],max(float(v['sent'])+float(v['secs']) for v in g))
    for row in read('code-check'):assert row['passes']=='1' and row['body']==z[0]['content_sha']
    for p in sorted(set(r['policy'] for r in d)):
        sub=[r for r in d if r['policy']==p]
        assert len(sub)==4
        print('Streaming',p,'median worst pause, ms',round(med(sub,'max_gap_ms')))

if __name__=='__main__':
    assert __debug__
    retry()
    streams()
    admission()
