#!/usr/bin/env python3
"""Fail closed: only publish validated official performances and standards."""
import csv, json, re, html, shutil
from pathlib import Path
from datetime import date, datetime
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; DOCS=ROOT/'docs'; DOCS.mkdir(exist_ok=True)
EVENTS=json.loads((DATA/'athlete.json').read_text())['events']
OFFICIAL_HOSTS={'asaj.com.jm','www.asaj.com.jm','liveresults.asaj.com.jm'}
from urllib.parse import urlparse
from rivals_view import make_view
from christmas_open import build as build_christmas_open

def seconds(s):
    s=s.strip()
    if not re.fullmatch(r'(?:\d+:)?\d{1,2}\.\d{2}',s): raise ValueError('Invalid swim time '+repr(s))
    p=s.split(':'); return round(float(p[-1])+(int(p[0])*60 if len(p)==2 else 0),2)

def fmt(s):
    if s is None: return 'Pending'
    sign='−' if s<0 else '+'
    s=abs(s); m=int(s//60); rem=s-m*60
    return sign+(f'{m}:{rem:05.2f}' if m else f'{rem:.2f}s')

def verified(row):
    url=row.get('source_url','').strip(); host=urlparse(url).hostname
    if row.get('verified','').strip().lower()!='true': return False
    if host not in OFFICIAL_HOSTS or not row.get('source_date','').strip(): raise ValueError('Verified row requires official ASAJ URL and source date: '+str(row))
    date.fromisoformat(row['source_date']); return True

def load(name,allow_other_events=False):
    with (DATA/name).open(newline='') as f: rows=list(csv.DictReader(f))
    out=[]
    for r in rows:
        if not verified(r): continue
        if r['event'] not in EVENTS and not allow_other_events: raise ValueError('Unknown event: '+r['event'])
        if r.get('course')!='LCM': raise ValueError('Non-long-course row')
        seconds(r['time']);out.append(r)
    return out

perf=load('performances.csv'); standards=load('standards.csv'); ranks=load('rankings.csv'); emerging=[r for r in load('emerging_boys12.csv',allow_other_events=True)]; emerging13=load('emerging_boys13.csv',allow_other_events=True)
# All-swimmer results are independently extracted from the same official ASAJ PDFs.
# Keep mixed-sex heats out of gender-specific comparisons rather than infer gender.
with (DATA/'asaj_competitor_results.csv').open(newline='') as f:
    competitor_results=list(csv.DictReader(f))
# Swimmers from non-Jamaican clubs cannot be selected, so they are not counted as rivals.
INELIGIBLE_CLUBS=set(json.loads((DATA/'ineligible_clubs.json').read_text())['clubs'])
all_competitor_results=competitor_results
competitor_results=[r for r in competitor_results if r['club'] not in INELIGIBLE_CLUBS]
# Master list of known ASAJ swimmers (names from the ASAJ national rankings, plus any a person has confirmed).
# Only listed swimmers are ranked; the rest are held as unverified and reported, never silently counted.
import re as _re
from collections import defaultdict
def _norm(t):return _re.sub(r'[^a-z]','',t.casefold())
_master=[r['name'] for r in csv.DictReader((DATA/'asaj_master_names.csv').open(newline=''))]
_master+=[r['name'] for r in csv.DictReader((DATA/'asaj_master_confirmed.csv').open(newline=''))]
_master_norm={_norm(n) for n in _master}
_master_by_last=defaultdict(set)
for _n in _master:
    _parts=_n.split()
    for _k in range(1,len(_parts)):_master_by_last[_norm(''.join(_parts[_k:]))].add(_norm(''.join(_parts[:_k])))
def known_swimmer(name):
    last,first=[x.strip() for x in name.split(',',1)] if ',' in name else (name,'')
    words=first.split()
    if any(_norm(' '.join(words[:i])+' '+last) in _master_norm for i in range(1,len(words)+1)):return True
    f=_norm(words[0]) if words else ''
    return bool(f) and any(g[:4]==f[:4] and (g.startswith(f) or f.startswith(g) or len(f)>=4 and g[:4]==f[:4]) for g in _master_by_last.get(_norm(last),()))
competitor_results=[r for r in competitor_results if known_swimmer(r['swimmer'])]
for r in competitor_results:
    if r['verified']!='true' or r['gender'] not in ('Boys','Girls') or r['course']!='LCM' or not r['age'].isdigit():
        raise ValueError('Invalid competitor record')
    source_pdf=r.get('source_pdf','')
    evidence=DOCS/source_pdf
    if not source_pdf.startswith('asaj-pdfs/') or Path(source_pdf).name != source_pdf[len('asaj-pdfs/'):] or not evidence.is_file() or not r.get('source_page','').isdigit() or int(r['source_page'])<1:
        raise ValueError(
            f"Missing competitor PDF evidence: swimmer={r.get('swimmer')!r}, "
            f"meet={r.get('meet_name')!r}, PDF={source_pdf!r}, "
            f"page={r.get('source_page')!r}, expected_file={str(evidence)!r}. "
            'Confirm the corresponding PDF is committed under docs/asaj-pdfs/.'
        )
    date.fromisoformat(r['meet_start']);date.fromisoformat(r['meet_end']);seconds(r['time'])

def competitor_best(event,age):
    # One best result per competitor and event, not one entry per race.
    by_name={}
    for r in competitor_results:
        if r['gender']!='Boys' or r['event']!=event or r['age']!=str(age) or r['swimmer'].strip().casefold() in ('seaton, aidan','aidan seaton'):
            continue
        name=r['swimmer'].strip().casefold()
        if name not in by_name or seconds(r['time'])<seconds(by_name[name]['time']):by_name[name]=r
    return list(by_name.values())

for r in standards:
    if r['age_group']!='13-14' or r['gender'].lower()!='boys': raise ValueError('Wrong qualification age/gender')
for r in ranks:
    if not r['age'].isdigit() or int(r['age'])<0: raise ValueError('Invalid age')
    if not r['rank'].isdigit() or int(r['rank'])<1: raise ValueError('Invalid rank')
for r in perf:
    if ' '.join(r['swimmer'].casefold().split())!='aidan seaton': raise ValueError('Performance not Aidan Seaton')

# Separate verified 2026 race history from ASAJ top-times rankings.
history=[]
with (DATA/'race_history_2026.csv').open(newline='') as f:
    for r in csv.DictReader(f):
        if not verified(r):continue
        if r['swimmer'].strip().casefold()!='aidan seaton':raise ValueError('Race history swimmer mismatch')
        if not re.fullmatch(r'(?:50|100|200|400|800|1500) (?:Free|Back|Breast|Fly|IM)',r['event']):raise ValueError('Invalid race history event: '+r['event'])
        if r['course']!='LCM':raise ValueError('Race history must be LCM')
        if not r['meet_name'].strip() or r['round'] not in ('Finals','Preliminaries'):raise ValueError('Missing or invalid meet/round')
        source_file=r.get('source_pdf','')
        if not source_file.startswith('asaj-pdfs/') or '/' in source_file[10:] or not (DOCS/source_file).is_file():raise ValueError('Missing official PDF evidence: '+source_file)
        if not r.get('source_page','').isdigit():raise ValueError('Missing PDF page reference')
        if not r['age'].isdigit():raise ValueError('Invalid swimmer age')
        race_day=date.fromisoformat(r['race_date'])
        if race_day.year!=2026:raise ValueError('Outside 2026 race history')
        seconds(r['time'])
        history.append({k:r[k] for k in ('event','swimmer','age','club','time','course','meet_name','race_date','round','source_url','source_pdf','source_page','meet_dates','date_precision')})

# Third-place national benchmarks are from the dated ASAJ ranking snapshot,
# not inferred from the limited Aidan-only rankings.csv file.
with (DATA/'third_place_boys13_14.csv').open(newline='') as f:
    third_rows=list(csv.DictReader(f))
third_by_event={}
for t in third_rows:
    if t['event'] not in EVENTS or t['event'] in third_by_event: raise ValueError('Invalid/duplicate third-place event')
    if t['rank']!='3' or t['course']!='LCM' or t['ranking_date']!='2026-09-29': raise ValueError('Invalid podium ranking metadata')
    if not t['swimmer'].strip() or not t['source_url'].startswith('https://asaj.com.jm/'): raise ValueError('Invalid third-place source')
    if t['source_pdf']!='reference/asaj/General Rankings 29-09-2026.pdf' or not (ROOT/t['source_pdf']).is_file(): raise ValueError('Missing third-place PDF')
    seconds(t['time']); third_by_event[t['event']]=t
# Official second-place benchmark from the same dated ASAJ ranking PDF.
with (DATA/'second_place_boys13_14.csv').open(newline='') as f:
    second_rows=list(csv.DictReader(f))
second_by_event={}
for r in second_rows:
    if r['event'] not in EVENTS or r['event'] in second_by_event or r['rank']!='2' or r['course']!='LCM' or r['ranking_date']!='2026-09-29':
        raise ValueError('Invalid second-place benchmark')
    if not r['swimmer'].strip() or not r['source_url'].startswith('https://asaj.com.jm/') or r['source_pdf']!='reference/asaj/General Rankings 29-09-2026.pdf' or not (ROOT/r['source_pdf']).is_file():
        raise ValueError('Unverified second-place source')
    seconds(r['time']); second_by_event[r['event']]=r
by_event={e:[] for e in EVENTS}
for r in perf: by_event[r['event']].append(r)
for r in history:
    if r['event'] in by_event: by_event[r['event']].append(r)
# ASAJ CARIFTA criteria ratified 2025-12-03, supplied as 2026 Carifta Criteria.pdf.
# For CARIFTA 2027, only dated LCM performances from 2026-07-01 qualify.
# The final local qualifying meet date and up-to-date qualifying-period rankings
# have not been supplied: fail closed on selection priority and team selection.
def swimmer_key(name):
    """Same swimmer across PDFs: last name + first given name only (a middle initial such as 'Whilby, Dominic Z' is dropped)."""
    name=' '.join(str(name).split())
    if ',' in name:
        last,given=(x.strip() for x in name.split(',',1));first=(given.split() or [''])[0]
    else:
        parts=name.split();first,last=parts[0],parts[-1]
    return ''.join(c for c in (last+first).casefold() if c.isalpha())

CARIFTA_START=date(2026,7,1)
CARIFTA_CRITERIA={
 'document':'2026 Carifta Criteria.pdf',
 'ratified':'2025-12-03',
 'competition':'CARIFTA 2027',
 'qualifying_period_start':CARIFTA_START.isoformat(),
 'qualifying_period_end':None,
 'course':'LCM',
 'automatic_selection':'A standard and ranking 1st or 2nd; then B standard and ranking 1st or 2nd, subject to team limits',
 'age_group_gender_cap':8,
 'team_cap':36,
 'tie_breakers':['Number of standard-qualified events ranked 1st or 2nd','AQUA points from fastest qualifying event'],
 'relay':'Conditional: age group with 3 or 4 automatic qualifiers; qualifying relay projection and B-standard minimum required',
 'eligibility':'ASAJ registration, nationality/passport or residency, availability, and ASAJ Council ratification must be checked',
 'ranking_note':'September 2026 snapshot ranks are not selection-period final rankings',
 'source_pdf':'carifta-documents/2026 Carifta Criteria.pdf',
 'selection_confirmed':False,
 'provisional_ranking_date':'2026-09-29',
 'provisional_ranking_source':'reference/asaj/General Rankings 29-09-2026.pdf',
 'provisional_only':True
}
def qualifying_date(r):
    # Meet-range starts before July 1 are excluded unless independently
    # verified as including July 1; never infer the actual race day.
    try: return date.fromisoformat(r['race_date'])>=CARIFTA_START
    except (ValueError,KeyError): return False

results=[]
for e in EVENTS:
    a=min(by_event[e],key=lambda r:seconds(r['time'])) if by_event[e] else None
    asec=seconds(a['time']) if a else None
    std={r['standard_type']:r for r in standards if r['event']==e}
    rr=sorted((r for r in ranks if r['event']==e and r['age'] in ('13','14')),key=lambda r:int(r['rank']))
    own=next((r for r in rr if r['swimmer'].casefold()=='aidan seaton'),None)
    third=third_by_event.get(e)
    boys12=[];boys13=[]
    if asec is not None:
        for age,threshold,destination in ((12,.10,boys12),(13,.05,boys13)):
            for r in competitor_best(e,age):
                diff=seconds(r['time'])-asec
                if abs(diff)/asec<=threshold:
                    destination.append({'name':r['swimmer'],'club':r['club'],'time':r['time'],
                        'difference':fmt(diff),'source_url':r['source_url'],'source_pdf':r['source_pdf'],
                        'source_page':r['source_page'],'meet':r['meet_name'],'meet_start':r['meet_start'],
                        'meet_end':r['meet_end'],'date_precision':r['date_precision']})
        boys12.sort(key=lambda r:abs(seconds(r['time'])-asec))
        boys13.sort(key=lambda r:abs(seconds(r['time'])-asec))
    eligible=[r for r in history if r['event']==e and qualifying_date(r)]
    # Ranking PDF is dated in the window, but does not establish the date
    # of the underlying swim. It cannot establish qualification eligibility.
    eligible_best=min(eligible,key=lambda r:seconds(r['time'])) if eligible else None
    eligible_sec=seconds(eligible_best['time']) if eligible_best else None
    qualified_A=('A' in std and eligible_sec is not None and eligible_sec<=seconds(std['A']['time']))
    qualified_B=('B' in std and eligible_sec is not None and eligible_sec<=seconds(std['B']['time']))
    # September ASAJ ranking is a historical snapshot, not a qualifying-period
    # final ranking. Never convert a missing ranking into a verified position.
    snapshot_rank=int(own['rank']) if own else None
    snapshot_top2=snapshot_rank is not None and snapshot_rank<=2
    provisional_priority=('A-standard / top-2 snapshot' if qualified_A and snapshot_top2 else
                          'B-standard / top-2 snapshot' if qualified_B and snapshot_top2 else
                          'Time met; September snapshot rank outside top 2' if (qualified_A or qualified_B) and snapshot_rank is not None else
                          'Time met; no September snapshot rank' if (qualified_A or qualified_B) else
                          'No qualifying time yet')
    carifta={
      'eligible_best':eligible_best['time'] if eligible_best else None,
      'eligible_source_pdf':eligible_best['source_pdf'] if eligible_best else None,
      'eligible_source_page':eligible_best['source_page'] if eligible_best else None,
      'eligible_meet':eligible_best['meet_name'] if eligible_best else None,
      'standard_status':'A achieved' if qualified_A else 'B achieved' if qualified_B else 'Not yet achieved' if eligible_best else 'No date-verified eligible swim',
      'A_met':qualified_A,'B_met':qualified_B,
      'A_gap':fmt(eligible_sec-seconds(std['A']['time'])) if eligible_sec is not None and 'A' in std else None,
      'B_gap':fmt(eligible_sec-seconds(std['B']['time'])) if eligible_sec is not None and 'B' in std else None,
      'selection_priority':'Pending current qualifying-period ranking and eligibility verification',
      'selection_projection':'Not determinable: current rankings, eligible competitors, AQUA points and team-wide entries unavailable',
      'ranking_verified_for_selection':False,
      'provisional_ranking_date':'2026-09-29',
      'provisional_snapshot_rank':snapshot_rank,
      'provisional_top_two':snapshot_top2,
      'provisional_selection_priority':provisional_priority
    }
    results.append({'carifta':carifta,'event':e,'personal_best':a['time'] if a else None,'pb_source':a['source_url'] if a else None,'pb_evidence_pdf':a.get('source_pdf') if a else None,'pb_evidence_page':a.get('source_page') if a else None,'standards':{k:{'time':v['time'],'difference':fmt(asec-seconds(v['time'])) if asec is not None else None,'met':asec<=seconds(v['time']) if asec is not None else None,'source_url':v['source_url']} for k,v in std.items()},'rank':int(own['rank']) if own else None,'snapshot_time':own['time'] if own else None,'podium_gap':fmt(asec-seconds(third['time'])) if asec is not None and third else None,'second_place':{'swimmer':second_by_event[e]['swimmer'],'time':second_by_event[e]['time'],'ranking_date':second_by_event[e]['ranking_date'],'source_url':second_by_event[e]['source_url']} if e in second_by_event else None,'third_place':{'swimmer':third['swimmer'],'time':third['time'],'ranking_date':third['ranking_date'],'source_url':third['source_url']} if third else None,'boys12':boys12,'boys13':boys13})
history.sort(key=lambda r:(r['race_date'],r['event'],seconds(r['time'])))
meets=json.loads((DATA/'meets.json').read_text()); sources=json.loads((DATA/'official_sources.json').read_text())
for meet in meets:
    if urlparse(meet['url']).hostname not in OFFICIAL_HOSTS: raise ValueError('Unofficial meet URL')
    if date.fromisoformat(meet['start'])>date.fromisoformat(meet['end']): raise ValueError('Bad meet date')
goodwill=json.loads((DATA/'goodwill_2026_boys13_14.json').read_text())
for event,limits in goodwill['standards'].items():
    if event not in ('50 Free','100 Free','200 Free','50 Back','100 Back','50 Breast','100 Breast','50 Fly','100 Fly','200 IM'): raise ValueError('Unknown Goodwill event')
    for t in limits.values(): seconds(t)
goodwill['ranking_snapshot']={'date':'2026-09-29','source_pdf':'reference/asaj/General Rankings 29-09-2026.pdf','status':'Historical comparison only: September 2026 is after the 2026 Goodwill qualifying window; cannot establish 2026 selection ranking or eligibility.','selection_confirmed':False}
goodwill['events']=[{'event':r['event'],'personal_best':r['personal_best'],'pb_source':r['pb_source'],'pb_evidence_pdf':r['pb_evidence_pdf'],'pb_evidence_page':r['pb_evidence_page'],'snapshot_rank':r['rank'],'snapshot_top_two':r['rank'] is not None and r['rank']<=2,'snapshot_date':'2026-09-29','selection_priority':'Not determinable from post-competition September snapshot','standards':{k:{'time':t,'gap':fmt(seconds(r['personal_best'])-seconds(t)) if r['personal_best'] else None,'met':seconds(r['personal_best'])<=seconds(t) if r['personal_best'] else None} for k,t in goodwill['standards'][r['event']].items()}} for r in results if r['event'] in goodwill['standards']]
with (DATA/'swimcloud_supplemental.csv').open(newline='') as f:
    swimcloud_supplemental=list(csv.DictReader(f))
for sr in swimcloud_supplemental:
    url=(sr.get('source_url') or '').strip()
    host=urlparse(url).hostname
    # Pasted tables may omit result links. Keep these explicitly unverified.
    if (url and (urlparse(url).scheme!='https' or host not in ('www.swimcloud.com','swimcloud.com'))) or sr.get('swimmer')!='Aidan Seaton' or sr.get('course') not in ('SCM','LCM'):
        raise ValueError(f"Invalid supplemental result at {sr.get('race_date','?')} {sr.get('event','?')} {sr.get('course','?')}: check swimmer, course and source_url")
    seconds(sr['time']);date.fromisoformat(sr['race_date'])
output={'athlete':json.loads((DATA/'athlete.json').read_text()),'events':results,'race_history_2026':history,'asaj_competitor_results':competitor_results,'swimcloud_supplemental':swimcloud_supplemental,'usa_motivational':list(csv.DictReader((DATA/'usa_motivational_boys_13_14_lcm.csv').open())),'goodwill':goodwill,'carifta_criteria':CARIFTA_CRITERIA,'meets':meets,'sources':sources,'built_at':datetime.now().astimezone().isoformat(timespec='seconds'),'warning':'Only rows explicitly verified against ASAJ are published; empty fields mean not yet verified.'}
# Date reconciliation is intentionally read-only. Different dates for the same PDF
# are reported and withheld from qualifying-period comparisons until verified.
from collections import defaultdict
pdf_history=defaultdict(list)
pdf_competitors=defaultdict(list)
for row in history: pdf_history[row['source_pdf']].append(row)
for row in competitor_results: pdf_competitors[row['source_pdf']].append(row)
date_conflicts=[]
for pdf_path in sorted(set(pdf_history)&set(pdf_competitors)):
    a_dates=sorted({r['race_date'] for r in pdf_history[pdf_path]})
    b_dates=sorted({(r['meet_start'],r['meet_end']) for r in pdf_competitors[pdf_path]})
    # Every Aidan race date must be an exact (single-day) competitor date; a multi-day range is still a conflict.
    if any(not any(a==start==end for start,end in b_dates) for a in a_dates):
        date_conflicts.append({'meet':pdf_history[pdf_path][0]['meet_name'],
            'history_dates':a_dates,'competitor_ranges':[{'start':x,'end':y} for x,y in b_dates],
            'source_pdf':pdf_path,'history_precision':sorted({r['date_precision'] for r in pdf_history[pdf_path]})})
# Optional canonical dates are accepted only when explicitly confirmed against PDFs.
canonical=json.loads((DATA/'meet_date_canonical.json').read_text())
if canonical.get('status')!='awaiting_pdf_verification' and canonical.get('status')!='confirmed':raise ValueError('Invalid canonical-date status')
for key,value in canonical.get('confirmed_meets',{}).items():
    if not any(r['source_pdf']==key for r in date_conflicts):raise ValueError('Unknown canonical meet PDF: '+key)
    if not value.get('verified_pdf') or not value.get('start') or not value.get('end'):raise ValueError('Canonical dates require PDF confirmation')
    date.fromisoformat(value['start']);date.fromisoformat(value['end'])
# The same canonical fields are emitted for both data sources when confirmed.
# Original source dates remain untouched for provenance.
for row in history+competitor_results:
    verified_dates=canonical.get('confirmed_meets',{}).get(row['source_pdf'])
    row['canonical_meet_start']=verified_dates['start'] if verified_dates else None
    row['canonical_meet_end']=verified_dates['end'] if verified_dates else None
# Do not apply a proposed date automatically; source CSV reconciliation requires review.
conflicting_pdfs={r['source_pdf'] for r in date_conflicts if r['source_pdf'] not in canonical.get('confirmed_meets',{})}
# A conflicting date can still establish *period membership* when every
# documented candidate date is on the same side of the cutoff.
conflict_eligibility={r['source_pdf']:all(d>=CARIFTA_START.isoformat() for d in r['history_dates']) and all(v['start']>=CARIFTA_START.isoformat() and v['end']>=CARIFTA_START.isoformat() for v in r['competitor_ranges']) for r in date_conflicts}

report=['# ASAJ meet-date conflicts (resolved and unresolved)','',
        'These are source metadata conflicts, not corrected race dates. No dates were guessed. '
        'Confirm the canonical date or full meet range against each linked PDF before reconciling.', '',
        '| Meet | Race history date | Competitor start–end | Race-history precision | PDF |',
        '|---|---|---|---|---|']
for row in date_conflicts:
    pdf_link='../docs/'+row['source_pdf']
    if row['source_pdf'] in canonical.get('confirmed_meets',{}):
        report.append('**Resolved:** '+row['meet']+' · canonical 2026-06-20 (single-day event), confirmed from the [ASAJ PDF](../docs/'+row['source_pdf'].replace(' ','%20')+'). The PDF header also carries a later report-generation timestamp. Source CSV dates retained for audit.')
        continue
    report.append('| '+row['meet']+' | '+', '.join(row['history_dates'])+' | '+', '.join(x['start']+' to '+x['end'] for x in row['competitor_ranges'])+' | '+', '.join(row['history_precision'])+' | [ASAJ PDF]('+pdf_link.replace(' ','%20')+') |')
(ROOT/'DATE_CONFLICT_REPORT.md').write_text('\n'.join(report)+'\n')
# Canonical dates are deliberately null until the owner confirms them.
(DOCS/'date_conflicts.json').write_text(json.dumps(date_conflicts,ensure_ascii=False,separators=(',',':')))

# Derived competition intelligence. Only source-verified LCM races, never estimated times.
# Age is the documented age at each race; these are imported-result comparisons,
# not an official live age-group ranking or proof of current eligibility.
from collections import defaultdict
# A swimmer's 2027 group follows the oldest age printed for them in 2026, because ages go up on 1 January.
# Someone printed at 13 in March and 14 in May is a 14 for 2026, so is out of the 2027 13-14 group.
oldest_2026={}
for _r in competitor_results:
    _k=(swimmer_key(_r['swimmer']),_r['gender'])
    oldest_2026[_k]=max(oldest_2026.get(_k,0),int(_r['age']))
def group_age(row):return str(oldest_2026[(swimmer_key(row['swimmer']),row['gender'])])
by_event=defaultdict(lambda:defaultdict(list))
for row in competitor_results:
    # 2027 group: ages go up on 1 January, so swimmers printed at 14 move on to 15-17 and those printed at 12 move in.
    if row['gender']=='Boys' and row['course']=='LCM' and group_age(row) in ('12','13'):
        key=swimmer_key(row['swimmer'])
        by_event[row['event']][key].append(row)
intelligence={}
for event in EVENTS:
    swimmers=[]
    for key, races in by_event[event].items():
        races=sorted(races,key=lambda r:(r['meet_start'],seconds(r['time'])))
        best=min(races,key=lambda r:seconds(r['time']))
        dated=defaultdict(list)
        for race in races:
            if race['source_pdf'] not in conflicting_pdfs: dated[race['meet_start']].append(race)
        dates=sorted(dated)
        earliest=min(dated[dates[0]],key=lambda r:seconds(r['time'])) if dates else best
        latest=min(dated[dates[-1]],key=lambda r:seconds(r['time'])) if dates else best
        change=round(seconds(latest['time'])-seconds(earliest['time']),2) if len(dates)>=2 else None
        swimmers.append({'name':best['swimmer'],'time':best['time'],'date':None if best['source_pdf'] in conflicting_pdfs else best['meet_start'],
            'source_pdf':best['source_pdf'],'source_page':best['source_page'],
            'result_count':len(races),'dated_meets':len(dates),'change_seconds':change,
            'first_result':{'time':earliest['time'],'date':None if earliest['source_pdf'] in conflicting_pdfs else earliest['meet_start'],'source_pdf':earliest['source_pdf'],'source_page':earliest['source_page']},
            'last_result':{'time':latest['time'],'date':None if latest['source_pdf'] in conflicting_pdfs else latest['meet_start'],'source_pdf':latest['source_pdf'],'source_page':latest['source_page']}})
    swimmers.sort(key=lambda r:(seconds(r['time']),r['name']))
    aidan=next((r for r in swimmers if ''.join(c for c in r['name'].casefold() if c.isalpha())=='seaton aidan'.replace(' ','')),None)
    # The PB may originate in the separate ASAJ performance file. Use it only
    # when that row has an explicit source PDF and page; otherwise do not silently
    # replace a fully evidenced imported swim with an unsourced figure.
    event_row=next((r for r in results if r['event']==event),None)
    if event_row and event_row.get('pb_evidence_pdf') and event_row.get('pb_evidence_page'):
        pb=event_row['personal_best']
        if pb and (aidan is None or seconds(pb)<seconds(aidan['time'])):
            aidan={'name':'Seaton, Aidan','time':pb,'date':None,'source_pdf':event_row['pb_evidence_pdf'],'source_page':event_row['pb_evidence_page'],'result_count':None,'dated_meets':None,'change_seconds':None}
            swimmers=[r for r in swimmers if ''.join(c for c in r['name'].casefold() if c.isalpha())!='seatonaidan']+[aidan]
            swimmers.sort(key=lambda r:(seconds(r['time']),r['name']))
    if aidan and not aidan.get('date'):
        matching=[r for r in history if r['event']==event and r['time']==aidan['time'] and r['date_precision']=='exact' and r['source_pdf']==aidan['source_pdf'] and str(r['source_page'])==str(aidan['source_page'])]
        if matching:aidan['date']=matching[0]['race_date']
    rank=next((i+1 for i,r in enumerate(swimmers) if r is aidan),None)
    intelligence[event]={'swimmers':swimmers,'aidan':aidan,'rank':rank,'count':len(swimmers),
        'leader':swimmers[0] if swimmers else None,
        'second':swimmers[1] if len(swimmers)>1 else None,
        'last_imported_date':max((r['meet_end'] for rs in by_event[event].values() for r in rs),default=None)}
output['calculated_intelligence']=intelligence
# Qualifying-period rankings use only fully evidenced dated results. A meet
# range crossing the cutoff, an undated result, or a conflicting PDF is excluded.
# Every competitor's best eligible LCM result is counted once per event.
# ASAJ and CARIFTA add one year to every swimmer on 1 January. Results printed in
# 2026 at age 14 compete 15-17 at CARIFTA 2027; those printed at 12 move into 13-14.
CARIFTA_2027_AGES=('12','13')
qualifying_intelligence={}
qualifying_ladders={}
excluded_count=0
for event in EVENTS:
    by_swimmer=defaultdict(list)
    for row in competitor_results:
        if row['event']!=event or row['gender']!='Boys' or group_age(row) not in CARIFTA_2027_AGES or row['course']!='LCM':continue
        if row.get('canonical_meet_start') and row['canonical_meet_start']<CARIFTA_START.isoformat():
            excluded_count+=1;continue
        if row['source_pdf'] in conflicting_pdfs and not conflict_eligibility[row['source_pdf']]:
            excluded_count+=1;continue
        if not row.get('meet_start') or not row.get('meet_end') or row['meet_start']<CARIFTA_START.isoformat() or row['meet_end']<CARIFTA_START.isoformat() or row['meet_start']!=row['meet_end']:
            excluded_count+=1;continue
        by_swimmer[swimmer_key(row['swimmer'])].append(row)
    for row in history:
        if row['event']!=event:continue
        if (row['source_pdf'] in conflicting_pdfs and not conflict_eligibility[row['source_pdf']]) or row['race_date']<CARIFTA_START.isoformat() or (row['date_precision']=='meet_range' and row['meet_dates'].split(' to ')[0]<CARIFTA_START.isoformat()):
            excluded_count+=1;continue
        by_swimmer['seatonaidan'].append({'swimmer':'Seaton, Aidan','time':row['time'],'meet_start':row['race_date'],'source_pdf':row['source_pdf'],'source_page':row['source_page']})
    swimmers=[]
    for key,rows in by_swimmer.items():
        best=min(rows,key=lambda r:seconds(r['time']))
        swimmers.append({'name':best['swimmer'],'time':best['time'],'date':None if best['source_pdf'] in conflicting_pdfs else best['meet_start'],'source_pdf':best['source_pdf'],'source_page':best['source_page']})
    swimmers.sort(key=lambda r:(seconds(r['time']),r['name']))
    own=next((r for r in swimmers if ''.join(c for c in r['name'].casefold() if c.isalpha())=='seatonaidan'),None)
    runner=swimmers[1] if len(swimmers)>1 else None
    rank=next((i+1 for i,r in enumerate(swimmers) if r is own),None)
    qualifying_ladders[event]=[{'name':r['name'],'time':r['time'],'source_pdf':r['source_pdf'],'source_page':r['source_page'],'is_aidan':r is own} for r in swimmers]
    qualifying_intelligence[event]={'aidan':own,'rank':rank,'count':len(swimmers),'leader':swimmers[0] if swimmers else None,'second':runner,
        'lead_over_second_seconds':round(seconds(runner['time'])-seconds(own['time']),2) if own and runner and rank==1 else None}
output['qualifying_intelligence']=qualifying_intelligence
# Unverified swimmers (not on the ASAJ master list) who are faster than Aidan in a target event: these could change his rank
# if they turn out to be eligible, so they are listed for a person to confirm.
_oldest={}
for _r in all_competitor_results:
    _k=(swimmer_key(_r['swimmer']),_r['gender']);_oldest[_k]=max(_oldest.get(_k,0),int(_r['age']))
_unverified=defaultdict(dict)
for _r in all_competitor_results:
    if known_swimmer(_r['swimmer']) or _r['gender']!='Boys' or _r['course']!='LCM':continue
    if str(_oldest[(swimmer_key(_r['swimmer']),_r['gender'])]) not in CARIFTA_2027_AGES:continue
    if not _r.get('meet_start') or _r['meet_start']!=_r['meet_end'] or _r['meet_start']<CARIFTA_START.isoformat():continue
    cur=_unverified[_r['event']].get(_r['swimmer'])
    if not cur or seconds(_r['time'])<seconds(cur['time']):_unverified[_r['event']][_r['swimmer']]={'name':_r['swimmer'],'club':_r['club'],'time':_r['time'],'date':_r['meet_start'],'source_pdf':_r['source_pdf'],'source_page':_r['source_page']}
unverified_faster={}
for _e,_by in _unverified.items():
    _a=(qualifying_intelligence.get(_e) or {}).get('aidan')
    if not _a:continue
    _f=[v for v in _by.values() if seconds(v['time'])<seconds(_a['time'])]
    if _f:unverified_faster[_e]=sorted(_f,key=lambda v:seconds(v['time']))
output['unverified_faster_than_aidan']=unverified_faster
output['rivals_view']=make_view(EVENTS,qualifying_ladders,intelligence,[{**c,'resolved':c['source_pdf'] in canonical.get('confirmed_meets',{})} for c in date_conflicts])
output['christmas_open']=build_christmas_open(DATA/'christmas_open_psych_sheet.csv')
output['qualifying_excluded_records']=excluded_count
output['date_conflicts']=date_conflicts

# Competitor records are lazy-loaded only when Rivals opens.
(DOCS/'competitors.json').write_text(json.dumps(output.pop('asaj_competitor_results'),separators=(',',':'),ensure_ascii=False))
(DOCS/'data.json').write_text(json.dumps(output,separators=(',',':'),ensure_ascii=False))
# Root UI is authoritative; deploy copies are generated consistently.
for filename in ('index.html','tracker.html','profile.html','style.css','app.js'):
    (DOCS/filename).write_bytes((ROOT/filename).read_bytes())
# Profile page photos: GitHub Pages publishes only docs/, so copy them there.
shutil.copytree(ROOT/'images'/'profile',DOCS/'images'/'profile',dirs_exist_ok=True)

# Optional multiple dated snapshot files; one snapshot must never imply a trend.
snapshots=sorted(DATA.glob('rankings_????-??-??.csv'))
snapshot_output=[]
for file in snapshots:
    snapshot_date=file.stem[9:]
    date.fromisoformat(snapshot_date)
    with file.open(newline='') as stream: rows=list(csv.DictReader(stream))
    grouped=defaultdict(dict)
    for row in rows:
        if row.get('verified','').lower()!='true' or row.get('course')!='LCM': continue
        if row.get('event') not in EVENTS: continue
        # Accept only explicit ASAJ evidence; never infer 2nd place from a single row.
        src=row.get('source_pdf') or row.get('source_url')
        if not src or not row.get('source_page'): continue
        try: value=seconds(row['time']);rank=int(row['rank'])
        except (ValueError,KeyError): continue
        if rank not in (1,2) and 'aidan' not in row.get('swimmer','').lower(): continue
        grouped[row['event']][rank if rank in (1,2) else 'aidan']={'seconds':value,'source':src,'page':row['source_page']}
        if 'aidan' in row.get('swimmer','').lower():grouped[row['event']]['aidan']={'seconds':value,'source':src,'page':row['source_page']}
    events={}
    for event,records in grouped.items():
        if 'aidan' in records and 2 in records:
            events[event]={'gap_to_second':round(max(0,records['aidan']['seconds']-records[2]['seconds']),2),'source':records['aidan']['source'],'page':records['aidan']['page'],'second_source':records[2]['source'],'second_page':records[2]['page']}
    snapshot_output.append({'date':snapshot_date,'events':events})
(DOCS/'ranking_snapshots.json').write_text(json.dumps(snapshot_output,separators=(',',':')))
print('Built',len(results),'events;',len(perf),'verified personal bests;',len(standards),'standards;',len(ranks),'rankings')
