#!/usr/bin/env python3
"""Read the raw Hy-Tek CL2 export of the 2026 ASAJ Christmas Open.

Used to (1) cross-check every row taken from the official results PDF and
(2) write Aidan's exact swim dates and splits. Usage: cl2_christmas_open.py FILE.cl2
"""
import csv,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
STROKE={'1':'Free','2':'Back','3':'Breast','4':'Fly','5':'IM'}
HEAD=re.compile(r'(\d{8})([ \d]{2})([MF])([MFX])')
TIME=re.compile(r'(?:\d+:)?\d{1,2}\.\d{2}')
def t(s):
    s=s.strip().rstrip('LSY').strip()
    return s if TIME.fullmatch(s) else None
def parse(path):
    swims=[];last=None
    for line in Path(path).read_text().splitlines():
        if line.startswith('D0'):
            last=None
            m=HEAD.search(line,50)
            if not m or m.group(4) not in 'MF':continue
            q=m.end();dist=int(line[q:q+4]);stroke=line[q+4];ev=line[q+5:q+9].strip();d=line[q+13:q+21]
            if stroke not in STROKE or not d.isdigit():continue
            f=[line[q+21+i*9:q+30+i*9] for i in range(4)]
            seed,prelim,_,final=(t(x) for x in f)
            last=dict(name=line[11:39].strip(),age=m.group(2).strip(),gender='Boys' if m.group(4)=='M' else 'Girls',event=f"{dist} {'IM' if stroke=='5' else STROKE[stroke]}",event_no=ev,date=f"{d[4:]}-{d[:2]}-{d[2:4]}",seed=seed,prelim=prelim,final=final,splits={})
            swims.append(last)
        elif line.startswith('G0') and last:
            tok=line[11:].split()
            rnd=next((x for x in tok if x in ('P','F')),'F')
            last['splits'][rnd]=[x for x in tok if TIME.fullmatch(x)]
        elif not line.startswith(('G0','D3')):last=None
    return swims
def write(path):
    """Write the two small derived files the tracker commits (the raw export is not kept)."""
    out=ROOT/'data/christmas_open_results'
    swims=parse(path)
    dates={}
    for s in swims:
        n=int(re.match(r'\d+',s['event_no']).group())
        if dates.setdefault(n,s['date'])!=s['date']:raise ValueError(f'Event {n} has more than one swim date')
    with (out/'event_dates.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['event_no','swim_date']);w.writerows(sorted(dates.items()))
    rows=[]
    for s in swims:
        if s['name']!='Seaton, Aidan':continue
        for rnd,key in (('Preliminaries','prelim'),('Finals','final')):
            if s[key]:rows.append(dict(event=s['event'],round=rnd,swim_date=s['date'],time=s[key],seed=s['seed'],splits=' | '.join(s['splits'].get('P' if rnd=='Preliminaries' else 'F',[]))))
    rows.sort(key=lambda r:(r['swim_date'],r['event'],r['round']))
    with (out/'aidan_swims.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['event','round','swim_date','time','seed','splits']);w.writeheader();w.writerows(rows)
    return len(dates),len(rows)
if __name__=='__main__':
    print(write(sys.argv[1]))
