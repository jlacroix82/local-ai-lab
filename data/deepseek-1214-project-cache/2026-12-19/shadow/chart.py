"""Recreate the shadow scorecard from the checked CSVs with librsvg."""
from pathlib import Path
import csv,json,html,ctypes as c
DIR=Path(__file__).parent
def get(f):return list(csv.DictReader((DIR/f).open()))
cpu=[r for r in get('cpu.csv') if r['waves']=='all']
paired={r['seconds']:r for r in get('paired.csv')}
gpu={int(r['rows']):r for r in get('gpu.csv')}
waves=get('waves.csv')[1:]
audit=json.loads((DIR/'audit.json').read_text())
host=json.loads((DIR/'serving.json').read_text())
W,H=1520,1040
ink='#122f3c';blue='#335e90';teal='#006a5e';muted='#466071';pale='#e9f3f1';paper='#fcfcf9';rule='#ccd9d6';amber='#984108'
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>DeepSeek with a shadow tokenizer</title><desc>Unchanged waiting time for eight warm Hermes jobs. The offline GPU patch acts only above 128 rows.</desc>']
def box(x,y,w,h,fill):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
def text(x,y,s,size=21,bold=False,color=ink,align='start'):
 svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-weight="{700 if bold else 400}" font-size="{size}" fill="{color}" text-anchor="{align}">{html.escape(s)}</text>')
def line(y):box(52,y,1416,1.3,rule)
box(0,0,W,H,paper);box(0,0,W,10,teal)
text(52,53,'LOCAL AI LAB    /    19 DEC 2026    /    SHADOW',19,True,teal)
text(1466,53,'DEEPSEEK V4.1 FLASH 1214    •    TP8',19,True,muted,'end')
text(50,116,'Eight coding jobs still took about nine seconds',48,True)
text(52,162,'The proposed tokenizer ran alongside Hermes. The original tokenizer served every request. All 96 timed jobs passed.',22,False,muted)
line(192)
text(52,236,'How long the developer waited',26,True)
text(800,236,'Time to finish all eight jobs',26,True)
text(52,271,'Median of six warm waves per condition',19,False,muted)
text(800,271,'Each dot compares one pair of waves. Each side won three.',19,False,muted)
for x,z in ((52,'From release'),(509,'Off'),(699,'Shadow')):
 text(x,321,z,19,True,muted,'start' if x==52 else 'end')
for i,(k,desc) in enumerate([('offer_first','First tool executed'),('offer_test','Tests passed¹'),('last_done','Last receipt returned')]):
 y=369+56*i
 if i%2==0:box(52,y-36,661,53,pale)
 text(62,y,desc,21,True)
 for x,mode,col in [(509,'off',blue),(699,'shadow',teal)]:
  text(x,y,f"{float(paired[k][mode]):.2f} s",24,True,col,'end')
text(52,539,'¹ Measured at the next request, after the tests finished.',18,False,muted)
x0=1126
for x,z,col in [(800,'Shadow faster',teal),(1466,'Off faster',blue)]:
 text(x,315,z,19,True,col,'start' if x==800 else 'end')
text(x0,315,'0',17,False,muted,'middle')
box(x0,324,1.8,188,muted)
for i in range(6):
 a,b=[float(next(r['last_done'] for r in waves if r['mode']==k and int(r['pair'])==i+1)) for k in ['A','B']]
 delta=1000*(b-a)
 x=x0+delta*.334
 y=338+i*32
 col=teal if delta<0 else blue
 box(min(x,x0),y-2.5,abs(x-x0),5,col)
 svg.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{col}"/>')
 text(x+(13 if delta>0 else -13),y+6,f'{delta:+.0f} ms',17,True,col,'start' if delta>0 else 'end')
 text(1464,y+6,f'Pair {i+1}',16,False,muted,'end')
text(800,539,'The median paired difference was 28 ms in favor of shadow.',18,False,muted)
line(570)
text(52,615,'CPU  /  Converting text to tokens',25,True)
text(800,615,'GPU  /  Scoring vocabulary candidates',25,True)
text(52,651,'Separate controller process · 56 sessions, four turns each',18,False,muted)
text(800,651,'Separate GB10 · synthetic inputs · 40 timing pairs per size',18,False,muted)
for x,s in [(52,'Per request'),(502,'Reference'),(700,'Candidate'),(800,'Input rows'),(1220,'Original'),(1462,'Patched')]:
 text(x,694,s,18,True,muted,'start' if x in [52,800] else 'end')
for i,v in enumerate(cpu):
 y=738+i*46
 text(52,y,['First turn','Follow-up'][i],21,True)
 for x,k,col in [(502,'stock_ms',blue),(700,'candidate_ms',amber if not i else teal)]:
  text(x,y,f"{float(v[k]):.1f} ms",22,True,col,'end')
for i,n in enumerate((40,160,640)):
 y=738+i*46
 text(800,y,f'{n}'+('  •  unchanged path' if n==40 else ''),20,True)
 for x,k,col in [(1220,'base_us',blue),(1462,'trial_us',muted if i==0 else teal)]:
  text(x,y,f"{float(gpu[n][k])/1000:.3f} ms",22,True,col,'end')
text(52,830,f"{audit['live_ids']:,} IDs matched the live server in 32 replays.",18,True,teal)
line(863)
text(52,905,'Eight ThinkStation PGX  •  patched vLLM 1107  •  FP8 / FP4  •  DSpark 5  •  switched RoCE  •  2 GHz CPU and GPU caps',20,True)
text(52,947,'Hermes at C8  /  ~68K input tokens per job  /  99.56% warm opening reuse  /  6 GiB KV per rank  /  8 GiB available floor',19,False,muted)
text(52,984,'The GPU patch changes 129–640 rows only. It ran in isolation. Neither candidate has a measured live serving speedup.',19,False,muted)
svg.append('</svg>')
data='\n'.join(svg).encode()
(DIR/'scorecard.svg').write_bytes(data)
rs=c.CDLL('librsvg-2.so.2');cr=c.CDLL('libcairo.so.2')
p=c.c_void_p
def fn(lib,name,rt,*args):
 f=getattr(lib,name);f.argtypes=list(args);f.restype=rt
 return f
sfc=fn(cr,'cairo_image_surface_create',p,c.c_int,c.c_int,c.c_int)(0,W,H)
ctx=fn(cr,'cairo_create',p,p)(sfc)
handle=fn(rs,'rsvg_handle_new_from_data',p,c.c_char_p,c.c_size_t,p)(data,len(data),None)
assert handle
assert fn(rs,'rsvg_handle_render_cairo',c.c_int,p,p)(handle,ctx)
assert fn(cr,'cairo_surface_write_to_png',c.c_int,p,c.c_char_p)(sfc,bytes(DIR/'scorecard.png'))==0
