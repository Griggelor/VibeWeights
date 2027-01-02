import copy
import unittest

from vibeweights import forage12 as f


class PupilTests(unittest.TestCase):
    def make_pupil(self):
        return f.Pupil({'noun': []}, {'noun': [('dog', 'dogs')]},
                       {'noun': ['fox', 'pig', 'hen']})

    def test_unknown_host_can_improve_and_commit_only_after_audit(self):
        p = self.make_pupil()
        original = copy.deepcopy(p.heads)
        seen = []
        def host(task, x):
            seen.append((task, x))
            return x + 's'
        ticket = p.begin('unseen-revision', host, batch=2)
        self.assertEqual(p.heads, original)
        self.assertEqual(len(seen), 2)
        self.assertTrue(all(t == 'noun' for t, _ in seen))
        log = p.settle(ticket, {'noun': [('cow', 'cows')]})
        self.assertTrue(log['noun']['retain'])
        self.assertEqual(log['noun']['gain'], 1)
        self.assertEqual(f.predict(p.heads['noun'], 'rat'), 'rats')
        self.assertEqual(p.step, 1)
        self.assertIsNone(p.pending)
        self.assertEqual(len(p.used), 2)

    def test_locally_solved_subject_does_not_spend_host_calls(self):
        p = f.Pupil({'noun': [('cat', 'cats')]}, {'noun': [('dog', 'dogs')]},
                    {'noun': ['fox', 'pig']})
        def fail(*args):
            self.fail('host was called for a solved subject')
        ticket = p.begin('new-host', fail)
        self.assertEqual(p.settle(ticket, {'noun': [('cow', 'cows')]}), {})
        self.assertEqual(f.predict(p.heads['noun'], 'rat'), 'rats')

    def test_rejects_candidate_with_fresh_regression(self):
        # The old rule already solves a held-out family; a donor can repair
        # one visible failure while damaging previously correct behavior.
        p = f.Pupil({'noun': [('cat', 'cats')]},
                    {'noun': [('dog', 'doged')]}, {'noun': ['pig', 'hen']})
        old = copy.deepcopy(p.heads)
        ticket = p.begin('unseen', lambda t, x: x + 'ed', batch=2)
        self.assertEqual(p.heads, old)
        log = p.settle(ticket, {'noun': [('cow', 'cows')]})
        self.assertTrue(log['noun']['provisional'])
        self.assertEqual(log['noun']['loss'], 1)
        self.assertFalse(log['noun']['retain'])
        self.assertEqual(p.heads, old)

    def test_invalid_or_stale_settlement_is_atomic_and_retryable(self):
        p = self.make_pupil()
        ticket = p.begin('r', lambda t, x: x + 's', batch=1)
        before = copy.deepcopy((p.heads, p.checks, p.used, p.pending, p.step))
        for bad_ticket, feedback in [('wrong', {'noun': [('cow', 'cows')]}),
                                     (ticket, {}),
                                     (ticket, {'noun': [('dog', 'dogs')]}),
                                     (ticket, {'noun': []})]:
            with self.assertRaises(ValueError):
                p.settle(bad_ticket, feedback)
            self.assertEqual((p.heads, p.checks, p.used, p.pending, p.step), before)
        p.settle(ticket, {'noun': [('cow', 'cows')]})
        with self.assertRaises(ValueError):
            p.settle(ticket, {'noun': [('rat', 'rats')]})

    def test_failed_contact_leaves_committed_state_untouched(self):
        p = self.make_pupil()
        before = copy.deepcopy((p.heads, p.checks, p.used, p.pending, p.step))
        def fail(t, x):
            raise RuntimeError('host unavailable')
        with self.assertRaises(RuntimeError):
            p.begin('r', fail)
        self.assertEqual((p.heads, p.checks, p.used, p.pending, p.step), before)

    def test_unusable_contacts_cost_budget_without_learning(self):
        p = self.make_pupil()
        ticket = p.begin('no-answer',lambda t,x:'' if x=='hen' else 'something')
        row = p.settle(ticket,{'noun':[('cow','cows')]})['noun']
        self.assertEqual((row['empty'],row['unsupported'],len(p.used)),(1,2,3))
        self.assertEqual(p.heads['noun'],{})
        self.assertFalse(row['retain'])

    def test_classroom_and_contact_validation(self):
        with self.assertRaises(ValueError):
            f.Pupil({'a': []}, {'a': [('dog', 'dogs')]}, {'a': ['dog']})
        p = self.make_pupil()
        for kwargs in ({'batch': 0}, {'subjects': True}, {'policy': 'unknown'}):
            with self.assertRaises(ValueError):
                p.begin('r', lambda t, x: x + 's', **kwargs)
        ticket = p.begin('r', lambda t, x: x + 's')
        with self.assertRaises(ValueError):
            p.begin('other', lambda t, x: x + 's')
        p.settle(ticket, {'noun': [('cow', 'cows')]})


class MarginalTests(unittest.TestCase):
    def test_all_abstentions_stop_after_pilot(self):
        seen = []
        m,log = f.investigate({},[('cat','cats')],['dog','rat','cow'],
                             lambda x:seen.append(x) or '',pilot=1)
        self.assertEqual((m,len(seen),log['accepted']),({},1,0))

    def test_local_advantage_does_not_spend(self):
        m = f.add({},[('lamp','lamps')])
        new,r = f.investigate(m,[('cat','cats')],['dog','rat'],lambda _:self.fail())
        self.assertEqual((new,r['calls']),(m,0))

    def test_same_revision_repeated_does_not_requery(self):
        p = f.Pupil({'noun':[]},{'noun':[('dog','dogs')]},{'noun':['fox','hen']})
        for x in ('rat','cow'):
            r = p.begin('one',lambda t,w:'',batch=1)
            p.settle(r,{'noun':[(x,x+'s')]})
        self.assertEqual(len(p.used),2)
        r = p.begin('one',lambda *args:self.fail())
        self.assertEqual(p.settle(r,{'noun':[('bird','birds')]}),{})

    def test_additional_lesson_reuses_offer_and_keeps_smaller_candidate(self):
        seen = set()
        def ask(x):
            self.assertNotIn(x,seen)
            seen.add(x)
            return x+'s'
        m,r = f.investigate({},[('cat','cats')],['fox','hen','dog'],ask,pilot=1)
        self.assertEqual((r['calls'],r['accepted'],len(seen)),(3,1,3))
        self.assertEqual(f.predict(m,'cup'),'cups')

    def test_guard_adapter_equivalent_to_pt11_on_margin_boundaries(self):
        import numpy as np
        from vibeweights.retention11lm import Guard
        a = np.array([[1,0],[0,0],[0,0]])
        b = np.array([[0,0],[0,1],[0,0]])
        q = np.array([[u,v] for u in (1,2,3,511,512,1024) for v in (1,2,3,511,512,1024)])
        learner = Guard(a)
        learner.teach(0,q,a,b,np.arange(len(q))%3)
        table = learner.predict(np.array([[3,1],[2,1],[1,1],[1,2],[1,3]]),a,b)
        direct = learner.predict(q,a,b)
        for k in ('takeLearn','takeSafe','takeGlobal','takeMargin'):
            self.assertEqual(direct[k].tolist(),[table[k][f.bucket(int(u),int(v))] for u,v in q])

    def test_repeated_judgements_rejected(self):
        with self.assertRaises(ValueError):
            f.investigate({},[('dog','dogs')],['dog'],lambda x:x)
        with self.assertRaises(ValueError):
            f.adapt({}, {}, [('cat','cats'),('cat','cats')])


if __name__ == '__main__':
    unittest.main()
