"""Offline review of paired synthetic Hermes measurements and device replays. No network."""
from pathlib import Path
import csv,json,statistics,itertools,math
med=statistics.median
def read(path):return list(csv.DictReader(path.open()))
def save(path,z):
 with path.open('w',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=list(z[0]))
  wr.writeheader();wr.writerows(z)
R=Path(__file__).resolve().parent
def interval(x):
 seq=sorted(med(s) for s in itertools.product(x,repeat=len(x)))
 return [seq[math.floor(len(seq)*.025)],seq[math.ceil(len(seq)*.975)-1]]
def analyze():
 waves=read(R/'waves.csv')
 cases=read(R/'jobs.csv')
 tokens=read(R/'tokens.csv')
 assert len(waves)==13 and waves[0]['visit']=='prime' and len(cases)==104 and len(tokens)==224
 assert sum(int(r['pair'])==0 for r in cases)==8
 keys=['ttft','offer_first','offer_test','offer_done','last_done']
 counter=[]
 for row in waves:
  cs=[v for v in cases if v['visit']==row['visit']]
  assert len(cs)==8 and sorted(int(x['slot']) for x in cs)==list(range(8))
  assert all(x['strict']==x['code']==x['saves']=='1' for x in cs)
  for key in keys:
   check=max(float(x['offer_done']) for x in cs) if key=='last_done' else med(float(x[key]) for x in cs)
   assert check==float(row[key])
  assert row['strict']==row['n']==row['opening_overlap']=='8'
  assert int(row['hits'])==sum(int(x['hits']) for x in cs)
  assert int(row['opening'])==sum(int(x['opening']) for x in cs)
  assert float(row['preempt'])==0 and sum(int(x['out']) for x in cs)==int(row['out'])
  if row['pair']=='0':assert int(row['hits'])==0
  else:assert int(row['over64'])==8
  t=[z for z in tokens if z['wave']==row['visit']]
  assert len(t)==(32 if row['mode']=='B' else 0)
 for i,seq in enumerate(['AB','BA','BA','AB','AB','BA'],1):
  assert ''.join(x['mode'] for x in waves if int(x['pair'])==i)==seq
 active=waves[1:]
 arms={k:[q for q in active if q['mode']==k] for k in ('A','B')}
 for key in keys:
  a,b=([float(q[key]) for q in t] for t in arms.values())
  d=[y-x for x,y in zip(a,b)]
  lo,hi=interval(d)
  counter.append(dict(seconds=key,off=med(a),shadow=med(b),paired_shadow_minus_off=med(d),lo=lo,hi=hi,shadow_faster=sum(t<0 for t in d),pairs=len(d)))
 save(R/'paired.csv',counter)
 hosts=[]
 for arm,rows in arms.items():
  elapsed=sum(float(r['last_done']) for r in rows)
  n=sum(int(r['strict']) for r in rows)
  hosts.append(dict(mode=arm,success=n,active_s=elapsed,active_jobs_h=n*3600/elapsed,output_tokens=sum(int(r['out']) for r in rows),opening_tokens=sum(int(r['opening']) for r in rows),cached=sum(int(r['hits']) for r in rows)))
 save(R/'throughput.csv',hosts)
 for x in tokens:
  assert x['same']=='True' and (int(x['reused'])>=64000)==(int(x['turn'])>1)
  assert x['status']=='match'
 cpu=[]
 for section,ss in [('prime',tokens[:32]),('warm',tokens[32:]),('all',tokens)]:
  for follow in (False,True):
   t=[z for z in ss if (int(z['turn'])>1)==follow]
   col=lambda k:[float(z[k]) for z in t]
   a,b=map(med,[col('stock_ms'),col('candidate_ms')])
   ca,cb=map(med,[col('stock_cpu_ms'),col('candidate_cpu_ms')])
   cpu.append(dict(waves=section,followup=int(follow),requests=len(t),id_checks=int(sum(col('count'))),matched=len(t),min_reused=int(min(col('reused'))),p50_reused=med(col('reused')),peak_entry=int(max(col('bytes'))),stock_ms=a,candidate_ms=b,stock_cpu_ms=ca,candidate_cpu_ms=cb,enqueue_us=med(col('enqueue_us')),started=int(sum(col('started_inflight'))),finished=int(sum(col('ended_inflight')))))
 save(R/'cpu.csv',cpu)
 print(counter,hosts,cpu[-2:])
def gpu():
 rows=read(R/'device.csv')
 summary=read(R/'device-checks.csv')
 out=[]
 for size in sorted(set(int(x['rows']) for x in rows)):
  q=[x for x in rows if int(x['rows'])==size]
  raw=[z for z in summary if int(z['rows'])==size]
  a,b=([float(z['mean_us']) for z in q if z['variant']==v] for v in ('base','trial'))
  assert len(a)==len(b)==20*len(raw)
  assert all(int(z['stages'])==(3 if 128<size<=640 and z['variant']=='trial' else 4) for z in q)
  assert [(z['seed'],z['rep']) for z in q if z['variant']=='base']==[(z['seed'],z['rep']) for z in q if z['variant']=='trial']
  d=[100*(x-y)/x for x,y in zip(a,b)]
  out.append(dict(rows=size,changed=int(128<size<=640),base_us=med(a),trial_us=med(b),median_paired_decrease_pct=med(d),wins=sum(x>0 for x in d),pairs=len(d),compared=sum(int(z['compared']) for z in raw)))
 save(R/'gpu.csv',out)
 print(out)
if __name__=='__main__':
 analyze()
 if (R/'device.csv').exists():gpu()
