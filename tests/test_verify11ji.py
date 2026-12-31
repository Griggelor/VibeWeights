"""Independent image checks on synthetic examples. No dataset or download required."""
from contextlib import redirect_stdout
from io import StringIO
from dataclasses import astuple
import json
from pathlib import Path
from random import Random
import runpy
import unittest

import numpy as np

from scripts import domain11ji as study
from scripts import retain11jj as retain

HERE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji'
jj = runpy.run_path(str(HERE/'verify_jj.py'))
ji = jj['ji']
wire = ji['wire']


class ImageCounterchecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = 24
        rng = np.random.default_rng(cls.seed)
        x = rng.integers(1,100,size=(1000,12),dtype=np.int64)
        labels = np.repeat(np.arange(10),100)
        exam = rng.integers(1,100,size=(20,12),dtype=np.int64)
        cls.data = x,labels,exam,np.tile(np.arange(10),2)
        cls.parameters = study.model()
        cls.lesson = study.previous.select(cls.seed,x,labels)
        cls.expected = jj['school'](cls.data,cls.seed,*cls.parameters)
        cls.counts = [row[0] for row in cls.expected['prior']]
        cls.layout = study.previous.mixed(cls.seed)[1]

    def states(self,lesson,counts,remove=0):
        return [study.resolve(self.seed,lesson,j,(counts[a],counts[b]),self.layout[j][1],
                              self.parameters,remove=remove) for j,(a,b) in enumerate(ji['pairs'])]

    def test_orders_and_effect_of_unseen_lesson(self):
        before = self.states(self.lesson,self.counts)
        history = retain.history(self.counts,before)
        self.assertEqual(list(map(astuple,history)),self.expected['prior'])
        start = Random(f'jj-cycle-{self.seed}').randrange(10)
        for label in ('need','cycle','error','least'):
            order = study.rules.order(history,8,label,start)
            self.assertEqual(list(order),self.expected['orders'][label])
        bought = self.expected['orders']['need']
        k = bought[0]
        x, y = self.data[:2]
        changed = x.copy()
        changed[self.lesson[0][k][64+self.counts[k]]] += 100
        revised = study.previous.select(self.seed,changed,y)
        self.assertEqual(before,self.states(revised,self.counts))
        sizes = [n+bought.count(i) for i,n in enumerate(self.counts)]
        previous = self.states(self.lesson,sizes)
        later = self.states(revised,sizes)
        affected = {j for j,(a,b) in enumerate(zip(previous,later,strict=True)) if a!=b}
        self.assertEqual(affected,{j for j,p in enumerate(ji['pairs']) if k in p})
        self.assertTrue(any(previous[j].comparison.rows != later[j].comparison.rows for j in affected))

    def test_revoke_copies_and_compare_deployed_panel(self):
        states = self.states(self.lesson,self.counts,1)
        for j,t in enumerate(states):
            self.assertEqual(t.received,int(self.layout[j][1] not in (5,6)))
        marks = study.measure(states,*self.data[2:],[t[0] for t in self.lesson[2]],
                              self.expected['rare'],use_frozen=False)
        self.assertEqual(wire(marks),wire(self.expected['panels']['none-1']))
        for state in self.states(self.lesson,self.counts,2):
            self.assertEqual(len(set(state.comparison.rows)),1)
            self.assertEqual(state.received,0)

    def test_image_record_mutations(self):
        # Exercise the archive boundary with a repeated synthetic measurement.
        def school(seed):
            return dict(self.expected,seed=seed)
        def check(data):
            with redirect_stdout(StringIO()):
                ji['verify'](wire(data)+b'\n',dict(schema='test',dataset='unit',schools=[]),0,school)
        valid = dict(schema='test',dataset='unit',schools=[school(i) for i in range(8)])
        check(valid)
        for path in (('seed',),('slots',),('teachers',),('own',),('prior',0,2),
                     ('orders','need',0),('panels','need-1','bound'),
                     ('panels','need-1','available'),('panels','need-2','marks',0,0),
                     ('panels','need-0','marks',0,4,0,1),('panels','error-2','shares',5)):
            forged = json.loads(wire(valid))
            cursor = forged['schools'][0]
            for key in path[:-1]:
                cursor = cursor[key]
            cursor[path[-1]] = None
            with self.assertRaises(ValueError):
                check(forged)

    def test_duplicate_lesson_cannot_enter_either_school(self):
        x,y = self.data[:2]
        bad = x.copy()
        a,b = self.lesson[0][0][:2]
        bad[b] = bad[a]
        with self.assertRaises(ArithmeticError):
            study.previous.select(self.seed,bad,y)
        with self.assertRaises(ValueError):
            ji['jd']['material'](bad,y,self.seed)


if __name__ == '__main__':
    unittest.main()
