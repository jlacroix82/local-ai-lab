"""Replay the last complete JSON object and optionally check its references and recompute balance."""
import json,re,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'pilot'))
from quality_cases import unpack,canonical
def choose(text):
    found=[]
    for block in re.findall(r'\{[^{}]*\}',text):
        try: obj=unpack(block)
        except (ValueError, RecursionError): continue
        if isinstance(obj,dict): found.append(obj)
    return (found[-1] if found else None),len(found)
def recompute(prompt,obj):
    if type(obj) is not dict or set(obj)!={'bin','sources','balance'} or type(obj['balance']) is not int:
        return None
    refs=obj['sources']
    if type(refs) is not list or len(refs)!=3 or any(type(k) is not str or not re.fullmatch('D[0-9]{6}',k) for k in refs) or len(set(refs))!=3:
        return None
    lines=prompt.splitlines()
    requested=re.match(r'For request (R[0-9]+),',lines[-1])
    if requested is None:return None
    rows={}
    for line in lines[1:-1]:
        name,sep,contents=line.partition(' | ')
        if not sep or name in rows: return None
        rows[name]=contents
    if not all(k in rows for k in refs):return None
    req,assignment,count=[rows[k] for k in refs]
    r=re.fullmatch(r'request (R[0-9]+) uses item (I[0-9]+) quantity ([0-9]+)',req)
    a=re.fullmatch(r'item (I[0-9]+) revision ([0-9]+) assigned to bin (B[0-9]+)',assignment)
    b=re.fullmatch(r'bin (B[0-9]+) counted ([0-9]+) units, ([0-9]+) held',count)
    if not (r and a and b and requested[1]==r[1] and r[2]==a[1] and a[3]==b[1]==obj['bin']):return None
    for content in rows.values():
        if content.startswith('item '+r[2]+' revision ') and int(content.split()[3])>int(a[2]):return None
    return dict(bin=obj['bin'],sources=refs,balance=int(b[2])-int(b[3])-int(r[3]))
def replay(prompt,text):
    choice,n=choose(text)
    start=time.monotonic()
    checked=recompute(prompt,choice)
    return choice,n,checked,time.monotonic()-start
