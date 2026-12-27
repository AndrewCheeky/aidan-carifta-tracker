#!/usr/bin/env python3
"""Load ASAJ meets whose official PDFs list every heat as "Mixed" (the 2026 Development Meet 2 and BB Distance meet).

The PDFs give no gender, so each swimmer's sex and each event's race day come from the raw Hy-Tek (CL2)
export kept beside the PDFs. Swimmers who cannot be matched to the export are left out, never guessed.
Re-running replaces only these PDFs' rows.
"""
import csv,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import extract_christmas_open_results as x
import cl2_christmas_open as c
ROOT=x.ROOT
CL2=ROOT/'sources/asaj/2026/cl2'
MEETS=[('2026 ASAJ Development Meet 2 - results.pdf','2026 ASAJ Development Meet 2.cl2','2026 ASAJ Development Meet# 2'),
       ('2026 ASAJ Distance Meet results.pdf','2026 ASAJ BB Distance Development Meet.cl2','2026 ASAJ BB Distance Dvelopment Meet')]
def load(pdf_name,cl2_name,meet):
    swims=c.parse(CL2/cl2_name)
    sex={};days={}
    for s in swims:
        sex.setdefault(s['name'],set()).add(s['sex'])
        days[int(''.join(ch for ch in s['event_no'] if ch.isdigit()))]=s['date']
    rel='asaj-pdfs/'+pdf_name
    out=[];held=0
    for r in x.parse(ROOT/'docs/asaj-pdfs'/pdf_name):
        g=sex.get(r['swimmer'])
        if not g or len(g)!=1:held+=1;continue
        out.append(dict(event=r['event'],swimmer=r['swimmer'],gender='Boys' if g=={'M'} else 'Girls',age=r['age'],club=r['club'],time=r['time'],course='LCM',meet_name=meet,
            meet_start=days[int(r['event_no'])],meet_end=days[int(r['event_no'])],round=r['round'],source_pdf=rel,source_page=r['page'],source_url='https://www.asaj.com.jm/',verified='true',date_precision='exact'))
    return rel,out,held
def main():
    fields=next(csv.reader(x.COMP.open(newline='')))
    old=list(csv.DictReader(x.COMP.open(newline='')))
    new=[];rels=set()
    for m in MEETS:
        rel,rows,held=load(*m);rels.add(rel);new+=rows;print(rel,len(rows),'rows;',held,'unmatched held')
    kept=[r for r in old if r['source_pdf'] not in rels]
    with x.COMP.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(sorted(kept+new,key=lambda r:(r['meet_start'],r['event'],r['swimmer'],r['round'])))
if __name__=='__main__':main()
