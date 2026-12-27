import csv, json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PDF='asaj-pdfs/2026 Christmas Open results.pdf'
class ChristmasOpenResults(unittest.TestCase):
    def rows(self,name):
        return [r for r in csv.DictReader((ROOT/'data'/name).open(newline='')) if r['source_pdf']==PDF]
    def test_aidan_official_results(self):
        got={(r['event'],r['round']):r['time'] for r in self.rows('race_history_2026.csv')}
        self.assertEqual(got,{('100 Fly','Preliminaries'):'1:04.59',('100 Fly','Finals'):'1:03.80',('400 IM','Finals'):'5:20.88',
            ('200 IM','Preliminaries'):'2:30.35',('200 IM','Finals'):'2:29.59',('200 Fly','Preliminaries'):'2:37.60',('200 Fly','Finals'):'2:30.84',
            ('50 Free','Preliminaries'):'26.74',('50 Free','Finals'):'26.60',('100 Breast','Preliminaries'):'1:16.86',('100 Breast','Finals'):'1:19.19'})
    def test_every_row_has_an_exact_day_inside_the_meet(self):
        for name in ('asaj_competitor_results.csv','race_history_2026.csv'):
            for r in self.rows(name):
                day=r.get('meet_start') or r['race_date']
                self.assertTrue('2026-12-17'<=day<='2026-12-20',day)
                self.assertEqual(r['date_precision'],'exact')
    def test_rivals_who_move_into_the_group_are_present(self):
        names={r['swimmer'] for r in self.rows('asaj_competitor_results.csv')}
        for n in ('Deshong, Kione','Ledgister, Keniel','Wan, William','Parker, Noah G','Sinclair, Joel'):self.assertIn(n,names)
    def test_not_reported_as_a_date_conflict(self):
        self.assertNotIn(PDF,{c['source_pdf'] for c in json.loads((ROOT/'docs/date_conflicts.json').read_text())})
    def test_aidan_splits_file(self):
        rows=list(csv.DictReader((ROOT/'data/christmas_open_results/aidan_swims.csv').open(newline='')))
        self.assertEqual(len(rows),11)
        im=next(r for r in rows if r['event']=='400 IM')
        self.assertEqual((im['swim_date'],im['splits'].split(' | ')[-1]),('2026-12-18','5:20.88'))
    def test_intelligence_uses_the_2027_group(self):
        # Swimmers printed at 14 in 2026 move on to 15-17; those printed at 12 move in.
        moving_out={'Rochlani, Arush','Sobers, Mihael','Gordon, Daniel','French, Ariko'}
        for event,v in json.loads((ROOT/'docs/data.json').read_text())['calculated_intelligence'].items():
            for place in ('leader','second'):
                if v.get(place):self.assertNotIn(v[place]['name'],moving_out,event)
if __name__=='__main__':unittest.main()


class TestSeptOctDeanMartinCoverage(unittest.TestCase):
    def rows(self):
        import csv
        return list(csv.DictReader(open(ROOT/'data/asaj_competitor_results.csv')))
    def test_dev_meet_2_and_distance_meet_loaded_with_exact_days(self):
        rows=self.rows()
        dev=[r for r in rows if 'Development Meet 2' in r['source_pdf']]
        dist=[r for r in rows if 'Distance Meet' in r['source_pdf']]
        self.assertGreater(len(dev),100);self.assertGreater(len(dist),200)
        self.assertEqual({r['meet_start'] for r in dev},{'2026-09-26'})
        self.assertEqual({r['meet_start'] for r in dist},{'2026-10-10'})
        self.assertTrue(all(r['gender'] in('Boys','Girls') for r in dev+dist))
    def test_dean_martin_has_real_race_days(self):
        rows=[r for r in self.rows() if 'Dean Martin' in r['source_pdf']]
        exact={r['meet_start'] for r in rows if r['date_precision']=='exact'}
        self.assertEqual(exact,{'2026-10-30','2026-10-31','2026-11-01'})
        self.assertNotIn('2026-11-02',{r['meet_start'] for r in rows})


class TestEligibility(unittest.TestCase):
    def test_non_jamaican_club_not_ranked(self):
        d=json.loads((ROOT/'docs/data.json').read_text())
        comp=json.loads((ROOT/'docs/competitors.json').read_text())
        self.assertFalse([r for r in comp if r['club']=='BSSS'])
        for ev,v in d['qualifying_intelligence'].items():
            for place in ('leader','second'):
                if v and v.get(place):self.assertNotEqual(v[place]['name'],'Deshong, Kione',ev)
        q=d['qualifying_intelligence']
        self.assertEqual((q['50 Fly']['rank'],q['100 Breast']['rank']),(1,2))
    def test_group_follows_oldest_age_printed_in_2026(self):
        d=json.loads((ROOT/'docs/data.json').read_text())
        for ev,v in d['calculated_intelligence'].items():
            for place in ('leader','second'):
                if v.get(place):self.assertNotEqual(v[place]['name'],'Rochlani, Arush',ev)


class TestMasterList(unittest.TestCase):
    def test_only_known_asaj_swimmers_are_ranked(self):
        d=json.loads((ROOT/'docs/data.json').read_text())
        for ev,v in d['qualifying_intelligence'].items():
            for place in ('leader','second'):
                if v and v.get(place):self.assertNotIn(v[place]['name'],('Deshong, Kione','Ledgister, Keniel'),ev)
        q=d['qualifying_intelligence']
        self.assertEqual((q['50 Fly']['rank'],q['100 Fly']['rank'],q['100 Breast']['rank']),(1,2,2))
    def test_unverified_faster_swimmers_are_reported(self):
        d=json.loads((ROOT/'docs/data.json').read_text())['unverified_faster_than_aidan']
        names={x['name'] for v in d.values() for x in v}
        self.assertEqual(names,{'Deshong, Kione','Ledgister, Keniel'})
    def test_master_list_present(self):
        rows=list(csv.DictReader((ROOT/'data/asaj_master_names.csv').open()))
        self.assertGreater(len(rows),250)
        self.assertIn('Aidan Seaton',{r['name'] for r in rows})
