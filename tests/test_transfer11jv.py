from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from scripts import intent11jo as jo
from vibeweights import portable11jo as portable
from vibeweights import transfer11jv as jv

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT/'scripts/transfer11jv.py'
BASE = (('blue cobalt', 'Blau'), ('red ruby', 'Rot'))
DONOR = (('red', 'Source-A'), ('blue', 'Source-Z'))


class Local(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.write('own', BASE)
        self.other = self.write('other', DONOR)
        self.q = self.write('questions', [('red', None), ('blue', None)])

    def write(self, name, rows):
        path = self.root/name
        with path.open('w', encoding='utf-8') as f:
            for x, y in rows:
                obj = dict(text=x) if y is None else dict(text=x, label=y)
                print(json.dumps(obj, ensure_ascii=False), file=f)
        return path

    def cli(self, *args, fail=False):
        result = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', str(CLI), *args],
                                capture_output=True, cwd=self.root, timeout=30)
        self.assertEqual(result.returncode == 0, not fail, result.stderr)
        if fail:
            self.assertFalse(result.stdout)
        return result.stdout

    def test_entire_cli_lifecycle_without_training_imports(self):
        self.cli('train', 'own', 'a')
        self.cli('train', 'other', 'b')
        key = self.cli('export', 'b', 'packet').decode().strip()
        self.cli('add', 'a', 'packet', 'missing', fail=True)
        self.assertFalse((self.root/'missing').exists())
        self.cli('add', 'a', 'packet', 'c', '--same-classes')
        self.assertEqual(self.cli('list', 'c').splitlines(), [key.encode('ascii')])
        self.cli('compile', 'c', 'run')
        self.assertEqual(set(p.name for p in (self.root/'run').iterdir()), {'head.jo', 'labels.json'})
        expected = b'{"label":"Rot"}\n{"label":"Blau"}\n'
        self.assertEqual(self.cli('predict', 'run', 'questions'), expected)
        self.write('more', BASE+(('blue sky', 'Blau'), ('red cherry', 'Rot')))
        self.cli('retrain', 'c', 'more', 'd')
        self.cli('compile', 'd', 'new')
        self.assertNotEqual((self.root/'run/head.jo').read_bytes(), (self.root/'new/head.jo').read_bytes())
        self.cli('remove', 'd', key, 'clean')
        self.cli('train', 'more', 'expected')
        self.assertEqual((self.root/'clean').read_bytes(), (self.root/'expected').read_bytes())
        self.cli('compile', 'clean', 'clean_head')
        self.cli('compile', 'expected', 'expected_head')
        self.assertEqual((self.root/'clean_head/head.jo').read_bytes(),
                         (self.root/'expected_head/head.jo').read_bytes())
        # Deploy just two source modules without any training package or state.
        with tempfile.TemporaryDirectory() as isolated:
            folder = Path(isolated)
            for filename in ('deploy11jv.py', 'portable11jo.py'):
                shutil.copyfile(ROOT/'src/vibeweights'/filename, folder/filename)
            shutil.copytree(self.root/'run', folder/'deploy')
            shutil.copyfile(self.q, folder/'input')
            self.assertEqual(subprocess.check_output([sys.executable, '-B', '-I', '-W', 'error',
                                                      'deploy11jv.py', 'deploy', 'input'],
                                                     cwd=folder, timeout=30), expected)

    def test_unicode_paths_and_class_table(self):
        path = self.write('Anfragen für Test 1', [('red ruby','Rötlich'),('blue sky','Türkis')])
        self.cli('train',path.name,'eigener Stand')
        self.cli('compile','eigener Stand','Ordner für Köpfe')
        self.write('Prüfung', [('red ruby',None), ('blue sky',None)])
        out = self.cli('predict','Ordner für Köpfe','Prüfung')
        self.assertEqual([json.loads(r) for r in out.splitlines()],
                         [{'label':'Rötlich'},{'label':'Türkis'}])

    def test_encoding_matches_jo(self):
        for text in ('Änderung 321?', 'blue SKY blue', 'turn ON 123', "can't see it"):
            np.testing.assert_array_equal(jv.io.encode(text), jo.encode(jo.tokens(text)))

    def test_anonymous_export_and_duplicate_identity(self):
        a = jv.Receiver(*jv.train(self.base), {})
        b = jv.Receiver(*jv.train(self.other), {})
        p = self.root/'source'
        p.write_bytes(jv.source(b.own))
        self.assertNotIn(b'Source-A', p.read_bytes())
        self.assertNotIn(b'Source-Z', p.read_bytes())
        self.assertEqual(jv.source(b.own[::-1]), p.read_bytes())
        with self.assertRaises(ValueError):
            a.add(p, same_classes=False)
        with self.assertRaises(ValueError):
            b.add(p, same_classes=True)
        c = a.add(p, same_classes=True)
        self.assertEqual(jv.source(c.own), jv.source(a.own))
        np.testing.assert_array_equal(c.combine(), a.own+b.own[::-1])
        for rows in (b.own, b.own[::-1]):
            p.write_bytes(jv.io.seal(jv.SOURCE, jv.payload(rows, anonymous=False)))
            self.assertEqual(a.add(p, same_classes=True).data(), c.data())
            with self.assertRaises(ValueError):
                c.add(p, same_classes=True)
        with self.assertRaises(ValueError):
            c.retrain(self.write('copy', [('blue', 'Blau'), ('red', 'Rot')]))

    def test_two_sources_order_and_withdrawal(self):
        root = jv.Receiver(*jv.train(self.base), {})
        files = []
        for i, rows in enumerate((DONOR, (('blue sky', 'A'), ('red cherry', 'B')))):
            names, bank = jv.train(self.write(f'input{i}', rows))
            path = self.root/f'donor{i}'
            path.write_bytes(jv.source(bank))
            files.append(path)

        def attach(paths):
            state = root
            for p in paths:
                state = state.add(p, same_classes=True)
            return state

        full = attach(files)
        self.assertEqual(full.data(), attach(files[::-1]).data())
        reduced = full.remove(jv.io.digest(files[0].read_bytes()))
        np.testing.assert_array_equal(reduced.combine(), attach(files[1:]).combine())
        with self.assertRaises(ValueError):
            reduced.remove(jv.io.digest(files[0].read_bytes()))
        np.testing.assert_array_equal(reduced.remove(jv.io.digest(files[1].read_bytes())).combine(), root.own)

    def test_recompute_links_for_new_local_weights(self):
        a = jv.Receiver(*jv.train(self.base), {})
        p = self.root/'packet'
        _, own = jv.train(self.other)
        p.write_bytes(jv.source(own))
        attached = a.add(p, same_classes=True)
        changed = attached.retrain(self.write('swap', [('red ruby', 'Blau'), ('blue cobalt', 'Rot')]))
        np.testing.assert_array_equal(changed.combine(), attached.combine()[::-1])
        with self.assertRaises(ValueError):
            attached.retrain(self.other)

    def test_input_contract(self):
        for rows in ((), BASE[:1], BASE+(('cobalt blue', 'Blau'),),
                     BASE+(('cobalt blue', 'Rot'),), (('', 'Y'), ('x', 'X')), (('x', ' '), ('y', 'Y'))):
            with self.assertRaises(ValueError):
                jv.train(self.write('bad', rows))
        path = self.root/'bad'
        for raw in (b'\xff', b'{"text":"private","text":"z","label":"A"}', b'null', b'{}', b'\n'):
            path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError, '^ungültige Eingabe in Zeile 1$'):
                jv.train(path)
        with self.assertRaises(ValueError):
            jv.io.read(self.base, training=False)

    def test_no_overwrite_even_concurrent(self):
        path = self.root/'destination'

        def write(data):
            try:
                jv.fresh(path, data)
                return data
            except FileExistsError:
                return None

        with ThreadPoolExecutor(2) as pool:
            outcomes = list(pool.map(write, (b'first', b'second')))
        self.assertEqual(outcomes.count(None), 1)
        self.assertEqual(path.read_bytes(), next(v for v in outcomes if v is not None))
        self.cli('train', 'own', 'destination', fail=True)
        self.assertEqual(path.read_bytes(), next(v for v in outcomes if v is not None))

    def test_foreign_edited_or_unbound_packages(self):
        a = jv.Receiver(*jv.train(self.base), {})
        p = self.root/'packet'
        a.save(p)
        with self.assertRaises(FileExistsError):
            a.save(p)
        with self.assertRaises(ValueError):
            a.add(p, same_classes=True)
        p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaises(ValueError):
            jv.Receiver.load(p)
        for bank in (np.zeros((2, 2048), int), np.eye(3, 2048, dtype=np.int64)*32768,
                     np.eye(2, 32, dtype=np.int64)*32768, np.eye(2, 2048, dtype=np.int64)*1000):
            p.write_bytes(jv.io.seal(jv.SOURCE, jv.b64encode(portable.pack(bank)).decode()))
            with self.assertRaises(ValueError):
                a.add(p, same_classes=True)
        state = a.data()
        state['sources'] = {'bad': jv.payload(a.own, anonymous=True)}
        p.write_bytes(jv.io.seal(jv.STATE, state))
        with self.assertRaises(ValueError):
            jv.Receiver.load(p)

    def test_deployment_mismatch_and_partial_delivery(self):
        a = jv.Receiver(*jv.train(self.base), {})
        folder = self.root/'run'
        a.compile(folder)
        with self.assertRaises(FileExistsError):
            a.compile(folder)
        self.assertEqual((folder/'head.jo').read_bytes(), portable.pack(a.own))
        (folder/'head.jo').write_bytes(portable.pack(a.own[::-1]))
        with self.assertRaises(ValueError):
            jv.io.load(folder)
        (folder/'labels.json').unlink()
        with self.assertRaises(FileNotFoundError):
            jv.io.load(folder)
        with patch.object(jv.os, 'link', side_effect=OSError):
            with self.assertRaises(OSError):
                a.save(self.root/'failed')
        self.assertFalse((self.root/'failed').exists())

    def test_unequal_real_counts_and_balanced_compatibility(self):
        for rows in (BASE, BASE+(('blue sea', 'Blau'),),
                     BASE+(('blue sea', 'Blau'), ('red cherry', 'Rot'))):
            names, weights = jv.train(self.write('learning', rows))
            x = np.stack([jv.io.encode(text) for text, _ in rows]).astype(float)
            y = np.array([[int(k == label) for k in names] for _, label in rows])
            # Independent feature-space solution for this sparse design.
            used = np.any(x != 0, axis=0)
            z = x[:, used]
            expected = np.zeros_like(weights)
            penalty = np.mean(np.sum(z*z, axis=1))
            expected[:, used] = np.rint(1e9*np.linalg.solve(
                z.T@z+penalty*np.eye(z.shape[1]), z.T@y).T).astype(np.int64)
            np.testing.assert_array_equal(weights, jv.jo.unit(expected))
            if len(rows) % 2 == 0:
                groups = np.array([[jv.io.encode(text) for text, label in rows if label == k] for k in names])
                np.testing.assert_array_equal(weights, jv.jo.unit(jv.jo.ridge(groups)))
            reversed_names, again = jv.train(self.write('reverse', rows[::-1]))
            self.assertEqual(names, reversed_names)
            np.testing.assert_array_equal(again, weights)
