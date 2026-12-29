from fractions import Fraction
import unittest

from scripts import caution11fw as fw
from vibeweights.sources11fs import Estimate, Offer


class CautionTests(unittest.TestCase):
    def test_exact_boundaries_and_disagreement(self):
        for votes in ((True,False), (True,None), (True,True)):
            offer = Offer(('first','second'),votes,1)
            for odds in (3,4,5,6,7):
                model = Estimate(Fraction(odds,odds+1),1,1,1,0)
                self.assertEqual(fw.decisions(model,offer,None),
                                 (odds>=6, odds>=(6 if votes[1] is False else 4)))
                self.assertEqual(fw.decisions(model,offer,True),(True,True))
                self.assertEqual(fw.decisions(model,offer,False),(False,False))

    def test_negative_vote_and_missed_reply(self):
        # Odds 10 become 5 after a no and 15 after a yes.
        model = Estimate(Fraction(10,11),1,1,Fraction(3,4),Fraction(1,2))
        offer = Offer(('first','second'),(True,False),1)
        for reply,keep in ((True,True),(None,True),(False,False)):
            self.assertEqual(fw.decisions(model,offer,reply),(keep,keep))

    def test_guard_reads_exact_fs_purchases(self):
        p,state,_ = fw.fs.fg.fa.history('stable',216)
        c, = fw.fs.fg.notices(216,'routine',p,state)
        inputs = [(p,c,[True,False],False,1,True,6,x) for x in (True,False,None)]
        names = ('first','second')
        history = {'value':[], 'conflict':[]}
        guarded = fw.guarded(inputs,names,history)
        reference = fw.fs.batch(inputs,names,{'value':[], 'conflict':[]})
        self.assertEqual({k:guarded[k] for k in reference},reference)
        self.assertEqual(guarded['strict'],[6,0,12,3,3,1])
        self.assertEqual(len(history['value']),1)
