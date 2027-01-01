import copy
import json
import unittest

from vibeweights import reason12 as r


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.old = r.start()
        self.a = {'linear':[0,2,4,1]}
        self.b = {'linear':[0,1,1,0]}
        self.ticket = r.ask(self.old,[self.a,self.b],[('42','5'),('4','0')])
        self.digest = r.fingerprint(self.ticket)
        self.marks = [[False,False],[True,True],[False,False]]

    def test_durable_commit_and_replay_rejection(self):
        self.assertEqual(self.ticket['answers'],[[None,None],['104','8'],['47','4']])
        loaded = json.loads(r.encode(self.ticket))
        updated = r.settle(self.old,loaded,self.digest,self.marks)
        self.assertEqual(updated['cell'],self.a)
        self.assertEqual(updated['history'][0]['scores'],[0,2,-2])
        self.assertIsNone(self.old['cell'])
        with self.assertRaises(ValueError):
            r.settle(updated,loaded,self.digest,self.marks)
        self.a['linear'][1] = 9
        self.assertEqual(r.predict(updated['cell'],'42','5'),'104')
        self.assertEqual(loaded,self.ticket)
        updated['cell']['linear'][1] = 0
        with self.assertRaises(ValueError):
            r.ask(updated,[self.b],[('7','8')])

    def test_swapped_results_and_incomplete_feedback(self):
        fake = copy.deepcopy(self.ticket)
        fake['answers'][1][0] = '42'
        for receipt in (self.digest,r.fingerprint(fake)):
            with self.assertRaises(ValueError):
                r.settle(self.old,fake,receipt,self.marks)
        for marks in (self.marks[:1],[[False],*self.marks[1:]],[[True,False],*self.marks[1:]],
                      [*self.marks[:2],[1,1]]):
            with self.assertRaises(ValueError):
                r.settle(self.old,self.ticket,self.digest,marks)

    def test_ties_and_rejections(self):
        state = r.settle(self.old,self.ticket,self.digest,self.marks)
        ticket = r.ask(state,[self.b],[('2','3')])
        same = r.settle(state,ticket,r.fingerprint(ticket),[[False],[False]])
        self.assertEqual(same['cell'],state['cell'])
        for bad in [[],[('1','2')]*2,[('01','2')]]:
            with self.assertRaises(ValueError):
                r.ask(state,[self.b],bad)
        for cell in ({'linear':[0,1,2,True]}, {},True):
            with self.assertRaises(ValueError):
                r.ask(state,[cell],[('1','2')])
        self.assertIsNone(r.predict({'linear':[-7,1,1,0]},'1','1'))
        self.assertIsNone(r.predict(self.b,'x','1'))
