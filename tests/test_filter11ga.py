"""Probe the approval boundary and count real transfers and charged FT actions."""
from collections import Counter
import unittest
from unittest.mock import patch

from scripts import filter11ga as study
from vibeweights import filter11ga as ga


class Feedback(unittest.TestCase):
    def test_complete_pairs_no_vote_and_rounding(self):
        hint = 'betrieb heute'
        positive = ((hint,'geprueft',3),(hint,'freigegeben',1))
        negative = ((hint,'geprueft',0),(hint,'freigegeben',3))
        incomplete = positive[1:]
        tie = (positive[1],(hint,'geprueft',1))
        for value,a,b,want,scale in [(7,positive,positive,7,2),(-7,negative,negative,-7,2),
                                      (-7,negative,tie,-3,1),(-1,negative,tie,0,1),
                                      (7,positive,incomplete,3,1),(7,positive,negative,0,0),
                                      (7,negative,negative,0,0),(7,tie,incomplete,0,0)]:
            weights, scales = ga.filter_weights({'betrieb':value},a,b)
            self.assertEqual((weights['betrieb'],scales['betrieb']),(want,scale))
        with self.assertRaises(ValueError):
            ga.direction('betrieb',[(hint,'geprueft',True)])

    def test_different_sign_when_evidence_is_pooled(self):
        hint = 'einsatz morgen'
        first = ((hint,'geprueft',3),(hint,'freigegeben',0))
        second = ((hint,'geprueft',0),(hint,'freigegeben',1))
        self.assertEqual(ga.filter_weights({'einsatz':5},first,second)[0]['einsatz'],0)
        self.assertEqual(ga.filter_weights({'einsatz':5},first,second,pooled=True)[0]['einsatz'],5)

    def test_two_values_only_and_no_hidden_learning_cost(self):
        class Donor(dict):
            def __getitem__(self,key):
                observed.append(key)
                return super().__getitem__(key)

        host = study.ft.restore(study.ft.snapshot(True))
        roles = {'ofen':'manager','ton':'assistant'}
        observed,paid = [],Counter()
        original = study.ft.purchase

        def log(host,anchor,item,*args,**kwargs):
            paid[host.revision] += 1
            self.assertNotIn(item,study.ft.EXAM)
            return original(host,anchor,item,*args,**kwargs)

        with patch.object(study.ft,'purchase',log):
            (_,hints),(_,info) = study.prepare(host,roles,13001,'aligned',
                                               Donor(wartung=1,diagnose=3,betrieb=-1,einsatz=-3))
        self.assertEqual(observed,[r[0] for r in info])
        self.assertEqual(len(set(observed)),2)
        self.assertEqual(len(hints),16)
        self.assertEqual(sorted(paid.values()),[8,8,8,8])

    def test_end_to_end_and_effects(self):
        result = study.run([13001])
        self.assertEqual(result['costs'],dict(donor=64,local=48,later=16))
        self.assertEqual(len(result['rows']),3)
        for _,_,_,_,out in result['rows']:
            for right,lost,silent,paid,gain,drop in out:
                self.assertEqual((right+lost+silent,paid),(80,32))
                self.assertEqual(right,out[1][0]+gain-drop)
        self.assertNotEqual(result['rows'][0][-1][3],result['rows'][0][-1][-1])
