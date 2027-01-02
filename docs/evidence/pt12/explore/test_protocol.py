"""Integration boundaries beyond individual induction and persistence tests."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import judge
import reserve
import router
import study as s
import clarify
from vibeweights import explore12 as e


class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = s.read()

    def test_accounting(self):
        for run in (s.course(self.data),reserve.train(self.data),
                    reserve.train(self.data,priority=False)):
            self.assertEqual(len(run['events']),56)
            self.assertEqual(run['paid'],sum((v['calls']-2)*s.PRICE[v['source']] for v in run['events']))
            self.assertLessEqual(run['paid'],96)
            self.assertEqual(run['bits'],len(run['archive'].records)*2)
            self.assertLessEqual(run['bits'],32)
            for bank in run['banks']:
                self.assertEqual(bank[:4],e.seed())
                self.assertEqual(len(set(map(e.digest,bank))),len(bank))

    def test_grading_does_not_teach(self):
        s.validate()
        baseline = reserve.train(self.data)
        with patch.object(judge,'exam',side_effect=RuntimeError('exam used')), \
             patch.object(s,'context',side_effect=RuntimeError('cue used')):
            self.assertEqual(baseline['banks'],reserve.train(self.data)['banks'])
            self.assertEqual(s.course(self.data,fault='missing')['banks'],[e.seed()]*4)

    def test_exact_unmetered_offer_is_not_a_free_query(self):
        result = s.course(self.data,budget=0)
        self.assertEqual(result['passive'],196)
        self.assertEqual(sum(r['calls'] for r in result['events']),112)
        self.assertEqual(result['paid'],0)

    def test_unknown_revision_and_shuffled_slots(self):
        bank = e.seed()
        self.assertIsNone(clarify.match(bank,('2','2'),'4'))
        self.assertIsNone(clarify.match(bank,('2','3'),'99'))
        x = clarify.challenge(bank,clarify.NUM)
        for cell in bank[:2]:
            self.assertEqual(clarify.match(bank[::-1],x,e.infer(cell,x)),cell)
        descriptions = {e.digest(cell):['repeat this phrase'] for cell in bank}
        state = router.build(bank,descriptions)
        self.assertIsNone(router.choose(state,'repeat this phrase',x,guard=False))
        self.assertIsNone(router.choose(state,'',x))

    def test_detached_bank_is_only_operators(self):
        root = Path(__file__).resolve().parent
        bank = json.loads((root/'reserve_student.json').read_bytes())
        self.assertEqual(bank,reserve.train(self.data)['banks'][-1])
        for model in bank:
            self.assertNotIn(model[1],('lookup','answer','teacher'))
            self.assertEqual(len(model),3)
            x = ('13','11') if model[0]=='number' else ('winter','ice')
            self.assertIsInstance(e.infer(model,x),str)


if __name__=='__main__':
    unittest.main()
