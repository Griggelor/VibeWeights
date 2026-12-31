"""KC transition invariants and real process boundaries on synthetic inputs."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from vibeweights import revision11kc as kc
from vibeweights import transfer11jv as jv
from vibeweights import deploy11jv as io

CLI = Path(__file__).resolve().parents[1]/'scripts/revision11kc.py'


class RevisionTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for key, words in [('own', ['blue', 'red']), ('flip', ['red', 'blue']),
                           ('A', ['blue sky', 'red ruby']), ('A2', ['blue lake', 'red fire']),
                           ('B', ['cyan', 'scarlet']), ('more', ['blue sea', 'red apple']),
                           ('three', ['blue', 'red', 'green'])]:
            path = self.root/key
            path.write_bytes(b''.join(io.wire(dict(label=str(i), text=w))+b'\n'
                                      for i, w in enumerate(words)))
            receiver = jv.Receiver(*jv.train(path), {})
            receiver.save(self.root/(key+'.state'))
            (self.root/(key+'.jv')).write_bytes(jv.source(receiver.own))
        self.base = kc.Revision.init(self.root/'own.state')

    def put(self, state, line, package, restore=False):
        token = state.status().get(line, {}).get('token', 'new')
        return state.put(line, token, self.root/(package+'.jv'), same_classes=True, restore=restore)

    def test_revision_and_clean_restore(self):
        a = self.put(self.base, 'A', 'A')
        both = self.put(a, 'B', 'B')
        token = a.status()['A']['token']
        revised = both.put('A', token, self.root/'A2.jv', same_classes=True)
        self.assertEqual(revised.status()['B'], both.status()['B'])
        fresh = self.put(self.put(self.base, 'B', 'B'), 'A', 'A2')
        self.assertEqual(revised.receiver().data(), fresh.receiver().data())
        with self.assertRaises(ValueError):
            self.put(revised, 'A', 'A')
        restored = self.put(revised, 'A', 'A', restore=True)
        self.assertEqual(restored.receiver().data(), both.receiver().data())
        self.assertNotEqual(token, restored.status()['A']['token'])
        with self.assertRaises(ValueError):
            restored.drop('A', token)

    def test_no_alias_or_reordered_copy(self):
        a = self.put(self.base, 'A', 'A')
        bank = jv.Receiver.load(self.root/'A.state').own
        changed = io.seal(jv.SOURCE, jv.payload(bank, anonymous=False))
        if changed == jv.source(bank):
            changed = io.seal(jv.SOURCE, jv.payload(bank[::-1], anonymous=False))
        self.assertNotEqual(changed, jv.source(bank))
        (self.root/'reverse.jv').write_bytes(changed)
        for name, packet in [('A','A'), ('alias','A'), ('alias','reverse'), ('alias','flip')]:
            with self.subTest(name=name, packet=packet), self.assertRaises(kc.CopyError):
                self.put(a, name, packet)
        withdrawn = a.drop('A', a.status()['A']['token'])
        with self.assertRaises(kc.CopyError):
            self.put(withdrawn, 'alias', 'A')
        with self.assertRaises(ValueError):
            withdrawn.drop('A', withdrawn.status()['A']['token'])
        with self.assertRaises(ValueError):
            withdrawn.put('A', 'new', self.root/'A2.jv', same_classes=True)
        self.assertEqual(self.put(withdrawn, 'A', 'A', True).receiver().data(), a.receiver().data())

    def test_restore_requires_ordered_local_labels(self):
        self.assertEqual((self.root/'own.jv').read_bytes(), (self.root/'flip.jv').read_bytes())
        newer = self.base.retrain(self.base.status()['local']['token'], self.root/'more')
        token = newer.status()['local']['token']
        with self.assertRaises(ValueError):
            newer.retrain(token, self.root/'flip', restore=True)
        self.assertEqual(newer.retrain(token, self.root/'own', restore=True).receiver().data(),
                         self.base.receiver().data())

    def test_closed_classes_and_names(self):
        for name, flag, packet in [('A', False, 'A'), ('local', True, 'A'),
                                   ('A', True, 'three'), ('', True, 'A'), ('A', 1, 'A')]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.base.put(name, 'new', self.root/(packet+'.jv'), same_classes=flag)
        with self.assertRaises(ValueError):
            self.base.retrain(self.base.status()['local']['token'], self.root/'three')
        with self.assertRaises(ValueError):
            self.put(self.base, 'A', 'A', restore=True)
        self.put(self.base, 'A', 'A').receiver().save(self.root/'joint')
        with self.assertRaises(ValueError):
            kc.Revision.init(self.root/'joint')

    def test_resealed_invalid_states(self):
        state = self.put(self.put(self.base, 'A', 'A'), 'A', 'A2')
        state.save(self.root/'state')
        blob = (self.root/'state').read_bytes()
        for corruption in ('prior', 'omission', 'action', 'order', 'content', 'label', 'retired'):
            data = io.unseal(blob, kc.FORMAT)
            events, raw = data['events'], data['receiver']
            if corruption == 'prior':
                events[-1][1] = 'new'
            elif corruption == 'omission':
                events.pop()
            elif corruption == 'action':
                events[-1][2] = 'restore'
            elif corruption == 'order':
                raw['own'] = jv.Receiver.load(self.root/'flip.state').data()['own']
            elif corruption == 'label':
                raw['names'] = ['1', '2']
            elif corruption == 'content':
                raw['sources'].clear()
            else:
                raw['sources'][events[1][3]] = io.unseal((self.root/'A.jv').read_bytes(), jv.SOURCE)
            with self.subTest(corruption=corruption), self.assertRaises(ValueError):
                kc.Revision(io.seal(kc.FORMAT, data))

    def cli(self, *args, expected=0):
        proc = subprocess.run([sys.executable, '-I', '-B', '-W', 'error', CLI, *args],
                              cwd=self.root, capture_output=True, timeout=30)
        if expected is None:
            return proc.returncode
        self.assertEqual(proc.returncode, expected, proc.stderr)
        return proc.stdout

    def test_cli_fresh_process_and_race(self):
        run = self.cli
        run('init', 'own.state', 'start')
        put = ('put', 'start', 'A', 'new', 'A.jv', 'next')
        run(*put, expected=2)
        run(*put, '--same', expected=2)
        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(pool.map(lambda _: run(*put, '--same-classes', expected=None), range(2)))
        self.assertEqual(sorted(codes), [0, 1])
        run('put', 'next', 'B', 'new', 'A.jv', 'bad', '--same-classes', expected=3)
        run('drop', 'next', 'A', 'new', 'bad', expected=1)
        self.assertFalse((self.root/'bad').exists())
        token = json.loads(run('status', 'next'))['A']['token']
        run('drop', 'next', 'A', token, 'end')
        run('snapshot', 'end', 'rebuilt')
        self.assertEqual((self.root/'rebuilt').read_bytes(), (self.root/'own.state').read_bytes())
        run('compile', 'end', 'folder')
        (self.root/'query').write_bytes(b'{"text":"blue"}\n')
        self.assertEqual(io.predict(self.root/'folder', self.root/'query'), b'{"label":"0"}\n')

    def test_cli_changes_and_rollbacks_after_restart(self):
        run = self.cli
        run('init', 'own.state', 'start')
        run('put', 'start', 'A', 'new', 'A.jv', 'one', '--same-classes')
        run('put', 'one', 'B', 'new', 'B.jv', 'two', '--same-classes')
        old = json.loads(run('status', 'one'))
        run('put', 'two', 'A', old['A']['token'], 'A2.jv', 'revision3', '--same-classes')
        run('retrain', 'revision3', old['local']['token'], 'more', 'four')
        current = json.loads(run('status', 'four'))
        run('put', 'four', 'A', current['A']['token'], 'A.jv', 'no',
            '--same-classes', expected=1)
        self.assertFalse((self.root/'no').exists())
        run('put', 'four', 'A', current['A']['token'], 'A.jv', 'five',
            '--same-classes', '--restore')
        run('retrain', 'five', current['local']['token'], 'own', 'six', '--restore')
        run('snapshot', 'two', 'expected')
        run('snapshot', 'six', 'actual')
        self.assertEqual((self.root/'expected').read_bytes(), (self.root/'actual').read_bytes())
        self.assertNotEqual(run('status', 'two'), run('status', 'six'))

    def test_failed_inputs_leave_no_result(self):
        for name, packet in [('broken', b'{'), ('truncated', (self.root/'A.jv').read_bytes()[:-2])]:
            (self.root/(name+'.jv')).write_bytes(packet)
            with self.assertRaises(ValueError):
                self.put(self.base, 'A', name)
        self.assertEqual(self.base.receiver().data(), jv.Receiver.load(self.root/'own.state').data())
