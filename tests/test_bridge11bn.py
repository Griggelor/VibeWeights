import copy
import json
import string
import unittest
from hashlib import sha256
import numpy as np
from compile11bn import graph, material
from bridge11bn import run
from vibeweights.bridge11bn import Bridge,canonical,unique


def synthetic():
    rows=[{lang:word for lang in ('de','en','fr','it')} for word in string.ascii_lowercase[:18]]
    names=sorted('de'+r['de'] for r in rows[:15])
    keys=sorted(names+[k+r[k] for r in rows for k in ('en','fr','it')])
    vectors=np.array([np.eye(len(rows))[ord(k[2])-97] for k in keys])
    return graph(keys,vectors,names,np.ones(9)),rows


class GraphTest(unittest.TestCase):
    def test_isolated_study_ablation_and_injected_wrong_labels(self):
        g,rows=synthetic()
        for k,r in g['nodes'].items():
            if k[:2] in ('fr','it'):
                r['raw']='deb' if k[2]=='a' else 'dea'
                r['mutual']=True
        d=run(g,rows)
        a=d['arms']
        self.assertEqual(a['mutual']['correct'],0)
        self.assertEqual(a['target']['correct'],24)
        self.assertEqual(a['target']['after_withdrawal']['correct'],22)
        self.assertEqual(a['target']['restarted'],36)
        self.assertFalse(d['passed'])  # every choice equally valuable

    def test_no_propagation_across_unconfirmed_or_one_way_edge(self):
        g,_=synthetic()
        g['nodes']['fra']['peers']['en'][0]='enb'
        b=Bridge(g)
        before={k:b.read(k) for k in b.nodes}
        b.revise('ena','deb',0)
        changed={k for k in before if b.read(k)!=before[k]}
        self.assertEqual(changed,{'ena','ita'})
        b.revise('ena',None,1)
        self.assertEqual(b.read('ita'),dict(action='gap',source='ena',candidate=None))
        self.assertEqual(b.read('frabsent')['action'],'unknown')
        b.revise('ena',None,2,forget=True)
        self.assertEqual(before,{k:b.read(k) for k in b.nodes})

    def test_state_identity_is_independent_of_order_and_lesson_is_reversible(self):
        g,_=synthetic()
        a=Bridge(g)
        key=a.ask()
        a.revise(key,None,0)
        state=a.snapshot()
        g['nodes']=dict(reversed(list(g['nodes'].items())))
        b=Bridge.restore(g,state)
        self.assertEqual(b.snapshot(),state)
        self.assertEqual(b.ask(),a.ask())
        with self.assertRaises(ValueError):
            a.revise(key,None,0,forget=True)
        with self.assertRaises(ValueError):
            a.revise('fra',None,1)
        self.assertEqual(a.snapshot(),state)
        b.revise(key,None,1,forget=True)
        self.assertEqual(b.ask(),key)
        bad=json.loads(state)
        bad['state']['lessons']['fra']='dea'
        bad['checksum']=sha256(canonical(bad['state'])).hexdigest()
        with self.assertRaises(ValueError):
            Bridge.restore(g,canonical(bad))
        g['nodes'][key]['margin']=.4321234
        with self.assertRaises(ValueError):
            Bridge.restore(g,state)

    def test_reject_ambiguous_commands_and_corrupt_graph(self):
        g,_=synthetic()
        with self.assertRaises(ValueError):
            json.loads('{"key":"ena","key":"enb"}',object_pairs_hook=unique)
        for key,bad in [('margin',True),('raw','deunknown'),('learned','dea!'),('mutual',1)]:
            mutation=copy.deepcopy(g)
            mutation['nodes']['ena'][key]=bad
            with self.assertRaises(ValueError):
                Bridge(mutation)
        b=Bridge(g)
        with self.assertRaises(ValueError):
            b.execute(dict(op='teach',key='ena',revision=0))
        with self.assertRaises(ValueError):
            b.execute(dict(op='forget',key='ena',revision=0,target=None))

    def test_challenge_coverage(self):
        lists,sets=material()
        self.assertEqual(len(lists['en']),100)
        self.assertEqual([len(s) for s in sets.values()],[40,60,80])
