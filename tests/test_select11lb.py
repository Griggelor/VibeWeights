"""The LB route must be visible and the compiled result must survive withdrawal."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from scripts import select11lb as lb, select11ku as ku
from vibeweights import transfer11kn as kn

ROOT = Path(__file__).resolve().parents[1]
DEMO = runpy.run_path(str(ROOT/'docs/evidence/pt11/lease11kk/demo_ku.py'))


class Flexible(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.path = self.work/'local'
        self.bank = self.work/'source'
        self.out = self.work/'out'

    def inputs(self, counts, guests):
        def write(path, lines):
            path.write_bytes(b''.join(lb.io.wire(dict(label=str(i), text=t))+b'\n' for i,t in lines))
        write(self.path, [(i, f'item{i} word{i} school{x}') for i,n in enumerate(counts)
                          for x in range(n)])
        remote = self.work/'remote'
        write(remote, [(i, f'item{i} word{i} guest{i}') for i in range(guests)])
        self.bank.write_bytes(lb.jv.source(lb.jv.train(remote)[1]))

    def select(self, name='out', price=1):
        return lb.build(self.path, self.work/name, source=self.bank, price=price, lab=True)

    def test_equal_eight_matches_original_ku(self):
        DEMO['inputs'](self.work)
        self.bank.write_bytes(lb.jv.source(lb.jv.train(self.work/'remote')[1]))
        for price in (1,4):
            ref = ku.build(self.path,self.work/f'old{price}',source=self.bank,price=price,lab=True)
            result = self.select(f'new{price}',price)
            self.assertEqual(result['method'],ref['method'])
            self.assertFalse(result['extrapolation'])
            for file in ('head.jo','labels.json'):
                self.assertEqual((self.work/f'new{price}'/file).read_bytes(),
                                 (self.work/f'old{price}'/file).read_bytes())

    def test_class_count_and_new_support(self):
        for classes in (2,3,7,9,16):
            self.inputs([2]*classes,classes)
            result = self.select(str(classes))
            self.assertTrue(result['extrapolation'])
            self.assertEqual((result['classes'],result['route']),(classes,'kr'))
            self.assertEqual(len(lb.io.load(self.work/str(classes))[0]), classes)

    def test_unequal_and_odd_use_all_examples(self):
        for i,(sizes,guest) in enumerate([([2,4,3],3),([3,3,3],3),([4,4,4],5),([4,4,4],2)]):
            self.inputs(sizes,guest)
            report = self.select(str(i))
            self.assertEqual(report['route'],'kn')
            self.assertEqual(report['maximum'],max(sizes))
            rows = lb.jv.unpack(lb.io.unseal(self.bank.read_bytes(),lb.jv.SOURCE))
            expected = kn.project(kn.Local.train(self.path),{'donor':rows})[0]
            self.assertTrue(np.array_equal(lb.io.load(self.work/str(i))[0],expected))

    def test_nonpositive_cost_adjusted_use_abstains(self):
        self.inputs([4,2,4],3)
        local = kn.Local.train(self.path)
        rows = lb.jv.unpack(lb.io.unseal(self.bank.read_bytes(),lb.jv.SOURCE))
        prop = {'target':0,'row':'x','effects':[[0,0],[3,1],[4,1],[1,1],[0,2]]}
        with patch.object(kn,'estimate',return_value=({'proposals':[prop]},{'x':rows[0]})):
            self.assertFalse(np.array_equal(lb.rectangular(local,rows,1),local.own))
            self.assertTrue(np.array_equal(lb.rectangular(local,rows,4),local.own))

    def test_copy_and_insufficient_support(self):
        self.inputs([4,4,4],3)
        self.bank.write_bytes(lb.jv.source(lb.jv.train(self.path)[1][::-1]))
        with self.assertRaises(ValueError):
            self.select()
        self.inputs([1,3],4)
        with self.assertRaises(ValueError):
            self.select()
        self.assertFalse(self.out.exists())

    def test_repeat_or_reorder_cannot_create_support(self):
        self.inputs([2]*4,4)
        a = lb.jv.unpack(lb.io.unseal(self.bank.read_bytes(),lb.jv.SOURCE))
        self.bank.write_bytes(lb.jv.source(np.stack([*a[:3],a[0]])))
        self.assertEqual(self.select()['route'],'kn')
        self.bank.write_bytes(lb.jv.source(a[:3]))
        self.select('unique')
        self.assertEqual((self.out/'head.jo').read_bytes(),(self.work/'unique/head.jo').read_bytes())

    def test_cli_and_detached_withdrawal(self):
        self.inputs([2]*5,5)
        def run(*extra):
            return subprocess.run([sys.executable,'-I','-B','-W','error',lb.__file__,
                                   self.path,self.out,'--lab','--price','1',*extra],
                                  cwd=self.work,capture_output=True,timeout=60)
        for args in [('--lab',),('--price','4'),('--source','private-absent')]:
            p = run(*args)
            self.assertNotEqual(p.returncode,0)
            self.assertNotIn(b'private-',p.stderr)
            self.assertFalse(self.out.exists())
        p = run('--source',self.bank)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout)['route'],'kr')
        self.assertIn(b'KR',p.stderr)
        self.bank.unlink()
        self.out = self.work/'withdrawn'
        self.assertEqual(json.loads(run().stdout)['route'],'local')
        self.assertEqual((self.out/'head.jo').read_bytes(),lb.io.JO['pack'](lb.jv.train(self.path)[1]))
        self.assertNotEqual(run().returncode,0)

    def test_conservative_product_bound_is_not_a_class_limit(self):
        for count in (63,64,65):
            self.inputs([2]*count,count)
            row = self.select(str(count))
            self.assertEqual((row['classes'],row['route']),(count,'kr'))
            self.assertEqual(lb.io.load(self.work/str(count))[0].shape,(count,2048))
