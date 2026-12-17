"""Christmas Open entries and seeds, read from the posted ASAJ psych sheet.

Seed times are undated best times, so they are shown as provisional and never
feed the qualifying-period rankings.
"""
import csv
from pathlib import Path

AIDAN='Seaton, Aidan'
MEET={'name':'2026 ASAJ Christmas Open','start':'2026-12-17','end':'2026-12-20','venue':'National Aquatic Centre, Kingston','course':'LCM',
      'psych_sheet':'docs/asaj-pdfs/2026 Christmas Open psych sheet.pdf'}
ORDER=['100 Fly','400 IM','200 IM','200 Fly','50 Free','100 Breast']

def seconds(t):
    if not t or t=='NT':return None
    p=t.split(':')
    return float(p[0])*60+float(p[1]) if len(p)>1 else float(t)

def build(path):
    path=Path(path)
    if not path.exists():return None
    rows=list(csv.DictReader(path.open(newline='')))
    by={}
    for r in rows:
        r['age']=int(r['age']);r['s']=seconds(r['seed_time']);by.setdefault(r['event'],[]).append(r)
    entered,not_entered=[],[]
    for event,rs in by.items():
        if not any(r['swimmer']==AIDAN for r in rs):not_entered.append(event);continue
        aidan=next(r for r in rs if r['swimmer']==AIDAN)
        def ladder(ages):
            lst=sorted([r for r in rs if r['age'] in ages and r['s'] is not None],key=lambda r:(r['s'],r['swimmer']))
            rank=next(i+1 for i,r in enumerate(lst) if r['swimmer']==AIDAN)
            return rank,len(lst),[{'name':r['swimmer'],'age':r['age'],'club':r['club'],'seed':r['seed_time']} for r in lst[:rank-1]]
        rank_now,field_now,ahead_now=ladder((13,14))
        rank_27,field_27,ahead_27=ladder((12,13))
        entered.append({'event':event,'event_no':int(aidan['event_no']),'day':aidan['day'],'seed':aidan['seed_time'],
            'rank_listed_13_14':rank_now,'field_listed_13_14':field_now,'rank_2027_group':rank_27,'field_2027_group':field_27,'ahead_2027_group':ahead_27})
    entered.sort(key=lambda e:ORDER.index(e['event']) if e['event'] in ORDER else 99)
    return {**MEET,'entries':entered,'not_entered':sorted(not_entered),
        'note':'Seeds are undated best times from the posted psych sheet, so they are provisional and do not count toward qualifying-period rankings. 2027 group = swimmers listed 12 or 13 in 2026 (ages go up on 1 January).'}
