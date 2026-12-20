"""Render an offline measurement chart from checked CSVs, using local system fonts and librsvg."""
import html,csv,statistics as s,ctypes as c
from pathlib import Path
def rows(name):return list(csv.DictReader(open(name)))
def group(x,y):
 return [float(q[y]) for q in x]
h=rows('hermes.csv')
a=rows('concurrency.csv')
g=rows('projection.csv')
u=rows('tokenization.csv')
gold='#9e470e';blue='#345484';ink='#122e39';font='#496374';teal='#006e60';line='#cad6d4';light='#eef4f2';paper='#fbfcf9'
W,H=1460,1112
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>How a local model helped optimize DeepSeek inference</title><desc>Paired developer time and group completion. Matched outside comparison. Offline operation timings.</desc>']
def rect(x,y,w,h,color):
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
def txt(x,y,z,size=21,color=ink,bold=0,align='start'):
 svg.append(f'<text font-family="DejaVu Sans" x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{html.escape(str(z))}</text>')
def horizontal(y):rect(50,y,W-100,1,line)
rect(0,0,W,H,paper)
rect(0,0,W,10,teal)
txt(50,52,'LOCAL AI LAB    /    INFERENCE EXPERIMENT    /    19 DEC 2026',19,teal,1)
txt(1408,52,'BASELINE    •    DEEPSEEK V4.1 FLASH 1214',19,font,1,'end')
txt(49,116,'The developer finished sooner. The team waited longer.',43,ink,1)
txt(50,160,'DeepSeek proposed when to release eight coding jobs. All 128 timed jobs passed and saved once.',24,font)
horizontal(189)
txt(50,225,'LIVE    /    Median seconds from the same start signal',23,ink,1)
txt(1408,225,'4 pairs per trial   •   Lower is better',19,font,0,'end')
for i,(x,key,k) in enumerate([(50,'fg_checked','Foreground patch checked'),(762,'last_done','All eight jobs finished')]):
 txt(x,272,k,23,ink,1)
 for idx,(r,label) in enumerate(zip(h,['Together   A','2 + 3 + 3','Together   B','2 + 6   /   350 ms'])):
  y=302+idx*43+(12 if idx>=2 else 0)
  value=float(r[key])
  color=blue if idx%2==0 else teal if value<float(h[idx-1][key]) else gold
  txt(x,y+16,label,19,font,idx%2)
  rect(x+195,y,340,19,'#e5eceb')
  rect(x+195,y,340*value/11,19,color)
  txt(x+631,y+18,f'{value:.2f} s',21,color,1,'end')
txt(50,507,'A and B used different foreground roles. The first schedule cost the group 12%. The second split the wins 2–2.',21,font)
horizontal(533)
txt(50,573,'LIVE    /    Aggregate output, tok/s',23,ink,1)
txt(50,606,'128 tokens per request   •   Higher is better',18,font)
for x,y in zip([50,326,484,668],['Users','TP8','Pico Exact','Pico Speed']):txt(x,654,y,17,font,1,'end' if x>50 else 'start')
for idx,j in enumerate((1,16,64,128)):
 v=next(z for z in a if z['study']=='ladder' and int(z['concurrency'])==j)
 y=695+idx*43
 if idx%2==0:rect(50,y-29,630,41,light)
 txt(61,y,j,21,ink,1)
 for x,k in zip([326,484,668],['agg_tok_s','pico_tp4_exact_moe','pico_tp4_speed']):
  txt(x,y,f'{float(v[k]):,.1f}',22,teal if x==326 else ink,x==326,'end')
rect(717,558,1,292,line)
txt(760,573,'ISOLATED    /    Candidate operations',23,ink,1)
txt(760,606,'Separate GB10   •   Lower is better',18,font)
for x,z in zip([760,1210,1404],['Median time','Original','Proposed']):txt(x,654,z,17,font,1,'end' if x>760 else 'start')
v=next(z for z in g if z['requests']=='128')
for idx,(name,original,proposal) in enumerate([('GPU projection, 640 rows',float(v['baseline_us'])/1000,float(v['proposal_us'])/1000)]+[(nm,float(v['ref_ms']),float(v['candidate_ms'])) for op,nm in [('follow','CPU, follow-up'),('edit','CPU, late edit at 128K'),('middle','CPU, middle edit at 128K')] for v in u if v['trial']=='joint2' and v['phase']==op]):
 y=695+idx*43
 if idx%2==0:rect(759,y-29,651,41,light)
 txt(769,y,name,20,ink,0)
 txt(1210,y,f'{original:.2f} ms',20,blue,1,'end')
 txt(1402,y,f'{proposal:.2f} ms',20,teal if idx!=3 else font,1,'end')
txt(50,877,'Bonelli’s TP4 runs used different software and clocks.',18,font)
txt(760,877,'CPU times cover tokenization only. No changes deployed.',18,font)
horizontal(907)
txt(50,950,'8 ThinkStation PGX  /  TP8 switched RoCE  /  2 GHz CPU + GPU caps  /  6 GiB KV per rank  /  131,072 context',21,ink,1)
for i,t in enumerate(['Patched vLLM 1107 · FP8 / FP4 weights · adaptive DSpark 5 · thinking off · Hermes at ~69K warm input tokens per agent.',
                       'AVL code bursts · 3 local waves per level vs one reported Pico v2 Wave 4 value · TP4 uncapped · 128 output tokens each.',
                       'GPU times use 12 paired timing blocks. CPU uses 24 follow-ups and 3 edits per position. See the report for controls and limits.']):
 txt(50,992+i*36,t,18,font)
svg.append('</svg>')
data='\n'.join(svg).encode()
Path('scorecard.svg').write_bytes(data)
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
assert fn(cr,'cairo_surface_write_to_png',c.c_int,p,c.c_char_p)(sfc,b'scorecard.png')==0
