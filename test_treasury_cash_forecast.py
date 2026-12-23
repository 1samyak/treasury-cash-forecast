import unittest
from treasury_cash_forecast import run


class TestTool(unittest.TestCase):
    def base(self,**extra):
        d=dict(start='2026-01-01',end='2026-01-03',opening_cash=100,minimum_cash=20,flows=[dict(id='A',date='2026-01-02',amount=-90,status='committed'),dict(id='B',date='2026-01-02',amount=40,status='planned')]);d.update(extra);return d
    def test_breach(self):
        r=run(self.base());self.assertEqual(r['first_breach_committed_only'],'2026-01-02');self.assertIsNone(r['first_breach_all_plans'])
    def test_gap_days(self):
        r=run(self.base());self.assertEqual(len(r['daily']),3);self.assertEqual(r['daily'][-1]['committed_only_balance'],'10')
    def test_same_day(self):
        r=run(self.base());self.assertEqual(r['daily'][1]['all_plans_balance'],'50')
    def test_omitted(self):
        d=self.base();d['flows'].append(dict(id='C',date='2026-01-04',amount=999,status='committed'));self.assertEqual(run(d)['after_horizon_flow_ids'],['C'])
    def test_historical_rejected(self):
        d=self.base();d['flows'][0]['date']='2025-12-31'
        with self.assertRaises(ValueError):run(d)
    def test_duplicate(self):
        d=self.base();d['flows']*=2
        with self.assertRaises(ValueError):run(d)
    def test_bad_status(self):
        d=self.base();d['flows'][0]['status']='guess'
        with self.assertRaises(ValueError):run(d)


if __name__ == "__main__":
    unittest.main()
