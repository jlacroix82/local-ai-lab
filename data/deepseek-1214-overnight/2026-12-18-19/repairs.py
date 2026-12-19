"""Recalculate paired outcomes and measured batch costs. Standard library only."""
import csv,random,statistics
from pathlib import Path
from collections import defaultdict,Counter
here=Path(__file__).resolve().parent
def read(name):
 with (here/(name+'.csv')).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def write(name,rows):
 with (here/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(rows)
def total(rows,key):return sum(int(r[key]) for r in rows)
def median(rows,key):return statistics.median(float(r[key]) for r in rows)
def cost(rows,key):return sum(float(r[key]) for r in rows)
def contrast(jobs,metric,high,low,level='issue',resamples=20000):
 # Keep all seed attempts for a sampled issue or repository together. Resample whole pairs.
 a={(r['issue'],r['sample']):r for r in jobs if r['arm']==high}
 b={(r['issue'],r['sample']):r for r in jobs if r['arm']==low}
 assert set(a)==set(b)
 groups=defaultdict(list)
 for k,r in a.items():
  groups[r[level]].append(int(r[metric])-int(b[k][metric]))
 data=[(sum(groups[k]),len(groups[k])) for k in sorted(groups)]
 rng=random.Random(121425)
 def resample():
  v=n=0
  for x,y in rng.choices(data,k=len(data)):v+=x;n+=y
  return 100*v/n
 z=sorted(resample() for _ in range(resamples))
 diffs=[s for g in groups.values() for s in g]
 return dict(higher_arm=high,baseline=low,metric=metric,cluster=level,clusters=len(groups),attempts=len(diffs),more=sum(x>0 for x in diffs),fewer=sum(x<0 for x in diffs),delta_pp=round(100*sum(diffs)/len(diffs),3),lo_pp=round(z[resamples//40-1],3),hi_pp=round(z[-resamples//40],3))
def make():
 jobs=read('r25-fresh-jobs');batches=read('r25-fresh-waves');gates=read('gates')
 rows=[];tests=[]
 for a in 'ABCDEF':
  js=[r for r in jobs if r['arm']==a]
  assert len(js)==len({(r['issue'],r['sample']) for r in js})==180
  assert all(r['retried']!=r['first'] and int(r['solved'])==int(r['first'])+int(r['recovered']) for r in js)
  review={'C':'C','D':'C','E':'E','F':'F'}.get(a)
  chosen=[r for r in batches if r['phase']=='first' or (r['arm']==a and r['phase']=='retry') or (r['phase']=='review' and r['arm']==review)]
  assert total(chosen,'calls')==len(js)+total(js,'retried')+total(js,'reviewed')
  tests_arm=[r for r in gates if r['arm']==a]
  assert total(tests_arm,'solved')==total(js,'recovered') and total(tests_arm,'regressed')==total(js,'bad_regression')
  per_run={f'pass{i}':total([r for r in js if r['sample']==str(i)],'solved') for i in range(3)}
  summary={k:total(js,k) for k in ['first','retried','reviewed','unparsed','solved','recovered','bad_regression','new_regression','reg_after_ungraded','unchanged']}
  seconds=cost(chosen,'seconds')
  rows.append(dict(arm=a,attempts=len(js),**per_run,**summary,regression_issues=len({r['issue'] for r in js if int(r['bad_regression'])}),valid_retry=sum(int(r['retried']) and int(r['valid']) for r in js),example_pass=total(tests_arm,'single'),all_targets=total(tests_arm,'all_targets'),calls=total(chosen,'calls'),input_tokens=total(chosen,'inputs'),output_tokens=total(chosen,'out'),output_guarded=total(chosen,'cancel_out'),seconds=round(seconds,2),passing_per_charged_hour=round(summary['solved']*3600/seconds,2)))
 for a,b in ['DA','BA','CB','DC','ED','DF','DB','CF']:
  for field in ('solved','bad_regression'):
   for cluster in ('issue','repo'):tests.append(contrast(jobs,field,a,b,cluster))
 return rows,tests
if __name__=='__main__':
 rows,tests=make()
 write('retry-summary',rows);write('paired',tests)
 for r in rows:print(r['arm'],r['solved'],r['bad_regression'],r['output_tokens'],r['seconds'],r['passing_per_charged_hour'])
 for r in tests:
  if r['cluster']=='issue' and r['higher_arm']=='D':print('difference',r['higher_arm'],r['baseline'],r['metric'],r['more'],r['fewer'],r['delta_pp'],r['lo_pp'],r['hi_pp'])
