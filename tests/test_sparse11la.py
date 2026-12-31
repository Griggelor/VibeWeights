"""Independent competition, signal, isolation and real research-path checks."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from vibeweights import sparse11la as la
from vibeweights.portable11jo import pack
from scripts import sparse11la as study


class Competition(unittest.TestCase):
    def test_signed_shortlist_and_replacement(self):
        matrix = np.array([[7,6,-5],[-5,0,3],[2,-1,4]])
        proposed, chosen = la.shortlist(matrix)
        np.testing.assert_array_equal(proposed, [[7,6,-5],[-5,0,0],[0,-1,4]])
        np.testing.assert_array_equal(chosen, [[7,0,-5],[-5,0,0],[0,-1,4]])
        fixed, rewon = la.remove(proposed, chosen, 0)
        np.testing.assert_array_equal(fixed, [[0,0,-5],[0,0,0],[0,-1,4]])
        np.testing.assert_array_equal(rewon, [[0,6,-5],[0,0,0],[0,-1,4]])
        with self.assertRaises(ValueError):
            la.remove(proposed, rewon, 0)
        for bad in (-1,3,True):
            with self.assertRaises(ValueError):
                la.remove(proposed, chosen, bad)

    def test_exact_ties_can_open_a_slot_when_inactive_row_leaves(self):
        matrix = np.array([[9,9,1],[-3,-3,1],[0,0,0]], dtype=np.int16)
        proposals, selected = la.shortlist(matrix)
        self.assertFalse(selected.any())
        _, rewon = la.remove(proposals,selected,1)
        np.testing.assert_array_equal(rewon,[[9,0,0],[-3,0,0],[0,0,0]])

    def test_narrow_integer_and_invalid_inputs(self):
        _, w = la.shortlist(np.array([[6],[-32768]],dtype=np.int16))
        np.testing.assert_array_equal(w,[[6],[-32768]])
        for bad in (np.ones((1,2),dtype=int), np.zeros((2,2)), w*2, w[:,0]):
            with self.assertRaises(ValueError):
                la.shortlist(bad)

    def test_permutation_and_removal_match_fresh_election(self):
        rng = np.random.default_rng(413)
        for c,r in ((2,1),(4,7),(9,3)):
            matrix = rng.integers(-4,5,(c,r))
            proposed, chosen = la.shortlist(matrix)
            _, other = la.shortlist(matrix[::-1,::-1])
            np.testing.assert_array_equal(chosen,other[::-1,::-1])
            for axis in (0,1):
                for sign in (-1,1):
                    self.assertTrue(((sign*chosen > 0).sum(axis=axis) <= 1).all())
            for j in range(r):
                _, rewon = la.remove(proposed, chosen, j)
                _, fresh = la.shortlist(np.delete(matrix,j,axis=1))
                np.testing.assert_array_equal(fresh,np.delete(rewon,j,axis=1))

    def test_canonical_rows_and_clean_withdrawal(self):
        x = np.array([[[10,0,9,0],[11,0,9,0]],[[0,10,1,0],[0,11,1,0]]])
        bank = np.array([[0,0,32768,0],[20000,0,-26000,0]])
        own, rows, _, _, chosen = la.project(x,bank)
        copies = np.vstack([bank[::-1],bank,own,np.zeros_like(bank)])
        _, canonical, _, _, again = la.project(x,copies)
        np.testing.assert_array_equal(rows,canonical)
        np.testing.assert_array_equal(chosen,again)
        self.assertNotEqual(pack(la.compile_head(own,rows,chosen)),pack(own))
        for j in range(2):
            proposed, accepted = la.shortlist(la.project(x,bank)[2]['project'][1])
            _, rewon = la.remove(proposed,accepted,j)
            _, fewer, _, _, reduced = la.project(x,np.delete(rows,j,axis=0))
            self.assertEqual(pack(la.compile_head(own,rows,rewon)),
                             pack(la.compile_head(own,fewer,reduced)))
        clean, rows, _, _, chosen = la.project(x,None)
        self.assertEqual(pack(la.compile_head(clean,rows,chosen)),pack(own))


class Student(unittest.TestCase):
    def setUp(self):
        self.x = np.eye(2,3,dtype=np.int64)[:,None,:].repeat(6,axis=1)
        self.teacher = np.array([[0,32768,0],[32768,0,32768]])

    def test_solved_by_hand_and_no_teacher_only_feature(self):
        # Four softened labels and two hard labels per direction give 4:2.
        value = la.student(self.x,self.teacher)
        np.testing.assert_array_equal(value,[[29309,14654,0],[14654,29309,0]])
        pure = la.student(self.x,np.zeros_like(self.teacher))
        np.testing.assert_array_equal(pure,32768*np.eye(2,3,dtype=np.int64))
        self.teacher[:] = 0
        self.assertTrue(value[0,1] > 0)
        self.assertFalse(value[:,2].any())

    def test_two_orthogonal_updates_and_isolated_continuation(self):
        prior = 32768*np.eye(2,3,dtype=np.int64)[::-1]
        lesson = self.x[:,:2]
        updated = la.advance(prior,lesson)
        np.testing.assert_array_equal(updated,[[29309,14654,0],[14654,29309,0]])
        stream = np.tile(lesson,(1,10,1))
        first = study.detached(prior[None],stream)
        stream[:,-2:] = stream[::-1,-2:].copy()
        other = study.detached(prior[None],stream)
        np.testing.assert_array_equal(first[1,0],updated)
        np.testing.assert_array_equal(first[:-1],other[:-1])
        self.assertFalse(np.array_equal(first[-1],other[-1]))
        self.assertTrue(first[-1,0,0,0] > first[1,0,0,0])

    def test_malformed_lessons_and_head_rejected(self):
        for x in (self.x[:,:4],self.x[:1],self.x.astype(float),self.x*1025,self.x*0):
            with self.assertRaises(ValueError):
                la.student(x,self.teacher)
        for w in (self.teacher[:1],self.teacher*2,self.teacher.astype(float)):
            with self.assertRaises(ValueError):
                la.advance(w,self.x[:,:2])
        with self.assertRaises(ValueError):
            la.advance(self.teacher,self.x)


class Study(unittest.TestCase):
    def test_school_unit_and_damage_weight(self):
        ledger = study.Ledger()
        gold = np.array([0,1,2,3])
        for seed in [1,1,2,3]:
            ledger.compare('later','all',seed,
                           dict(self=np.array([1,0,2,1]),sparse=np.array([0,1,0,1])),
                           gold,'sparse','self')
        result = ledger.finish()
        self.assertEqual(result['scores']['later/all/sparse'],
                         dict(n=16,hits=8,changed=12,repairs=8,harms=4,net=4,four=-8))
        self.assertEqual(result['schools']['later/all/sparse-self'],
                         dict(net=4,wins=3,losses=0,schools=3,drop_two=1))

    def test_real_receiver_on_synthetic_schedule(self):
        rng = np.random.default_rng(23)
        x = rng.integers(0,20,(16,36,2048),dtype=np.int16)
        exam = rng.integers(0,20,(8,10,2048),dtype=np.int16)
        _, local, _, banks = next(study.kl.prepare(x,28100))
        ledger = study.Ledger()
        study.evaluate(ledger,28100,local,banks,exam)
        doc = json.loads(study.kl.jo.wire(ledger.finish()))
        self.assertEqual(doc['cost']['portable_heads'],157)
        self.assertEqual(doc['cost']['updates'],110)
        self.assertEqual(doc['cost']['clean_rebuilds'],12)
        for mode in ('all','half','none'):
            counts = doc['competition'][mode]
            self.assertEqual(counts['drop_trials'],1536)
            self.assertLess(counts['positive_edges']+counts['negative_edges'],counts['dense_edges'])
            self.assertGreater(counts['joint_changes'],0)
            for phase,n,base in [('direct',192,'own'),('later',160,'self'),
                                 ('fixed2',80,'self'),('fixed12',80,'self')]:
                key = f'{phase}/{mode}/'
                row = doc['scores'][key+'sparse']
                self.assertEqual(row['n'],n)
                self.assertEqual(row['hits']-doc['scores'][key+base]['hits'],row['net'])
        self.assertGreater(doc['competition']['all']['reallocation_changes'],0)

    def test_wrong_inventory_before_output_and_no_overwrite(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            output = folder/'result.json'
            (folder/'kl.json').write_bytes(b'{}')
            args = [study.__file__,work,'--output',str(output)]
            result = subprocess.run([sys.executable,'-B',*args],capture_output=True,timeout=20)
            self.assertNotEqual(result.returncode,0)
            self.assertIn(b'different KL reference',result.stderr)
            self.assertFalse(output.exists())
            with patch.object(study,'run',return_value={'published':0}),patch.object(sys,'argv',args):
                study.main()
                self.assertEqual(output.read_bytes(),b'{"published":0}\n')
                with self.assertRaises(FileExistsError):
                    study.main()
