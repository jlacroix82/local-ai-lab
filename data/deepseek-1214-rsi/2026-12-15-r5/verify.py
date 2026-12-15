"""Recompute the note's main claims from published per-attempt outcomes. Python 3, stdlib."""
from pathlib import Path
import csv, math, statistics
D=Path(__file__).resolve().parent
def table(name):
    with (D/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))
trials=table('attempts')
assert len(trials)==294 and sum(int(x['output']) for x in trials)==1715674
assert sum(x['passed']=='True' for x in trials)==107
assert sum(x['applied']=='True' for x in trials)==169
flags=[x for x in trials if x['prefix_error']]
assert len(flags)==24 and all(x['applied']=='False' for x in flags)
long=[x for x in trials if x['finish']=='length']
assert len(long)==13 and all(x['prefix_error'] and 0<float(x['flag_s'])<20 for x in long)
assert sum(int(x['output']) for x in long)==1668620
print('Fraction of generated repair tokens in the 13 longest replies',1668620/1715674)
runs={}
for x in table('scores'):
    r={int(v['chart_col']):v for v in trials if v['batch']==x['batch']}
    assert len(r)==int(x['n'])==19
    assert sum(t['passed']=='True' for t in r.values())==int(x['solved'])
    assert sum(t['applied']=='True' for t in r.values())==int(x['applied'])
    assert sum(int(t['output']) for t in r.values())==int(x['output'])
    assert float(x['checked'])>max(float(t['elapsed_s']) for t in r.values())
    runs[x['arm']]=r
for arm,expect in [('adaptive',4),('frozen',4),('language',5),('simple',5)]:
    assert sum(int(x['blind']) for x in table('decisions') if x['arm']==arm)==expect
for row in table('pairs'):
    a=runs[row['a']]
    b=runs[row['b']]
    assert all(a[k]['sympy_issue']==b[k]['sympy_issue'] for k in a)
    for side,left,right in [('wins',a,b),('losses',b,a)]:
        assert sum(left[k]['passed']=='True' and right[k]['passed']=='False' for k in a)==int(row[side])
    print(row['a'],row['b'],row['wins'],row['losses'])
a,b=runs['adaptive'],runs['frozen']
normal=[k for k in a if a[k]['finish']==b[k]['finish']=='stop']
assert len(normal)==17 and [sum(int(r[k]['output']) for k in normal) for r in (a,b)]==[4006,1582]
assert all(x['initial_choice']==x['repaired_choice'] for x in table('rollback'))
assert sum(x['initial_action']!=x['repaired_action'] for x in table('rollback'))==1
assert len(table('rollback'))==17
p=[sum(math.comb(w+l+1,i) for i in range(w+1))/2**(w+l+1)
   for n in (10,14,18,22) for w in range(n+1) for l in range(w+1,n-w+1)]
assert len(p)==308 and max(p)<.5
for t in table('synthetic'):
    assert (t['restore']=='True')==(t['rule']=='diagnostic' and int(t['previous_solved'])>int(t['active_solved']))
print('Counts and paired outcomes verified.')
