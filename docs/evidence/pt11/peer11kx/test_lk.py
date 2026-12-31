"""Paired feedback timing, intervention costs, missing branches and fixed controls."""
import json
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
LK = runpy.run_path(str(HERE/'switch_lk.py'))
stream = LK['stream']


def fixture():
    return [dict(f=0,mode='all',t=t,
                 own=dict(fixed=[20,0,0],later=[6,0,0]),
                 latest=dict(fixed=[22,2,0],later=[7,1,0])) for t in range(11)]


class TestSwitch(unittest.TestCase):
    def test_choice_precedes_feedback(self):
        for lag in (0,1,2,8,9,10,20):
            r = stream(fixture(),'paired',4,lag)
            self.assertEqual(r['arms'], ['own']*min(11,lag+1)+['latest']*max(0,10-lag))
            self.assertEqual(r['pending'], min(10,lag))
            self.assertEqual(r['probes'], list(range(10)))

    def test_falling_then_recovering_and_tied(self):
        block = fixture()
        block[0]['latest']['later'] = [5,0,1]
        r = stream(block,'paired',1,0)
        self.assertEqual(r['arms'], ['latest','own']+['latest']*9)
        self.assertEqual(r['lessons'], [67,8,1])
        self.assertEqual(r['final'], [22,2,0])

    def test_no_access_to_final_early_wrong_arm_or_skipped_probes(self):
        block = fixture()
        for row in block:
            row['latest']['later'] = [6,0,0]
            del row['latest']['fixed']
            if row['t'] not in (0,1,3,7):
                del row['latest']['later']
            if row['t'] < 10:
                del row['own']['fixed']
        r = stream(block,'sparse',4,0)
        self.assertEqual(r['arms'], ['own']*11)
        self.assertEqual(r['probes'], [0,1,3,7])
        self.assertEqual(LK['summarize']([r],4)['lessons']['net64'], -48)

    def test_cost_and_both_delayed_tail_reports(self):
        block = fixture()
        for t in (8,9):
            block[t]['latest']['later'] = [0,0,6]
        r = stream(block,'paired',4,2)
        self.assertEqual(r['arms'][-1], 'latest')
        self.assertEqual(r['pending'],2)
        self.assertEqual(stream(block,'paired',4,0)['arms'][-1], 'own')

    def test_deadlines_are_exclusive(self):
        for h in range(11):
            r = stream(fixture(),f'until{h}',1,0)
            self.assertEqual(r['arms'], ['latest']*h+['own']*(11-h))
            self.assertEqual(r['probes'],[])
            self.assertEqual(r['final'],[20,0,0])
        self.assertEqual(stream(fixture(),'latest',1,0)['final'],[22,2,0])

    def test_reject_cross_stream_reordering_and_bad_feedback(self):
        for k,v in [('t',6),('f',3),('mode','none')]:
            block = fixture()
            block[4][k] = v
            with self.assertRaises(ValueError):
                stream(block,'sparse',1,0)
        for key,p,d in [('magic',1,0),('paired',True,0),('paired',4,-1)]:
            with self.assertRaises(ValueError):
                stream(fixture(),key,p,d)
        block = fixture()
        block[0]['latest']['later'] = [4,1,0]
        with self.assertRaises(ValueError):
            stream(block,'paired',1,2)

    def test_paired_contrasts_by_prefix_and_sparse_by_probe_positions(self):
        doc = json.loads((HERE/'lj.json').read_bytes())
        for start in range(0,198,11):
            block = doc['rows'][start:start+11]
            for p in (1,4):
                for lag in (0,2):
                    for key in ('sparse','paired'):
                        labels, paid = [], []
                        for t in range(11):
                            score = sum(block[j]['latest']['later'][1] -
                                        p*block[j]['latest']['later'][2] for j in paid if j+lag<t)
                            active = score >= int(p==4)
                            streak = len(labels)-1-max((i for i,a in enumerate(labels)
                                                        if a=='latest'),default=-1)
                            if t<10 and (key=='paired' or active or (streak+1).bit_count()==1):
                                paid.append(t)
                            labels.append('latest' if active else 'own')
                        actual = stream(block,key,p,lag)
                        self.assertEqual((labels,paid),(actual['arms'],actual['probes']))

    def test_reference_totals_and_exact_rerun(self):
        data = LK['run']()
        self.assertEqual(json.dumps(data,sort_keys=True,separators=(',',':')).encode()+b'\n',
                         (HERE/'lk.json').read_bytes())
        for block, expected in zip(data['comparisons'],
                                    [(14,-6),(18,-5),(-15,-19),(-6,-12)],strict=True):
            actual = tuple(sum(o['paired'][q]['score'] for o in block['results'].values())
                           for q in ('lessons','final'))
            self.assertEqual(actual,expected)


if __name__ == '__main__':
    unittest.main()
