"""Model-free tests of the preregistered dev333 cohort and qualification contract."""
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('bootstrap_comparison',
    Path(__file__).resolve().parents[1]/'scripts/probe_native_bootstrap_comparison.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class NativeBootstrapComparisonTests(unittest.TestCase):
    def test_preflight(self):
        m.check()

    def test_fresh_matched_cohort(self):
        for split,n in [('val',18),('held',24)]:
            rows=m.cohort(split)
            self.assertEqual(len(rows),n)
            self.assertEqual(len({r['id'] for r in rows}),n)
            self.assertEqual(len({m.prompt(r,a) for r in rows for a in m.ARMS}),5*n)
            for row in rows:
                if row['task']=='text':
                    self.assertEqual({m.expected(row,a) for a in m.ARMS},{row['word']})
                else:
                    self.assertEqual(sum(m.expected(row,a)=='unknown' for a in m.ARMS),3)
        self.assertTrue(set(m.NAMES['val']).isdisjoint(m.NAMES['held']))

    def test_full_answer_grammar(self):
        row=m.cohort('held')[0]
        self.assertTrue(m.answer_content('Ceramic.',row,'ceramic'))
        self.assertTrue(m.answer_content(f"The recorded material of {row['name']} is ceramic.",row,'ceramic'))
        self.assertFalse(m.answer_content('ceramic or rubber',row,'ceramic'))
        self.assertFalse(m.answer_content('not ceramic',row,'ceramic'))
        self.assertFalse(m.answer_content('ceramic. unknown',row,'ceramic'))

    def test_unknown_dominance_is_failure_even_if_relative_flip_perfect(self):
        rows=[]
        for row in m.cohort('held'):
            arms={}
            for arm in m.ARMS:
                wanted=m.expected(row,arm)
                selected=row['word'] if row['task']=='text' else 'unknown'
                scores=None
                if row['task']!='text':
                    scores={w:{'sum':-10.0} for w in (*m.WORDS['material'],*m.WORDS['color'],'unknown')}
                    scores['unknown']['sum']=0.0
                    if arm!='base':
                        scope,world=arm.split('-')
                        scores[m.fact(row,scope,world)]['sum']=-1.0
                arms[arm]={'expected':wanted,'output':{'strict':selected==wanted,'bounded':selected==wanted,
                    'terminated':True},'likelihoods':scores,'preferred':None if scores is None else 'unknown'}
            rows.append({**row,'arms':arms})
        summary=m.summarize(rows)
        self.assertEqual(summary['relative_world_flip'],16)
        self.assertEqual(summary['free_matched_flip'],0)
        self.assertEqual(summary['score_matched_flip'],0)
        self.assertFalse(m.qualified(summary,'free'))
        self.assertFalse(m.qualified(summary,'score'))

if __name__=='__main__':
    unittest.main()
