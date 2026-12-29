"""Public selection, existing FO semantics and isolated FU restart."""
from unittest import TestCase

from scripts import transfer11fu as lab
from vibeweights.transfer11fu import choose


class TransferTests(TestCase):
    def test_gain_after_costs_ties_and_no_access(self):
        features = [0, .1, 0, 0, 0]
        history = [[features, [30, 20, 20, 10]] for _ in range(6)]
        expected = dict(nearest=list(range(5)), savings=[0, 10, 10, 20], action='both')
        self.assertEqual(choose(features, history), expected)
        self.assertEqual(choose([0]*5, history)['action'], 'target')
        self.assertEqual(choose(features, [[features, [20]*4]]*5)['action'], 'local')
        for bad in (history[:4], history+[[features,[0,0,0,True]]]):
            with self.assertRaises(ValueError):
                choose(features, bad)

    def test_no_exam_or_changed_decision(self):
        public, teacher, vectors, exam = lab.group(113700)
        with self.assertRaisesRegex(ValueError,'selection input'):
            lab.freeze(dict(public, exam=exam), {})
        frozen = lab.freeze(public, {})
        frozen['features'][0] = -1
        with self.assertRaisesRegex(ArithmeticError,'changed choice'):
            lab.teach(public, teacher, vectors, frozen, {})

    def test_inventory_and_restricted_read(self):
        for start in (113700,113701):
            public, teacher, vectors, exam = lab.group(start)
            actor = lab.session(public,'target')
            self.assertEqual(len(actor._contexts),6)
            self.assertEqual(sum(teacher['words'][w]=='ambiguous' for w in actor._contexts),
                             1-start%2)
            self.assertFalse(set(actor.bags) & {t for t,_,_ in exam['reserve']})
            plan = lab.fd.inventory(public)
            permitted = {w:vectors[w] for w in plan['part']}
            hints, n = lab.hints(public, plan, permitted, 'part')
            self.assertEqual(n,len(permitted))
            self.assertEqual(set(hints),set(plan['local']))
            self.assertLess(n,len(plan['full']))

    def test_matches_fo_and_changes_after_denial_only(self):
        for start in (113700,113701):
            public, teacher, _, _ = lab.group(start)
            def answer(q):
                return lab.fd.reply(teacher,q)
            expected, _ = lab.fo.train(public['pool'], answer, 'target', 'bits')
            raw, before = lab.train(public, answer, 'target', {}, 'bits')
            self.assertEqual(raw, expected)
            _, after = lab.train(public, answer, 'drop', {}, 'bits')
            self.assertEqual(before['price'], after['price'])
            self.assertEqual(before['prefix'], after['prefix'])
            if start % 2:
                self.assertEqual(before['path'], after['path'])
                self.assertEqual(after['ranks']['steps'], 0)
            else:
                self.assertEqual(before['denied'],1)
                self.assertEqual(before['path'][0],after['path'][0])
                self.assertNotEqual(before['path'],after['path'])
                self.assertGreater(after['ranks']['winner'],0)

    def test_joint_restart(self):
        history = {b:[[[0]*5,[30,25,20,10]]]*5 for b in ('bits','calls')}
        group, = lab.cohort([113700],history)
        for row in group['budgets'].values():
            self.assertEqual(row['decision']['action'],'both')
            metrics = {k:dict(zip(lab.FIELDS,v,strict=True)) for k,v in row['metrics'].items()}
            self.assertEqual(metrics['all']['reviews'],6)
            self.assertEqual(metrics['both']['denied'],1)
            self.assertGreater(metrics['both']['read'],0)
            self.assertEqual(metrics['both']['read'],metrics['swap']['read'])
            self.assertEqual(metrics['both']['false'],0)
            self.assertEqual(metrics['local']['false'],2)
            self.assertEqual(metrics['both']['old_missed'],0)
