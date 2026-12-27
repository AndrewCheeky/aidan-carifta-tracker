#!/usr/bin/env python3
"""Build the master list of known ASAJ swimmers from the ASAJ General Rankings (Individual Top Times) PDF.

A swimmer who appears in the national rankings is a known ASAJ swimmer. The ladders only rank swimmers on this list;
anyone else is held as "unverified" until a person confirms them. This is a top-10 snapshot, not a registration list,
so a new or slower ASAJ swimmer can be missing and needs a manual confirmation (data/asaj_master_confirmed.csv).
"""
import csv,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'reference/asaj/General Rankings 29-09-2026.pdf'
OUT=ROOT/'data/asaj_master_names.csv'
ROW=re.compile(r'\s+\d+\s+\S+ L\s+\S*\s+[FPS]\s+(.+?)\s{2,}(\d+)\s+(\S+)\s+(\d\d/\d\d/\d{4})')
def main():
    text=subprocess.run(['pdftotext','-layout',str(PDF),'-'],capture_output=True,text=True,check=True).stdout
    seen={}
    for line in text.splitlines():
        m=ROW.match(line)
        if m:
            name,age,club,_=m.groups();seen.setdefault(name.strip(),{'name':name.strip(),'club':club,'age':age})
    with OUT.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['name','club','age','source']);w.writeheader()
        for k in sorted(seen):w.writerow({**seen[k],'source':'reference/asaj/General Rankings 29-09-2026.pdf'})
    print(len(seen),'names')
if __name__=='__main__':main()
