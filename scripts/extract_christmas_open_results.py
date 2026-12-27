#!/usr/bin/env python3
"""Load the official 2026 ASAJ Christmas Open results PDF into the tracker CSVs.

Individual boys/girls rows with a place and a finish time are kept, one row per
swim (finals and preliminaries). Relays, masters, no-shows, DQs and unplaced rows
are left out. Re-running replaces this PDF's rows only, so it is safe to repeat.
"""
import csv,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PDF=ROOT/'docs/asaj-pdfs/2026 Christmas Open results.pdf'
REL='asaj-pdfs/'+PDF.name
MEET='2026 ASAJ Christmas Open'
START,END='2026-12-17','2026-12-20'
DATES=ROOT/'data/christmas_open_results/event_dates.csv'
COMP=ROOT/'data/asaj_competitor_results.csv'
HIST=ROOT/'data/race_history_2026.csv'
EVENT=re.compile(r'^#\s*\d+\s+(Boys|Girls|Mixed)\s+.*?\b(50|100|200|400|800|1500)\s+Meter\s+(Free|Back|Breast|Fly|IM)\b',re.I)
ROW=re.compile(r'(?:^|\s)\*?(\d+)\s+(.+?,\s*[^,]+?)\s+(\d{1,2})\s+([A-Z0-9-]{2,12})\s+((?:\d+:)?\d{1,2}\.\d{2})#?%?\s*$')
def crop(page,col,pdf=None):
    # HY-TEK prints three independent columns per page; read each one on its own.
    return subprocess.run(['pdftotext','-f',str(page),'-l',str(page),'-x',str(int(10+194.4*col)),'-y','40','-W','194','-H','740','-layout',str(pdf or PDF),'-'],capture_output=True,text=True,check=True).stdout
def parse(pdf=None):
    n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',str(pdf or PDF)],capture_output=True,text=True,check=True).stdout).group(1))
    rows=[];event=gender=eno=None;rnd='Finals'
    for page in range(1,n+1):
        for col in range(3):
            for raw in crop(page,col,pdf).splitlines():
                line=raw.strip()
                head=re.search(r'\(?#\s*\d+\s+(Boys|Girls|Men|Women|Mixed)\b.*',line)
                if head and not line.startswith(('Meet','National')):
                    m=EVENT.match(head.group(0).lstrip('(')) if 'Relay' not in head.group(0) else None
                    if m:eno=re.search(r'#\s*(\d+)',head.group(0)).group(1);gender=m.group(1).title();event=f"{m.group(2)} {m.group(3).upper() if m.group(3).lower()=='im' else m.group(3).title()}"
                    else:event=gender=eno=None
                    if not line.startswith('...') and not re.match(r'^(Finals|Preliminaries)\b',line):rnd='Finals'
                if 'Prelim Time' in line or re.match(r'^Preliminaries\b',line):rnd='Preliminaries'
                elif 'Finals Time' in line or re.match(r'^Finals\b',line):rnd='Finals'
                r=ROW.search(line)
                if r and event:
                    _,name,age,club,t=r.groups()
                    rows.append(dict(event=event,swimmer=' '.join(name.split()),gender=gender,age=age,club=club,time=t,round=rnd,page=str(page),event_no=eno))
    return rows
def rewrite(path,keep,new,fields,key):
    old=list(csv.DictReader(path.open(newline='')))
    kept=[r for r in old if r['source_pdf']!=REL]
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(sorted(kept+new,key=key))
    return len(old)-len(kept),len(new)
def main():
    # Exact swim dates come from the raw Hy-Tek export (see cl2_christmas_open.py), keyed by event number.
    day={int(r['event_no']):r['swim_date'] for r in csv.DictReader(DATES.open(newline=''))}
    rows=parse()
    for r in rows:r['date']=day[int(r['event_no'])]
    comp=[dict(event=r['event'],swimmer=r['swimmer'],gender=r['gender'],age=r['age'],club=r['club'],time=r['time'],course='LCM',meet_name=MEET,meet_start=r['date'],meet_end=r['date'],round=r['round'],source_pdf=REL,source_page=r['page'],source_url='https://www.asaj.com.jm/',verified='true',date_precision='exact') for r in rows]
    cf=next(csv.reader(COMP.open(newline='')))
    print('competitor rows replaced/added',rewrite(COMP,None,comp,cf,lambda r:(r['meet_start'],r['event'],r['swimmer'],r['round'])))
    hist=[dict(event=r['event'],swimmer='Aidan Seaton',age=r['age'],club=r['club'],time=r['time'],course='LCM',meet_name=MEET,race_date=r['date'],round=r['round'],source_url='https://www.asaj.com.jm/',source_date=r['date'],verified='true',source_pdf=REL,source_page=r['page'],meet_dates=r['date'],date_precision='exact') for r in rows if r['swimmer']=='Seaton, Aidan']
    hf=next(csv.reader(HIST.open(newline='')))
    print('Aidan rows replaced/added',rewrite(HIST,None,hist,hf,lambda r:(r['race_date'],r['event'],r['round'])))
if __name__=='__main__':main()
