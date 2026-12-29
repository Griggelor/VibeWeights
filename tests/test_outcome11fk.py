"""Selection, delayed audit and fresh serving tests on expendable councils."""
from dataclasses import replace
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import outcome11fk as lab
from vibeweights.assess11fa import Case, Head as Old, encode, pin
from vibeweights.initiative11fe import Initiative
from vibeweights.outcome11fk import Audit, Head, Learner, SCALE, contrasts


C = Case('port','calm','alpha','beta',1,3,'pending',-1,False,0.,0.)
OLD = Old(((0.,)*12,)*3,(1,1,1))
EXTRA = Initiative((1.,)+(0.,)*9)


def issue(state,draw=0):
    return state.issue(state.serial,pin(str(state.serial).encode()),(C,),(),('keep',),('hold',),draw)


class Feedback(TestCase):
    def test_same_item_and_action_different_prior_decision(self):
        state = Learner()
        a,b = issue(state),issue(state)
        state.advance(0)
        before = state.pack()
        report = Audit(0,'keep',3,True,a.key)
        with self.assertRaises(ValueError):
            state.settle(b.key,(report,))
        self.assertEqual(before,state.pack())
        state.settle(a.key,(report,))
        with self.assertRaises(ValueError):
            state.settle(a.key,(report,))
        self.assertEqual(list(state.pending),[b.key])

    def test_propensity_is_the_marginal_probability(self):
        state = Learner()
        orders = [issue(state,i) for i in range(8)]
        self.assertEqual(sum(t.choice=='split' for t in orders),7)
        self.assertEqual([t.eighths for t in orders],[7,1]+[7]*6)
        state.advance(0)
        first = orders[0]
        state.settle(first.key,(Audit(0,'keep',2,False,first.key),))
        self.assertEqual(state.stats[0][0][-1],-8*SCALE**2)
        new = [issue(state,i) for i in range(8)]
        self.assertEqual(sum(t.choice=='matched' for t in new),7)
        self.assertEqual(new[0].eighths,1)
        state.advance(1)
        state.settle(new[0].key,(Audit(0,'keep',2,True,new[0].key),))
        self.assertEqual(state.stats[0][0][-1],6*SCALE**2)

    def test_failed_or_unselected_deliveries_are_atomic(self):
        state = Learner()
        item = issue(state)
        key = item.key
        r = Audit(0,'keep',2,True,key)
        with self.assertRaises(ValueError):
            state.settle(key,(r,))
        state.advance(0)
        before = state.pack()
        for bad in ((r,r),(replace(r,slot=1),),(replace(r,action='check'),),[r],
                    (r,replace(r,slot=1)),(r,object())):
            with self.assertRaises(ValueError):
                state.settle(key,bad)
            self.assertEqual(before,state.pack())
        with self.assertRaises(ValueError):
            state.advance(0)
        for args in [(0,'hold',3,True),(True,'teach',0,None),(0,'keep',2,None),
                     (0,'keep',-1,False),(0,'keep',0,True),(0,'check',1,0)]:
            with self.assertRaises(ValueError):
                Audit(*args,key)
        state.settle(key,None)
        self.assertEqual(state.head(),Learner().head())

    def test_slot_without_change_cannot_be_sampled(self):
        s = Learner()
        t = s.issue(0,pin(b'p'),(C,),(),('keep',),('keep',),7)
        self.assertFalse(t.items)
        s.advance(0)
        with self.assertRaises(ValueError):
            s.settle(t.key,(Audit(0,'keep',1,True,t.key),))
        with self.assertRaises(ValueError):
            contrasts((C,),(),('keep',),('check',))
        with self.assertRaises(ValueError):
            contrasts((replace(C,same_origin=True),),(),('teach',),('check',))
        with self.assertRaises(ValueError):
            s.issue(s.serial,pin(b'x'),(C,),(),('keep',),('keep',),True)

    def test_permutation_and_resume_with_unsettled_cases(self):
        state = Learner()
        a,b = issue(state),issue(state)
        state.advance(0)
        raw = state.pack()
        twin = Learner.unpack(raw,pin(raw))
        replies = [(a.key,(Audit(0,'keep',5,False,a.key),)),(b.key,(Audit(0,'keep',1,True,b.key),))]
        for key,rows in replies:
            state.settle(key,rows)
        for key,rows in reversed(replies):
            twin.settle(key,rows)
        self.assertEqual(twin.pack(),state.pack())
        self.assertEqual(twin.head(),state.head())
        with self.assertRaises(ValueError):
            Learner.unpack(raw,pin(state.pack()))
        data = json.loads(raw)
        data['pending'].append(data['pending'][0])
        bad = encode(data)
        with self.assertRaises(ValueError):
            Learner.unpack(bad,pin(bad))
        data = json.loads(state.pack())
        data['stats'][0][1][2]+=1
        bad = encode(data)
        with self.assertRaises(ValueError):
            Learner.unpack(bad,pin(bad))
        raw = twin.head().pack()
        self.assertEqual(Head.unpack(raw,pin(raw)),state.head())
        self.assertNotIn(b'pending',raw)
        self.assertNotIn(b'port',raw)
        with self.assertRaises(ValueError):
            Head.unpack(raw+b' ',pin(raw+b' '))

    def test_observe_only_executed_answers(self):
        class Draw:
            def __init__(self):
                self.stream = iter([1,0,1,0])
            def randrange(self,n):
                return next(self.stream)
        observations = [(0,'keep',('world','q'),'alpha'),(1,'teach',('world','y'),'x'),
                        (2,'check',('world','z'),None)]
        key = pin(b'real')
        with patch.object(lab.fa,'turn_of',return_value=0), \
                patch.object(lab.fa.ev,'visits',return_value=[('world','q')]*3+[('world','z')]), \
                patch.object(lab.fa,'current',return_value='alpha') as truth:
            audited = lab.audit(1,'routine',observations,Draw(),False,key)
        self.assertEqual(audited,(Audit(0,'keep',3,True,key),Audit(2,'check',1,None,key)))
        truth.assert_called_once_with(1,'routine',0,('world','q'))

    def test_single_execution_and_frozen_controls(self):
        state = Learner()
        seed,g,p = 216,'stable','routine'
        parent,history,_ = lab.fa.history(g,seed)
        with patch.object(lab.fa,'perform',wraps=lab.fa.perform) as executed, \
                patch.object(lab.ff,'evaluate',side_effect=AssertionError('early exam')), \
                patch.object(lab,'controls',side_effect=AssertionError('earlier full information')), \
                patch.object(lab.fa,'request',wraps=lab.fa.request) as purchases:
            ticket,_,info = lab.purchase(state,OLD,EXTRA,parent,history,seed,g,p,1)
        self.assertEqual(executed.call_count,1)
        self.assertEqual(ticket.choice,'matched')
        self.assertEqual(sum(lab.PRICE[c.args[-1]] for c in purchases.call_args_list),info[0])
        f = lab.compare(state.head(),OLD,EXTRA,lab.controls()[0],seed,g,p,parent,history)
        self.assertEqual(f['scores']['fk'],f['scores']['split'])

    def test_shared_slots_must_also_match_the_bought_replies(self):
        raw = (lab.ARCHIVE.parent/'assessment11fa/head11fa.json').read_bytes()
        old = Old.unpack(raw,pin(raw))
        prior = json.loads((lab.ARCHIVE/'strategy11ff2.json').read_bytes())
        extra = Initiative(tuple(prior['initiative']['weights']))
        parent,history,_ = lab.fa.history('stable',368)
        perform = lab.fa.perform
        def tamper(*args):
            result,replies = perform(*args)
            self.assertIs(replies[0],True)
            return result,(False,)+replies[1:]
        with patch.object(lab.fa,'perform',side_effect=tamper):
            for draw in (0,1):
                with self.assertRaisesRegex(ArithmeticError,'unconfirmed'):
                    lab.purchase(Learner(),old,extra,parent,history,368,'stable','routine',draw)

    def test_equal_cost_never_creates_artificial_requests(self):
        fixed = ('teach','check','check')
        under = ('teach','keep','check')
        equal = ('check','teach','check')
        self.assertEqual(lab.equal_spend(fixed,under),fixed)
        self.assertEqual(lab.equal_spend(fixed,equal),equal)
        with self.assertRaises(ArithmeticError):
            lab.equal_spend(under,fixed)
        with self.assertRaises(ValueError):
            contrasts((C,),(),('teach',),('check',))

    def test_identity_is_not_a_feature(self):
        changed = replace(C,world='city',owner='x',other='y',cue='alert')
        def rows(c):
            return contrasts((c,),(),('keep',),('hold',))
        self.assertEqual(rows(C),rows(changed))

    def test_real_checkpoint_restarts_before_new_choices(self):
        s,rows,points = lab.learn(OLD,EXTRA,range(216,220))
        self.assertEqual([p[:2] for p in points],[[2,32]])
        self.assertEqual((len(s.pending),s.serial,len(rows)),(0,64,4))
