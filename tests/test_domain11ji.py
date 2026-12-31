import gzip
from pathlib import Path
import struct
import tempfile
import unittest

import numpy as np

import panels11ji as panels
import domain11ji as experiment
from vibeweights import domain11ji as rule
from vibeweights.share11jd import Evidence


class Inputs(unittest.TestCase):
    def test_rounding_at_half_intensities(self):
        image = np.zeros((28,28),np.uint8)
        image[0,:8:2] = [2,6,10,14]
        content = struct.pack('>IIII',2051,1,28,28)+image.tobytes()
        np.testing.assert_array_equal(panels.decode(gzip.compress(content),1,True)[0,:4],[0,2,2,4])
        for bad in (content[:-1],bytes(len(content)),content+b'0'):
            with self.assertRaises(ValueError):
                panels.decode(gzip.compress(bad),1,True)

    def test_labels(self):
        raw = struct.pack('>II',2049,2)
        for bad in (b'\x08\x0a',b'\x00',b'012'):
            with self.assertRaises(ValueError):
                panels.decode(gzip.compress(raw+bad),2,False)
        self.assertListEqual(panels.decode(gzip.compress(raw+b'\x00\x09'),2,False).tolist(),[0,9])

    def test_duplicates_between_splits_and_conflicts(self):
        used = set()
        a = np.array([[0,0],[1,1],[1,1],[1,2]],np.uint8)
        _, labels = panels.distinct(a,np.arange(4),used)
        self.assertListEqual(labels.tolist(),[1,3])
        b = a.copy()
        b[2,0] += 1
        self.assertListEqual(panels.distinct(b,np.arange(4),used)[1].tolist(),[2])

    def test_split_is_bound_to_source(self):
        with tempfile.TemporaryDirectory() as d:
            for name in panels.FILES['fashion']:
                (Path(d)/name).write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError,'mixed sources'):
                panels.inputs(d)
            with self.assertRaisesRegex(ValueError,'already present'):
                panels.acquire('kmnist',d)

    def test_panel_boundaries(self):
        y = np.tile(np.arange(10),700)
        x = np.arange(len(y))[:,None]
        source = 'fake',x,y,x,y
        actual = np.vstack([panels.panel(source,k)[3] for k in ('ji','jj','jm','jn')])
        np.testing.assert_array_equal(actual,x)
        with self.assertRaises(ValueError):
            panels.panel((*source[:-1],y[:-1]),'jn')


class Participation(unittest.TestCase):
    @staticmethod
    def evidence(held,prior,external=(0,1)):
        return Evidence((1,0),external,(100,0,held,0,0,0,prior)+(0,)*8,250,(1,1))

    def test_reliability_uses_excess_squared(self):
        prediction = rule.compare(self.evidence(50,50),(0,)*15,32,2)
        self.assertEqual(prediction.rows[8],(200,800))
        self.assertEqual(prediction.rows[9],(500,500))
        self.assertEqual(prediction.rows[-1],prediction.rows[0])
        self.assertFalse(prediction.veto)

    def test_unreliable_prior_and_veto_are_distinct(self):
        for prior in (0,-50,-100):
            result = rule.compare(self.evidence(0,prior),(0,)*15,32,2,initial=150)
            self.assertTrue(result.veto)
            self.assertEqual(result.rows[9],result.rows[5])
            self.assertEqual(result.rows[-1],result.rows[5])
            self.assertEqual(result.rows[-2],(150,850))

    def test_absence_does_not_count_as_rejection(self):
        result = rule.compare(self.evidence(-100,0,(0,0)),(0,)*15,5,0)
        self.assertFalse(result.veto)
        self.assertEqual(result.share,1000)

    def test_invalid_support(self):
        for n,k in [(False,1),(1,True),(1,0),(0,2),(4,-1)]:
            with self.assertRaises(ValueError):
                rule.compare(self.evidence(0,0),(0,)*15,n,k)

    def test_revision_and_unseen_data(self):
        x = np.random.default_rng(42).integers(0,255,(930,12))
        lesson = experiment.previous.select(17,x,np.repeat(np.arange(10),93))
        params = experiment.model()
        def result(mode=0,remove=0):
            return experiment.resolve(17,lesson,0,(9,5),mode,params,remove=remove)
        before = result()
        lesson[1][lesson[0][0][73]] = (0,)*12
        self.assertEqual(before,result())
        self.assertEqual(result(4,1).comparison,result(5).comparison)
        self.assertEqual(result(3,2).comparison,result(6).comparison)
        with self.assertRaises(ValueError):
            experiment.history(lesson,0,(5,30))
