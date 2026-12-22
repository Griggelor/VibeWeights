"""Protocol tests with tiny inputs, isolated from the thirty-two main records."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
    from teaching11ad import order, names, phrase, truth, tokens
    from train11ad import save, read, advance
    from exam11ad import choices, goal, acquire_task, FINAL
    from course11ad import encode


class Toy:
    seed = 937
    rules = []
    names = {i:'Hof. Bitte halte.' for i in range(60)}

    def draw(self, task, n, key, study=False):
        rng = np.random.default_rng([self.seed,*key.encode()])
        x = rng.normal(size=(n,10))
        p = rng.random((n,4))
        return x, p, (p[:,1]>.5).astype(int)


@unittest.skipIf(np is None, 'optional NumPy')
class CourseTests(unittest.TestCase):
    def setUp(self):
        self.snap = dict(state=dict(paths=[], last=7, reader={}), origins=[], history=[])

    def test_schedule_and_reserved_names(self):
        vocabulary = names(937)
        for arm in ('repeat','broad'):
            tasks = list(order(937,arm))
            self.assertEqual(len(tasks),1536)
            self.assertTrue(set(tasks).isdisjoint(range(44,60)))
            self.assertEqual(set(tasks),set(range(12 if arm=='repeat' else 44)))
            self.assertFalse(set(tasks[:1152]) & set(range(36,40)))
            self.assertFalse(set(tasks[1152:]) & set(range(16,20)))
            self.assertTrue({tuple(tokens(vocabulary[k])) for k in tasks}.isdisjoint(
                            {tuple(tokens(vocabulary[k])) for k in FINAL}))
        for i in range(4):
            self.assertEqual(vocabulary[16+i],vocabulary[36+i])
        for k, text in vocabulary.items():
            for i in range(3):
                self.assertEqual(tokens(phrase(text,i)),tokens(text))

    def test_labels_and_aliases(self):
        rng=np.random.default_rng(42)
        x=rng.normal(size=(40,10))
        x[:,3]=1
        for k in range(60):
            self.assertTrue(set(truth(x,k,rng)) <= {0,1})
        for i in range(4):
            np.testing.assert_array_equal(truth(x,i,rng),truth(x,12+i,rng))

    def test_pay_only_for_questions(self):
        x,p,y=Toy().draw(1,64,'check')
        ids=[]
        def reply(indices):
            ids.extend(indices)
            return y[indices].tolist()
        pre, pick, _, qs=choices(self.snap['state'],Toy.names[1],[],x,p,reply)
        self.assertEqual(pre,0)
        self.assertEqual(ids,qs)
        self.assertEqual(len(set(ids)),12)
        self.assertEqual(pick,1)

    def test_censoring_and_first_hit(self):
        self.assertEqual(goal([102]*5),[468,0])
        self.assertEqual(goal([102,103,0,0,0]),[12,1])
        self.assertEqual(goal([102]*4+[103]),[468,1])
        self.assertEqual(goal([128]*5),[0,1])

    def test_only_disposable_copy_adapts(self):
        frozen=encode(self.snap['state'])
        report=acquire_task(Toy(),frozen,52)
        self.assertEqual(report['hits'][1],128)
        self.assertEqual(frozen,encode(self.snap['state']))
        with self.assertRaises(ValueError):
            acquire_task(Toy(),frozen,51)

    def test_resume_and_revoke(self):
        with TemporaryDirectory() as name:
            folder=Path(name)
            key=[937,'broad',0,'initial']
            seal=save(folder,key,self.snap)
            original=read(folder,key,seal)
            tasks=list(range(12))
            advance(Toy(),original,tasks,0,12,2)
            continuation=advance(Toy(),self.snap,tasks,0,6,2)
            loaded=read(folder,key,save(folder,key,continuation))
            advance(Toy(),loaded,tasks,6,12)
            self.assertEqual(original,loaded)
            self.assertNotIn(2,[e[0] for e in loaded['history']])
            with self.assertRaises(ValueError):
                read(folder,key,seal)
            with self.assertRaises(ValueError):
                read(folder,[123,'broad',0,'initial'],save(folder,key,continuation))


if __name__ == '__main__':
    unittest.main()

