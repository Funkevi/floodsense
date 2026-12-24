import unittest,json
from geoai.network import inspect,chronology
from geoai.service import latest
from geoai.paths import safe,digest
from geoai.research import audit
class Network(unittest.TestCase):
    def test_04_all_cuts_and_seams(self):
        result=inspect()
        self.assertEqual(result['connected_pairs'],6334)
        self.assertEqual(len(result['cuts']),115)
        self.assertAlmostEqual(result['source_m'],result['reprojected_csv_m'],6)
    def test_01_missing_times(self):
        d,_=latest()
        self.assertEqual(chronology(d['assets'][3]['acquired_at'],d['assets'][4]['acquired_at'],None),'missing acquisition time')
    def test_02_reference(self):
        summary,matches,_=audit(latest()[0])
        self.assertEqual(summary['crosswalk'],{'False=unknown':22,'True=flooded':175})
        self.assertEqual(summary['ids'],102)
        self.assertLess(summary['max_error'],1e-5)

    def test_replay_cutoff_clock(self):
        # Clock values exercise ordering only. They are not scene dates or fixtures.
        before = '2000-01-01T01:00:00Z'
        after = '2000-01-01T03:00:00+01:00'
        self.assertEqual(chronology(before,after,None),'missing review cutoff')
        self.assertEqual(chronology(before,after,'unknown'),'invalid timestamp')
        self.assertEqual(chronology(before,after,'2000-01-01'),'timezone missing')
        self.assertEqual(chronology(after,before,after),'invalid order')
        self.assertEqual(chronology(before,after,before),'future excluded')
        self.assertEqual(chronology(before,after,'2000-01-01T02:00:00Z'),'eligible')
