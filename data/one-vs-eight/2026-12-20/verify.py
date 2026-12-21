"""Offline audit of the exported counts, paired cases, timing and device controls."""
import csv
from pathlib import Path
from statistics import median
from math import isclose
from collections import Counter
import hashlib
root=Path(__file__).resolve().parent
if (root/'public').is_dir():root=root/'public'
def read(k):
 with (root/f'{k}.csv').open(encoding='utf-8') as f:
  rows=list(csv.DictReader(f))
 assert rows and all(None not in t for t in rows)
 return rows
def group(rows,**params):
 return [x for x in rows if all(x[k]==str(v) for k,v in params.items())]
def only(rows,**params):
 items=group(rows,**params)
 assert len(items)==1,params
 return items[0]
def total(rows,key):
 return sum(int(t[key]) for t in rows)
def near(x,y,d=0.00001):
 assert isclose(float(x),float(y),abs_tol=d,rel_tol=d),(x,y)
def ids(rows,cols):
 return [tuple(t[f] for f in cols) for t in rows]
def distinct(rows,*cols):
 v=ids(rows,cols)
 assert len(set(v))==len(rows),cols
def audit():
 models=['Qwen4','NemoChonk','DeepSeek']
 cases=read('quality-cases')
 q=read('quality')
 inventory=read('inventory')
 ledger=read('ledger')
 p=read('protocol')
 assert len(cases)==540 and len(ledger)==180 and len(p)==132
 distinct(cases,'model','phase','case')
 distinct(ledger,'model','phase','case')
 distinct(p,'model','lane','case')
 counts={'pilot':50,'format/pilot':50,'public':40,'extended-1900':10,'extended-3800':10,'extended-7460':10}
 for m in models:
  expected=dict(counts)
  if m=='Qwen4':expected['extended-4500']=10
  if m=='DeepSeek':expected.update({'reason/512':10,'reason/7460':10})
  assert Counter(row['phase'] for row in group(cases,model=m))==expected
  for k,n in [('protocol',20),('association',24)]:
   assert len(group(p,model=m,lane=k))==n
 for phase,n in counts.items():
  groups=[group(cases,model=m,phase=phase)for m in models]
  assert all(ids(v,['case','request_digest'])==ids(groups[0],['case','request_digest']) for v in groups)
 for row in q:
  a=group(cases,model=row['model'],phase=row['phase'])
  if row['category']!='all':a=group(a,category=row['category'])
  assert int(row['n'])==len(a)
  for k in ['correct','passed','output_tokens','missing_usage']:assert total(a,k)==int(row[k])
  near(median(float(z['elapsed_s'])for z in a),row['median_s'])
 for row in ledger:
  parent=only(cases,model=row['model'],phase=row['phase'],case=row['case'])
  assert parent['passed']==row['strict'] and parent['input_tokens']==row['actual_input_tokens']
  assert int(row['strict'])<=int(row['last_object'])<=int(row['verified_recalculation'])
  if row['verified_recalculation']=='1':assert row['bin_ok']==row['citations_ok']=='1'
 for m,answer in [('Qwen4',1),('NemoChonk',4),('DeepSeek',-13)]:
  x=only(ledger,model=m,phase='pilot',case='5-01')
  assert int(x['last_balance'])==answer and int(x['expected_balance'])==27-6-20 and x['citations_ok']=='1'
 for row in inventory:
  a=group(ledger,model=row['model'],phase=row['phase'])
  assert len(a)==10
  for k in ['strict','last_object','verified_recalculation']:assert total(a,k)==int(row[k])
  near(median(float(z['seconds'])for z in a),row['median_s'])
 for row in read('paired'):
  assert int(row['n'])==sum(int(row[k]) for k in ['both','gained','lost','neither'])
  assert int(row['before'])==int(row['both'])+int(row['lost'])
  assert int(row['after'])==int(row['both'])+int(row['gained'])
 req=read('speed-requests')
 waves=read('speed-waves')
 sp=read('speed')
 assert len(req)==288 and len(waves)==78
 distinct(req,'model','workload','clients','rep','replay','slot')
 for r in req:
  a=group(req,**{k:r[k] for k in ('workload','clients','rep','replay','slot')})
  assert len(a)==3 and len(set(x['prompt_digest'] for x in a))==1
  near((int(r['generated'])-1)/(float(r['elapsed_s'])-float(r['first_s'])),r['decode_tps'])
 for w in waves:
  a=group(req,**{k:w[k] for k in ('model','workload','clients','rep','replay')})
  assert len(a)==int(w['clients'])
  near(max(float(z['relative_start'])+float(z['elapsed_s']) for z in a),w['wall_s'],.0001)
  near(total(a,'generated')/float(w['wall_s']),w['aggregate_tps'])
  near(median(float(x['decode_tps'])for x in a),w['median_decode_tps'])
 for r in sp:
  a=group(waves,**{k:r[k] for k in ('model','workload','clients','replay')})
  for metric,key in [('median_first_s','median_ttft_s'),('median_decode_tps','decode_tps'),('aggregate_tps','wave_tps')]:
   near(median(float(v[metric]) for v in a),r[key])
 h=read('hermes')
 turns=read('hermes-turns')
 distinct(turns,'model','wave','case','turn')
 jobs=read('hermes-cases')
 groups=read('hermes-waves')
 assert len(h)==12 and len(jobs)==171 and len(groups)==24
 distinct(jobs,'model','wave','case')
 for j in jobs:
  a=group(jobs,pack=j['pack'],case=j['case'],role=j['role'])
  assert len({x['opening_digest'] for x in a})==1
  v=group(turns,model=j['model'],wave=j['wave'],case=j['case'])
  assert len(v)==int(j['calls'])
  assert sum(int(z['output_tokens']or 0)for z in v)==int(j['generated'])
  assert len([z for z in v if z['finish']=='length'])==int(j['length_stops'])
  assert int(j['saves'])<=1
  assert int(j['original_steps'])<=int(j['completed'])<=int(j['artifact'])
  if j['completed']=='1':
   assert j['receipt']==j['linked']==j['natural']==j['saves']=='1'
   if j['kind']=='code':assert j['tested']=='1'
  if j['original_steps']!=j['completed']:
   assert j['automatic_test']=='1' and j['actions']=='read_job save_result'
 for w in groups:
  a=group(jobs,model=w['model'],wave=w['wave'])
  assert len(a)==int(w['n']) and total(a,'completed')==int(w['completed'])
  near(total(a,'completed')*3600/float(w['seconds']),w['group_jobs_h'])
 for r in h:
  kw=dict(model=r['model'],pack=r['pack'],role='timed',arm=r['arm'])
  a=group(jobs,**kw)
  b=group(groups,**kw)
  assert len(a)==int(r['n']) and len(b)==int(r['waves'])
  assert total(a,'artifact')==int(r['artifacts']) and total(a,'generated')==int(r['generated'])
  for k in ['original_steps','completed']:assert total(a,k)==int(r[k])
  near(sum(float(t['seconds']) for t in b),r['seconds'])
  near(total(a,'completed')*3600/float(r['seconds']),r['jobs_h'])
  for key,metric,v in [('finished_s','median_pass_s',group(a,completed=1)),('first_tool_s','median_first_tool_s',a)]:
   numbers=[float(z[key])for z in v if z[key]]
   if numbers:near(median(numbers),r[metric])
   else:assert not r[metric]
 for i in range(8):
  v=group(jobs,model='NemoChonk',case=i,pack='repair',role='timed')
  assert len(v)==4 and len({r['artifact_digest']for r in v})==1 and all(r['artifact_digest'] and r['artifact']=='1' and r['actions']=='read_job save_result' for r in v)
 notices=read('notice-audit')
 assert len(notices)==3 and total(notices,'ids_arguments_and_result_match')==3 and total(notices,'agent_steps_otherwise_pass')==2
 diagnostic=read('admission-cases')
 split=read('admission')
 assert len(diagnostic)==32 and len(split)==4
 distinct(diagnostic,'trial','case')
 for r in split:
  block=group(diagnostic,trial=r['trial'])
  assert len(block)==8
  assert int(r['completed'])==total(block,'completed')
  assert int(r['queue_timeouts'])==total(block,'queue_timeout')
  near(3600*int(r['completed'])/float(r['seconds']),r['jobs_h'])
  for item in block:
   v=only(jobs,model='Qwen4',case=item['case'],wave='B1')
   assert v['opening_digest']==item['opening_digest']
   if item['completed']=='1':assert item['receipt']==item['automatic']==item['artifact']==item['linked']==item['tested']==item['natural']==item['saves']=='1'
   assert float(item['delayed_start_s'])>=0
 health=read('health')
 assert len(health)==9 and len(read('rails'))==16
 for r in health:
  assert float(r['peak_gpu_mhz'])<=2000 and float(r['cpu_cap_mhz'])==2000
  assert float(r['min_available_gib'])>=8 and float(r['peak_gpu_c'])<80 and float(r['peak_acpi_c'])<90
 print('Verified',len(cases),'quality cases,',len(p),'protocol checks,',len(req),'speed requests and',len(jobs),'Hermes attempts including gates and practice, plus',len(diagnostic),'admission attempts.')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Please run with assertions enabled')
 audit()
