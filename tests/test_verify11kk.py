"""KK independent proof boundary on invented comments and nine temporary files."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np


PATH = Path(__file__).resolve().parents[1] / 'docs/evidence/pt11/lease11kk/verify_kk.py'
AUDIT = runpy.run_path(str(PATH))
LABELS = (0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 15, 17, 18, 20, 25, 26)
HEAD = 'text,id,author,subreddit,link_id,parent_id,created_utc,rater_id,unclear,' + ','.join(
    'label' + str(i) for i in range(28)) + '\n'


def vote(uid, person, link, text, label, rater):
    bits = ','.join('1' if j == label else '0' for j in range(28))
    return f'{text},{uid},{person},_,{link},_,_,{rater},0,{bits}\n'


def fixture():
    # Order identities first, then attach known outcomes to each position.
    # Split the two ratings across files in reverse order.
    entries = [(0, 'old', 'old', 'clinc'), (0, 'old', 'old', 'bankone'),
               (0, 'old', 'old', 'banktwo'), (0, 'old', 'old', 'ignoredhome'),
               (0, 'old', 'old', 'red blue amber green white'), (0, 'old', 'old', '!!')]
    for j in range(368):
        for slot, label in enumerate(LABELS):
            x = f'lesson{slot}place{j}'
            if not (slot or j):
                entries.append((0, 'Special', 'anchor', 'birch spruce oak pear'))
                entries.extend([
                    (1, ' SPECIAL ', 'new', 'other'), (1, 'new', 'anchor', 'different'),
                    (1, 'a', 'b', 'pear oak spruce birch'),
                    (1, 'a', 'b', 'oak birch pear spruce lime')])
            else:
                entries.append((label, x, x, x))
    entries.append((26, 'Special', 'anchor', '!!'))  # full precedes all other exclusions
    keys = sorted(map(str, range(len(entries))), key=lambda k: sha256(('kk/'+k).encode()).digest())
    data = {name: b'{}' for name in ('domains.json', 'categories.json')}
    data['data_full.json'] = b'{"oos_val":[["clinc","unused"]]}'
    data['home.csv'] = b'status;answer\nIRR;ignoredhome\nOK;red blue amber green\n'
    data['train.csv'] = b'text,category\nbankone,a\n'
    data['test.csv'] = b'text,category\nbanktwo,b\n'
    for k in (1, 2):
        votes = [vote(uid, p, t, text, label, k)
                 for uid, (label, p, t, text) in zip(keys, entries, strict=True)]
        data[f'goemotions_{k}.csv'] = (HEAD + ''.join(votes[::1 if k == 1 else -1])).encode()
    data['goemotions_3.csv'] = HEAD.encode()
    return data


class Prefix(TestCase):
    def test_exact_jaccard_for_all_pairs(self):
        tiny = ('a', 'zz', 't', 'xxxx', 'bb', 'ccc', 'd', 'ff')
        sets = [set(vals) for n in range(1, 9) for vals in combinations(tiny, n)]
        for x in sets:
            index = AUDIT['PrefixIndex']()
            index.add(x)
            for y in sets:
                self.assertEqual(index.near(y), len(x & y) / len(x | y) >= .8)
        index = AUDIT['PrefixIndex']()
        index.add(list('abcdefghij'))
        self.assertTrue(index.near(list('cdefghijjjj')))
        self.assertFalse(index.near(list('defghijjjj')))
        with self.assertRaises(ValueError):
            index.near([])

    def test_votes_and_duplicate_detection(self):
        def read(lines):
            raw = {f'goemotions_{i}.csv': HEAD.encode() for i in (1, 2, 3)}
            raw['goemotions_2.csv'] += ''.join(lines).encode()
            return list(AUDIT['ballots'](raw))
        def row(rater, label=0, text='x'):
            return vote('id', ' User ', ' thread ', text, label, rater)
        self.assertEqual(read([row(1)]), [])
        self.assertEqual(read([row(1), row(2)]), [(0, 'user', 'thread', 'x')])
        self.assertEqual(read([row(1), row(2), row(3, 8), row(4, 8)]), [])
        with self.assertRaises(ValueError):
            read([row(1), row(1)])
        with self.assertRaises(ValueError):
            read([row(1), row(2, text='y')])


class Proof(TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        data = fixture()
        hashes = {k: sha256(v).hexdigest() for k, v in data.items()}
        for name, value in data.items():
            (cls.root / name).write_bytes(value)
        binding = patch.dict(AUDIT['FILES'], hashes)
        binding.start()
        cls.addClassCleanup(binding.stop)
        cls.expected = AUDIT['build'](cls.root)

    def test_boundaries_and_disjoint_counts(self):
        meta, train, exam = self.expected
        self.assertEqual((meta['previous'], meta['authors'], meta['threads']), (5, 5888, 5888))
        self.assertEqual(meta['excluded'], dict(full=1, exact=5, similar=2, source=2, empty=1))
        self.assertEqual(meta['labels'], list(LABELS))
        self.assertEqual(train.shape, (8, 16, 36, 2048))
        self.assertEqual(exam.shape, (8, 16, 10, 2048))
        self.assertEqual(train.dtype, np.dtype('<i2'))
        self.assertEqual(exam.dtype, np.dtype('<i2'))
        for school in range(8):
            for slot in range(16):
                for i, batch in [(0, train), (35, train), (36, exam), (45, exam)]:
                    terms = [f'lesson{slot}place{school*46+i}']
                    if not (school or slot or i):
                        terms = ['birch', 'spruce', 'oak', 'pear']
                    target = AUDIT['JZ']['JO']['encode'](terms)
                    self.assertTrue(np.array_equal(batch[school, slot, i if i < 36 else i-36], target))

    def test_canonical_record_and_every_tensor_checked(self):
        meta, train, exam = self.expected
        with TemporaryDirectory() as tmp:
            dst = Path(tmp)
            record = dst / 'kk.json'
            archive = dst / 'pools.npz'
            record.write_bytes(json.dumps(meta, sort_keys=True, separators=(',', ':')).encode()+b'\n')
            np.savez(archive, train=train, exam=exam)
            verify = AUDIT['verify']
            verify(record, self.root, dst)
            with patch.dict(verify.__globals__, {'build': lambda _: self.expected}):
                for name, original in [('train', train), ('exam', exam)]:
                    changed = original.copy()
                    changed[-1, -1, -1, -1] += 1
                    for bad in (changed, original.astype(np.uint16), original[:-1]):
                        fields = dict(train=train, exam=exam)
                        fields[name] = bad
                        np.savez(archive, **fields)
                        with self.assertRaisesRegex(ValueError, 'tensor mismatch'):
                            verify(record, self.root, dst)
                np.savez(archive, train=train, exam=exam, hidden=[])
                with self.assertRaisesRegex(ValueError, 'members'):
                    verify(record, self.root, dst)
                record.write_bytes(record.read_bytes().replace(b'"published":0', b'"published":false'))
                with self.assertRaisesRegex(ValueError, 'metadata'):
                    verify(record, self.root, dst)

    def test_every_source_bound_before_processing(self):
        for name in AUDIT['FILES']:
            with patch.dict(AUDIT['FILES'], {name: '0' * 64}), self.assertRaisesRegex(
                    ValueError, 'source digest'):
                AUDIT['build'](self.root)

    def test_shortage_blocks_unfilled_arrays(self):
        build = AUDIT['build']
        with patch.dict(build.__globals__, {'ballots': lambda _: []}), self.assertRaisesRegex(
                ValueError, 'incomplete'):
            build(self.root)
