"""Small counterexamples for the independent intent verifier."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import tempfile
import unittest

import numpy as np

from scripts import intent11jo as source

v = runpy.run_path(str(Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11ji/verify_jo.py'))


class IntentChecks(unittest.TestCase):
    def test_feature_multiplicity_and_invalid_source(self):
        for phrase in ('a a abc', 'abc a abc', '1234567890 x', 'zzzzzzz test'):
            words = tuple(phrase.split())
            np.testing.assert_array_equal(source.encode(words),v['encode'](words),strict=True)
        with self.assertRaises(ValueError):
            v['encode'](())
        with tempfile.TemporaryDirectory() as folder:
            Path(folder,'data_full.json').write_bytes(b'{}')
            with self.assertRaises(ValueError):
                v['corpus'](folder)
            with self.assertRaises(ValueError):
                v['outsiders'](folder)

    def test_occupied_slot_ties_and_reused_row(self):
        basis = np.eye(4,dtype=np.int64)
        donor = basis[[2,1,3,3]]
        maps = v['align'](basis,donor)
        self.assertEqual(maps,dict(mutual=[-1,1,0,3],strict=[-1,1,-1,-1],
                                   greedy=[3,1,0,2],best=[0,1,0,2]))
        chosen = v['select'](donor,maps['mutual'])
        self.assertFalse(chosen[0].any())
        np.testing.assert_array_equal(chosen[1:],basis[1:])
        for bad in ([0,1], [True,1,2,3], [0,1,2,-2], [0,1,2,4]):
            with self.assertRaises(ValueError):
                v['select'](donor,bad)
        tied = np.zeros_like(basis)
        self.assertEqual(v['align'](basis,tied)['mutual'],list(range(4)))
        np.testing.assert_array_equal(v['normalize'](tied),tied)

    def test_ridge_duality_and_exact_score_ties(self):
        x = np.random.default_rng(42).integers(0,200,(15,8,32))
        rows = x.reshape(-1,32).astype(np.float64)
        labels = np.repeat(np.eye(15),8,axis=0)
        gram = rows@rows.T
        dual = rows.T@np.linalg.solve(gram+np.eye(len(rows))*np.trace(gram)/len(rows),labels)
        np.testing.assert_array_equal(v['ridge'](x),np.rint(1e9*dual.T).astype(np.int64))
        point = np.ones((1200,3),dtype=np.int64)
        scores = v['score'](np.ones((150,3),dtype=np.int64),point,np.repeat(np.arange(150),8))
        self.assertEqual(scores['hits'],8)
        self.assertEqual(scores['ties'],1200)
        self.assertEqual(scores['answers'],sha256(bytes(4800)).hexdigest())
        with self.assertRaises(ValueError):
            v['products'](point*2**32,point*2**32)
        with self.assertRaises(ValueError):
            v['digest'](point*2**31)

    def test_no_replacement_across_reservations(self):
        def group(rows):
            return {'part':tuple(np.array(block,dtype=np.int64)[:,None] for block in rows)}
        data = dict(train=group([[1,2,1],[2,3]]),val=group([[4],[3]]),
                    test=group([[1,2,3,4,5,6,6,7,8],[6,9,10]]))
        blocks,exam,labels = v['distinct'](data)
        self.assertEqual([x.ravel().tolist() for x in blocks],[[1,2],[3]])
        self.assertEqual(exam.ravel().tolist(),[5,6,7,9,10])
        self.assertEqual(labels.tolist(),[0,0,0,1,1])

    def test_archive_has_one_identical_reconstruction(self):
        def fake(seed):
            return dict(seed=seed,cases=[dict(after=dict(assign=[1,0],hits=8),
                                              lessons='fixed',single=2,none=3)])
        expected = dict(schema='vw-intent-1',published=0,
                        files={'data_full.json':v['RAW'],'domains.json':v['DOMAINS']},
                        schools=[fake(i) for i in range(27800,27804)])
        raw = v['wire'](expected)+b'\n'
        v['verify'](raw,fake)
        for path in (('files','data_full.json'),('published',),('schools',0,'seed'),
                     ('schools',1,'cases',0,'lessons'),('schools',2,'cases',0,'after','hits'),
                     ('schools',2,'cases',0,'after','assign',0),('schools',3,'cases',0,'single'),
                     ('schools',3,'cases',0,'none')):
            changed = current = json.loads(raw)
            for key in path[:-1]:
                current = current[key]
            current[path[-1]] = None
            with self.assertRaises(ValueError):
                v['verify'](v['wire'](changed)+b'\n',fake)
        with self.assertRaises(ValueError):
            v['verify'](raw+b' ',fake)


if __name__ == '__main__':
    unittest.main()
