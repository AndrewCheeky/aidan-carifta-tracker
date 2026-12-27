#!/usr/bin/env python3
"""Give the Dean Martin Memorial competitor rows their real race days.

The PDF was printed on 2 Nov, and the first import used that print date for every row. The raw Hy-Tek (CL2) export
has the true day (30 Oct - 1 Nov) per swim. A row is matched on name + event + time (then surname + event + time for
spelling variants). Rows with no match in the export keep the whole meet range, which the ladders ignore, so nothing is guessed.
"""
import csv,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import extract_christmas_open_results as x
import cl2_christmas_open as c
CL2=x.ROOT/'sources/asaj/2026/cl2/2026 Dean Martin Memorial.cl2'
PDF='asaj-pdfs/2026 Dean Martin results.pdf'
MEET='2026 Dean Martin Memorial Swim Meet'
def main():
    exact={};loose={}
    for s in c.parse(CL2):
        for k in ('prelim','final'):
            if s.get(k):
                exact.setdefault((s['name'],s['event'],s[k]),set()).add(s['date'])
                loose.setdefault((s['name'].split(',')[0].lower(),s['event'],s[k]),set()).add(s['date'])
    fields=next(csv.reader(x.COMP.open(newline='')))
    rows=list(csv.DictReader(x.COMP.open(newline='')))
    ok=rng=0
    for r in rows:
        if r['source_pdf']!=PDF:continue
        d=exact.get((r['swimmer'],r['event'],r['time'])) or loose.get((r['swimmer'].split(',')[0].lower(),r['event'],r['time']))
        r['meet_name']=MEET
        if d and len(d)==1:
            r['meet_start']=r['meet_end']=next(iter(d));r['date_precision']='exact';ok+=1
        else:
            r['meet_start'],r['meet_end'],r['date_precision']='2026-10-30','2026-11-01','meet_range';rng+=1
    with x.COMP.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    print('exact',ok,'kept as range',rng)
    hfields=next(csv.reader(x.HIST.open(newline='')))
    hist=list(csv.DictReader(x.HIST.open(newline='')))
    n=0
    for r in hist:
        if r['source_pdf']!=PDF:continue
        d=exact.get(('Seaton, Aidan',r['event'],r['time']))
        if d and len(d)==1:
            day=next(iter(d));r['race_date']=r['source_date']=r['meet_dates']=day;r['date_precision']='exact';n+=1
    with x.HIST.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=hfields);w.writeheader();w.writerows(hist)
    print('Aidan rows dated exactly',n)
if __name__=='__main__':main()
