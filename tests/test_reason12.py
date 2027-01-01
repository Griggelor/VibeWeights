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

    def test_one_correct_value_per_question(self):
        # Distinct cells coincide only on the first question.
        other = {'linear':[0,1,1,1]}
        ticket = r.ask(self.old,[self.b,other],[('1','1'),('19','1')])
        self.assertEqual(ticket['answers'],[[None,None],['2','10'],['2','20']])
        receipt = r.fingerprint(ticket)
        for marks in ([[False,False],[True,False],[False,True]],
                      [[False,False],[False,False],[True,True]],
                      [[False,False],[True,True],[True,True]]):
            with self.subTest(marks=marks), self.assertRaises(ValueError):
                r.settle(self.old,ticket,receipt,marks)
        marks = [[False,False],[True,False],[True,True]]
        state = r.settle(self.old,ticket,receipt,marks)
        self.assertEqual(state['cell'],other)
        repeat = r.ask(state,[other],[('1','1')])
        kept = r.settle(state,repeat,r.fingerprint(repeat),[[True],[True]])
        self.assertEqual(kept['history'][-1]['selected'],0)
        self.assertEqual(kept['history'][-1]['scores'],[1,1])

    def test_validate_entire_history_on_reload(self):
        state = r.settle(self.old,self.ticket,self.digest,self.marks)
        ticket = r.ask(state,[self.b],[('2','3')])
        state = r.settle(state,ticket,r.fingerprint(ticket),[[False],[True]])
        self.assertEqual(state['cell'],self.b)
        bad = [('selected',404),('selected',True),('selected',0),
               ('scores',[0,True,-2]),('scores',[0,3,-2]),('scores',[0,0,-2]),
               ('scores',[1,2,-2]),('scores',[]),('scores',[0,2]),('scores',None),
               ('receipt','bad'),('retained',r.fingerprint(None))]
        for key,value in bad:
            loaded = json.loads(r.encode(state))
            loaded['history'][0][key] = value
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                r.ask(loaded,[self.a],[('1','1')])
        for record in [None,{},False]:
            loaded = json.loads(r.encode(state))
            loaded['history'][-1] = record
            with self.subTest(record=record), self.assertRaises(ValueError):
                r.ask(loaded,[self.a],[('1','1')])
        self.assertEqual(r.ask(state,[self.a],[('1','1')])['cells'][0],self.b)

    def test_typed_reload_and_unshared_records(self):
        state = r.settle(self.old,self.ticket,self.digest,self.marks)
        ticket = r.ask(state,[self.a],[('4','0')])
        fake = copy.deepcopy(ticket)
        fake['cells'][0]['linear'][-1] = True  # True == 1 in ordinary dict equality.
        with self.assertRaises(ValueError):
            r.settle(state,fake,r.fingerprint(fake),[[True],[True]])
        result = r.settle(state,ticket,r.fingerprint(ticket),[[True],[True]])
        state['history'][0]['selected'] = 999
        self.assertEqual(result['history'][0]['selected'],1)
        for key,value in [('count',True),('cells',[]),('cells',[self.digest,self.digest]),
                          ('scores',[1,0]),('selected',1)]:
            loaded = json.loads(r.encode(result))
            loaded['history'][1][key] = value
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                r.ask(loaded,[self.b],[('1','1')])
        with self.assertRaises(ValueError):
            r.ask(result,[self.b],['12'])
