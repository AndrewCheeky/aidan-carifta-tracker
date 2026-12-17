import json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from christmas_open import build
class ChristmasOpenTests(unittest.TestCase):
    def test_entries_and_ranks(self):
        c=build(ROOT/'data/christmas_open_psych_sheet.csv')
        self.assertEqual([e['event'] for e in c['entries']],['100 Fly','400 IM','200 IM','200 Fly','50 Free','100 Breast'])
        fly=c['entries'][0];self.assertEqual((fly['rank_listed_13_14'],fly['rank_2027_group']),(3,2))
        self.assertEqual([r['name'] for r in fly['ahead_2027_group']],['Sinclair, Joel'])
        self.assertEqual(fly['schedule']['final'],'7:13 PM');self.assertTrue(c['entries'][1]['schedule']['timed_final'])
        self.assertEqual(c['not_entered'],['100 Back','100 Free','200 Breast','50 Fly'])
    def test_published_data(self):
        c=json.loads((ROOT/'docs/data.json').read_text())['christmas_open']
        self.assertEqual(len(c['entries']),6);self.assertIn('provisional',c['note'])
    def test_no_swimmer_listed_twice_in_a_rivals_ladder(self):
        v=json.loads((ROOT/'docs/data.json').read_text())['rivals_view']
        for cards in v['groups'].values():
            for c in cards:
                names=[r['short_name'] for r in c['ladder']]
                self.assertEqual(len(names),len(set(names)),c['event'])
if __name__=='__main__':unittest.main()
