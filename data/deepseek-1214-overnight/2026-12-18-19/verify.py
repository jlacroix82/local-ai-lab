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

def kept(group):
    return sum(int(v['hits'])>=64000 for v in group)

def summarize(label,group):
    print(label, 'jobs, cache hits >=64k, % cached, median first tool (s), strict passes',
          len(group), kept(group), round(100*total(group,'hits')/total(group,'opening'),3),
          round(med(group,'tool_s'),3),total(group,'strict'))

def overnight():
    waves=read('project-waves')
    data=read('project-jobs')
    assert len(data)==sum(int(v['n']) for v in waves)
    for wave in waves:
        jobs=[j for j in data if all(j[k]==wave[k] for k in ['layout','cohort','visit'])]
        assert len(jobs)==int(wave['n'])==total(jobs,'code')==total(jobs,'saves')
        for key in ['strict','opening','hits','out']:assert total(jobs,key)==int(wave[key])
        assert all((j['receipt']=='bare')==(j['strict']=='1') for j in jobs)
        assert kept(jobs)==int(wave['over64'])
        same(wave['pct'],100*total(jobs,'hits')/total(jobs,'opening'))
        assert float(wave['preempt'])==int(wave['preempt_between'])==0
        assert (wave['concurrent']=='1')==(float(wave['overlap_ms'] or 0)>0 and len(jobs)>1)
        if len(jobs)>1 and wave['concurrent']=='0':
            assert (wave['layout'],wave['cohort'],wave['visit'])==('turn','bridge','midnight')
            assert wave['all_done']==wave['first']==''
        else:
            for a,b in [('tool_s','first'),('ttft','ttft'),('feedback','test')]:same(med(jobs,a),wave[b])
        if wave['visit']=='prime':assert total(jobs,'hits')==0
    primary=[j for j in data if j['cohort'] in ('A','B')]
    assert all(j['simultaneous']=='1' for j in primary)
    for k,n in [('prime',32),('immediate',32),('midnight',16),('morning',32),('again',32)]:
        rows=[j for j in primary if j['visit']==k]
        assert len(rows)==n
        assert len(set((j['layout'],j['cohort'],j['slot']) for j in rows))==n
        if k=='midnight':assert all(j['cohort']=='A' for j in rows)
        summarize(k,rows)
    b=[j for j in data if j['cohort']=='bridge' and j['visit']=='midnight']
    assert kept(b)==len(b)==4 and total(b,'simultaneous')==2
    summarize('small date check',b)
    assert [total([j for j in primary if j['layout']==k],'strict') for k in ('turn','plugin')]==[55,72]
    assert all(j['receipt'] in ('record','bare') for j in primary)
    assert [kept([j for j in primary if j['visit']==k]) for k in ('prime','immediate','midnight','morning','again')]==[0,32,0,0,32]
    assert len(primary)==144 and total(primary,'code')==total(primary,'saves')==144

def rotation():
    waves=read('rotation-waves')
    data=read('rotation-jobs')
    assert len(waves)==29 and len(data)==232
    for wave in waves:
        jobs=[j for j in data if j['visit']==wave['visit']]
        assert len(jobs)==total(jobs,'code')==total(jobs,'saves')==8
        for key,col in [('strict','strict'),('opening','open'),('hits','hits'),('out','output')]:
            assert total(jobs,key)==int(wave[col])
        assert int(wave['preemptions'])==total(jobs,'preempt_between')==0
        assert float(wave['wall'])>=max(float(j['wall_s']) for j in jobs)
    select=lambda prefix:[j for j in data if j['visit'].startswith(prefix)]
    assert len(select('open'))==24 and len(select('other'))==128
    assert total(select('open')+select('other'),'hits')==0
    for prefix,n in [('often',24),('once',8),('last',24),('again',24)]:
        jobs=select(prefix)
        assert len(jobs)==n
        for arm in ['after32','after64','idle']:
            part=[j for j in jobs if j['arm']==arm]
            if not part:continue
            assert len(set(j['slot'] for j in part))==8
            summarize(prefix+' '+arm,part)
        if prefix in ['last','again']:
            assert len(set((r['arm'],r['slot']) for r in jobs))==24
            for slot in range(8):assert len(set(j['issue'] for j in jobs if int(j['slot'])==slot))==1
    assert total(data,'strict')==203
    assert [kept([j for j in select('last') if j['arm']==k]) for k in ('idle','after64','after32')]==[0,0,8]
    assert kept(select('again'))==kept(select('often'))==24 and kept(select('once'))==0
    assert total(select('other'),'opening')==8732416
    assert total([x for x in waves if x['visit'].startswith('often')],'uncached_input')==32559
    assert total([x for x in waves if x['visit'].startswith('once')],'uncached_input')==553571
    print('Rotation strict passes',total(data,'strict'),'of',len(data))

def service():
    checks=read('warm-service')
    assert len(checks)==14 and total(checks,'n')==total(checks,'once')==total(checks,'success')==112
    assert all(int(v['cached'])>=8*64000 and int(v['min_cached'])>=64000 for v in checks if v['stage']=='replay8')
    assert set(int(v['gateway_restarts_since_initial']) for v in checks)=={0,1}
    assert total(checks,'service_restarts')==0
    last=checks[-1]
    assert last['visit']=='close' and last['stage']=='replay8'
    print('Final replay % cached',round(100*int(last['cached'])/int(last['inputs']),3))
    ranks=read('resources')
    rails=read('rail-counters')
    service,=read('service-window')
    assert len(ranks)==8 and set(int(r['rank']) for r in ranks)==set(range(8))
    assert all(float(r['min_gib'])>=8 and float(r['peak_mhz'])<=2000 and
               float(r['peak_gpu'])<80 and float(r['peak_acpi'])<90 for r in ranks)
    assert total(ranks,'oom_kill')==total(ranks,'pswpout')==0
    assert len(rails)==16 and {(int(r['rank']),int(r['port'])) for r in rails}=={(i,k) for i in range(8) for k in (0,1)}
    assert all(min(int(r['port_xmit_data']),int(r['port_rcv_data']))>0 for r in rails)
    for k in ['req_cqe_error','resp_cqe_error','out_of_buffer']:assert total(rails,k)==0
    assert int(service['engine_restarts'])==int(service['preemptions'])==0 and int(service['engine_pool_tokens'])==6165971
    print('Trace samples, lowest GiB, GPU and board peaks, sequence events', total(ranks,'n'),
          min(float(v['min_gib']) for v in ranks),max(float(v['peak_gpu']) for v in ranks),
          max(float(v['peak_acpi']) for v in ranks),total(rails,'packet_seq_err'))
    print('Controller swap-out MiB',int(service['client_page_bytes'])*int(service['client_swap_out_pages'])/2**20)

def morning_start():
    groups=read('cold-priority')
    jobs=read('cold-priority-jobs')
    assert len(jobs)==8*len(groups)==64
    assert total(jobs,'hits')==0 and total(jobs,'code')==total(jobs,'saves')==total(jobs,'strict')==len(jobs)
    assert [r['variant'] for r in groups]==list('ABBABAAB')
    for w in groups:
        sub=[j for j in jobs if j['pair']==w['pair'] and j['variant']==w['variant']]
        assert int(w['overlap'])==(8 if w['variant']=='A' else 7)
        assert len(sub)==8 and total(sub,'explicit')==8 and total(sub,'strict')==int(w['strict'])
        assert sub[0]['slot']=='0'
        same(w['first'],sub[0]['offer_first'])
        same(w['tested'],sub[0]['offer_test'])
        same(w['finished'],sub[0]['offer_done'])
        same(w['bg_test'],med(sub[1:],'offer_test'))
        same(w['bg_last'],max(float(j['offer_done']) for j in sub[1:]))
        assert max(float(j['offer_done']) for j in sub)<=float(w['wall'])
        if w['variant']=='B':
            assert min(float(j['wait']) for j in sub[1:])>=float(w['first'])-.002
    for ix in range(0,len(groups),2):
        a,b=groups[ix:ix+2]
        assert a['pair']==b['pair']
        for i in range(8):
            u,v=jobs[ix*8+i],jobs[(ix+1)*8+i]
            assert all(u[k]==v[k] for k in ['issue','slot','opening','cohort'])
    for ix in range(4):
        a,b=sorted([w for w in groups if int(w['pair'])==ix],key=lambda w:w['variant'])
        assert float(a['tested'])>float(b['tested']) and float(a['wall'])<float(b['wall'])
    for typ in ('A','B'):
        v=[g for g in groups if g['variant']==typ]
        print('All cold',typ,'first, checked, group seconds',*[round(med(v,k),2) for k in ('first','tested','wall')],total(v,'strict'),'strict passes')

def inventory():
    builds=read('builds')
    spec=read('sources')
    topo=read('topology-dec18')
    watch=read('watch')
    window,=read('service-window')
    assert len(builds)==8 and total(builds,'restarts')==0
    assert sorted(Counter(x['image_id'] for x in builds).values())==[3,5]
    assert all(x['page_bytes']=='4096' and x['kernel']=='7.0.0-1024-nvidia' and x['driver']=='580.178.04' for x in builds)
    assert len(spec)==6 and spec[0]['tree']=='ed1bdb7a7684da33d403a055521ac0c4dd7ca670'
    assert len(topo)==16 and len(set(x['physical_port'] for x in topo))==8
    assert all(x['link_gbps']=='200' and x['mtu']=='9000' for x in topo)
    assert len(watch)==int(window['controller_samples'])
    for row in watch:
        assert int(row['cpu_cap_khz'])==2000000 and int(row['gpu_mhz'])<=2000
        assert int(row['preemptions'])==0 and min(float(row[k]) for k in ['lowest_serving_gib','free_gib'])>=8
    same(min(float(q['free_gib']) for q in watch),window['client_min_gib'])
    assert watch[-1]['swap_out_since_start']==window['client_swap_out_pages']
    assert watch[0]['est']==window['client_start_est'] and watch[-1]['est']==window['client_end_est']

if __name__=='__main__':
    assert __debug__
    retry()
    streams()
    admission()
    overnight()
    rotation()
    service()
    morning_start()
    inventory()
