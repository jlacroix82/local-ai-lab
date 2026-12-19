"""Run with Python 3.10+, CairoSVG and DejaVu Sans to render the Lab Note charts."""
from pathlib import Path
from html import escape
from statistics import median
import sys
import csv
import cairosvg

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else here/'charts'
out.mkdir(parents=True,exist_ok=True)
ink='#122f43'
slate='#405d71'
pale='#e0e9e7'
blue='#295e92'
teal='#006b59'
rust='#a54021'
paper='#fbfaf6'
W=1440
def rows(name):
    with (here/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def med(z,k):return median(float(r[k]) for r in z)
def total(z,k):return sum(int(r[k]) for r in z)
def rect(x,y,w,h,color=ink,r=0):
    nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
def txt(x,y,s,sz=24,col=ink,bold=False,anchor='start'):
    nodes.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{700 if bold else 400}" fill="{col}" text-anchor="{anchor}">{escape(str(s))}</text>')
def bar(x,y,w,n,top,color):
    assert 0<=n<=top
    rect(x,y,w,10,pale,3)
    if n:rect(x,y,w*n/top,10,color,3)
def start(title,sub,tag,height=930):
    global nodes
    nodes=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" font-family="DejaVu Sans">']
    rect(0,0,W,height,paper);rect(0,0,W,9,teal)
    txt(54,54,'LOCAL AI LAB    /    18     •     '+tag.upper(),19,teal,True)
    txt(1386,54,'DEEPSEEK V4.1 FLASH 1214    /    TP8',19,ink,True,'end')
    txt(52,121,title,46,ink,True);txt(54,163,sub,24,slate)
    rect(54,189,1332,2,'#9baead')
def footer(top,last):
    rect(54,top,1332,2,'#bdcccb')
    txt(54,top+36,'8 × ThinkStation PGX  •  GB10  •  2 GHz CPU / GPU caps  •  6 GiB KV per node  •  FP8 weights with FP4 experts',20,slate)
    txt(54,top+68,'Patched vLLM V1 0.29.1rc1.dev187+gaf1c01499  •  DSpark 5  •  Thinking off  •  '+last,20,slate)
def save(name):
    s=''.join(nodes)+'</svg>'
    cairosvg.svg2png(bytestring=s.encode(),write_to=str(out/(name+'.png')),scale=1.35)
def repair():
    data={v['arm']:v for v in rows('retry-summary')}
    start('More repairs passed, and more broke existing tests',
          '60 Python issues × 3 attempts. All strategies shared the same 38 first-pass solves and 142 misses.',
          'Repository repairs',974)
    labels=['Retry strategy','Total solved','Recovered','Broke checks','No change']
    xs=[68,524,760,982,1214]
    for x,s in zip(xs,labels):txt(x,233,s,22,ink,True)
    for x,s in zip(xs,['One retry per miss','of 180 attempts','of 142 misses','of 142 misses','of 142 misses']):txt(x,263,s,18,slate)
    names=['Failure notice only','+ Executed example','+ Independent review','+ Learned instructions','+ Review loop check','Fixed strategy']
    for i,(arm,name) in enumerate(zip('ABCDEF',names)):
        d=data[arm];y=281+75*i
        rect(54,y,1332,74,'#e3f1eb' if arm=='D' else ('#ecf1f4' if arm=='F' else ('#f0f3f0' if i%2==0 else paper)))
        txt(70,y+43,arm,21,slate,True);txt(114,y+44,name,25,ink,arm in 'DF')
        for x,k,col,top in zip(xs[1:],['solved','recovered','bad_regression','unchanged'],[blue,teal,rust,slate],[180,142,142,142]):
            v=int(d[k]);txt(x,y+38,v,29,col,True);bar(x,y+51,151,v,top,col)
    d,f=data['D'],data['F']
    txt(54,775,'Learned versus fixed    /    19 wins, 8 losses, 153 ties',27,ink,True)
    txt(54,811,'The gap was +6.1 percentage points. The paired 95% interval ran from −1.1 to +13.9 points.',23,slate)
    txt(54,843,'A broken check passed on the clean repository. Invalid edits stay unsolved. The loop check never fired.',22,slate)
    footer(873,'Selected tests  •  Dec 2026')
    save('one-retry')
def admission():
    data=rows('admission')
    start('How much priority should one developer get?',
          'Eight agents start together. One has a warm project. The client chooses when to send the other seven.',
          'Shared coding',979)
    xs=[68,568,840,1110]
    for x,t in zip(xs,['When the seven start','First tool','Patch checked','All eight done']):txt(x,232,t,24,ink,True)
    for x,t in zip(xs,['Median seconds from the common release','One developer','One developer','Whole group']):txt(x,262,t,18,slate)
    modes=['together','read','finish']
    for i,label in enumerate(['seven-cold','all-warm']):
        y=288+i*260
        rect(54,y,1332,40,'#e2edea')
        txt(69,y+28,'SEVEN COLD PROJECTS' if i==0 else 'SEVEN WARM PROJECTS',19,teal,True)
        for n,(key,t) in enumerate(zip(modes,['Send everyone together','Wait for the first read','Wait for the first job to finish'])):
            sub=[r for r in data if r['scene']==label and r['policy']==key]
            assert len(sub)==3 and total(sub,'patches')==24
            yp=y+42+64*n
            if n%2==0:rect(54,yp,1332,64,'#f1f4f2')
            txt(68,yp+39,t,23,ink,n==1)
            for x,field,cap,c in zip(xs[1:],['first','tested','wall'],[5,12,70 if not i else 14],[blue,teal,rust]):
                v=med(sub,field)
                txt(x,yp+33,f'{v:.2f} s',26,c,True);bar(x,yp+45,204,v,cap,c)
    txt(54,818,'144/144 edits passed and saved once. Only 102/144 final messages used the required format.',23,ink,True)
    txt(54,851,'Three waves per row. Times include the queue. Bars start at zero and use a separate scale per metric and section.',19,slate)
    footer(877,'64K projects  •  Dec 2026')
    save('shared-coding')
if __name__=='__main__':
    repair()
    admission()
