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
def returning():
    data=rows('rotation-jobs')
    groups=rows('rotation-waves')
    start('Which projects were still warm after 128 jobs?',
          'Eight sessions per schedule on two codebases. The model stayed loaded. Each opening had 68,222 tokens.',
          'Returning to code',1004)
    xs=[67,526,734,939,1166]
    for x,s in zip(xs,['Between visits','Extra work','Still warm','First tool','Checked edit']):
        txt(x,235,s,23,ink,True)
    for x,s in zip(xs,['One overnight rotation','Jobs / seconds','At final return','Median wait','Median wait']):
        txt(x,265,s,19,slate)
    for i,(arm,title,extra) in enumerate([('idle','No intervening work',None),('after64','Work once, after 64 jobs','once'),('after32','Work every 32 jobs','often')]):
        items=[j for j in data if j['visit'].startswith('last') and j['arm']==arm]
        assert len(items)==8 and total(items,'opening')==8*68222
        earlier=[r for r in groups if extra and r['visit'].startswith(extra)]
        spent=sum(float(r['wall']) for r in earlier)
        warm=sum(int(j['hits'])>=64000 for j in items)
        y=287+i*97
        rect(54,y,1332,96,'#e1f1ea' if i==2 else ('#eff3f2' if i==0 else paper))
        txt(68,y+54,title,25,ink,i==2)
        txt(xs[1],y+54,f'{8*len(earlier)} / {spent:.1f} s',24,slate,True)
        txt(xs[2],y+43,f'{warm} of 8',26,teal if warm else slate,True)
        for n in range(8):rect(xs[2]+n*19,y+58,14,14,teal if n<warm else '#bdcccb',2)
        for x,key,color in zip(xs[3:],['tool_s','check_s'],[blue,teal]):
            v=med(items,key)
            txt(x,y+43,f'{v:.2f} s',26,color,True)
            bar(x,y+62,170,v,50,color)
    txt(54,627,'On the next turn, all 24 projects were warm again.',30,teal,True)
    txt(54,672,'The final return mixed all three schedules in groups of eight. Cold projects waited on one another.',22,slate)
    txt(54,706,'Both rows with zero hits needed the full prompt. Queue position can change the wait.',22,slate)
    rect(54,746,1332,116,'#edf2f3',7)
    txt(75,785,'Warm means at least 64,000 opening tokens reused. Extra work counts real eight-agent edits and group time.',20,ink)
    txt(75,818,'All 232 edits passed and saved once. Only 203 replies had the exact receipt. The bars use a 0–50 second scale.',20,ink)
    txt(75,847,'Eight seeded defects, repeated. This one traffic pattern cannot set a universal refresh interval.',18,slate)
    footer(898,'Hermes C8  •  Dec 2026')
    save('returning-projects')
def all_cold():
    data=rows('cold-priority')
    baseline=[v for v in data if v['variant']=='A']
    first=[v for v in data if v['variant']=='B']
    assert len(baseline)==len(first)==4 and total(data,'code')==total(data,'strict')==64
    start('A faster patch for the person waiting',
          'Eight cold projects. Same issues and instructions. The client decides when to start the other seven.',
          'Morning starts',1006)
    rect(54,215,642,133,'#e1f1ea',8)
    rect(715,215,671,133,'#f4e9de',8)
    for x,key,description,color in [(79,'tested','ONE DEVELOPER    /    PATCH PASSED TESTS',teal),(740,'wall','WHOLE GROUP    /    ALL EIGHT FINISHED',rust)]:
        txt(x,253,description,21,color,True)
        txt(x,317,f"{med(baseline,key):.2f} s  →  {med(first,key):.2f} s",43,ink,True)
    txt(54,402,'Time to a checked foreground patch, by pair',27,ink,True)
    for x,color,lab in [(864,blue,'Together'),(1104,teal,'First read ahead')]:
        rect(x,383,16,16,color,4);txt(x+25,399,lab,21,ink,True)
    left=235;span=1052
    for t in (0,20,40,60,80):
        x=left+t*span/80
        rect(x,458,2,272,'#d3dfdf')
        txt(x,446,str(t)+' s',18,slate,False,'middle')
    for i,(a,b) in enumerate(zip(baseline,first)):
        assert a['pair']==b['pair']
        y=489+i*67
        txt(72,y+8,'Pair '+str(i+1),24,ink,True)
        x1=left+float(b['tested'])*span/80
        x2=left+float(a['tested'])*span/80
        rect(x1,y-3,x2-x1,6,'#b0c9d2')
        for x,item,col,dx,side in [(x1,b,teal,-20,'end'),(x2,a,blue,20,'start')]:
            rect(x-10,y-10,20,20,col,10)
            txt(x+dx,y+8,f"{float(item['tested']):.2f} s",23,col,True,side)
    txt(54,778,'The first read helped in every pair. The group paid an extra 0.55 to 2.11 seconds.',26,ink,True)
    txt(54,823,'All 64 edits passed, saved once and returned the exact receipt. Each pair used the same eight seeded issues.',22,slate)
    txt(54,859,'Top row shows medians. Timing starts when all clients are ready and includes waiting in the queue.',21,slate)
    footer(899,'Hermes  •  64K projects  •  Dec 2026')
    save('first-read')

if __name__=='__main__':
    repair()
    admission()
    returning()
    all_cold()
