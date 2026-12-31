"""KS allocation, including a complete synthetic KK replay and two new disjoint panels."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from scripts import pools11ks as ks


OWN = (0, 1, 3, 4, 7, 10, 15, 18)
FOREIGN = (2, 5, 6, 9, 17, 20, 25, 26)
HISTORY = ['first red blue yellow', '***']


def fresh_text(k, pos):
    if (k, pos) == (0, 0):
        return 'river forest bird leaf'
    return f'kslesson{k}item{pos}'


def candidates():
    for k in sorted(OWN + FOREIGN):
        for i in range(368):
            key = f'old{k}item{i}'
            text = 'old summer ice water' if not (k or i) else key
            yield k, key, key, text
        if k == 0:
            # KK-0 is full. A one-pass extension would accidentally take an
            # author of a *later* KK-1 or alter the frozen KK acceptance.
            yield 0, 'old1item0', 'unseen', 'premature'
    yield 0, 'unused', 'old1item1', 'new'
    yield 0, 'unused', 'unused', '***'
    yield 0, 'unused', 'unused', 'yellow first blue red'
    yield 0, 'unused', 'unused', 'yellow first blue red tree'
    yield 0, 'unused', 'unused', 'summer old water ice'
    yield 0, 'unused', 'unused', 'summer old water ice snow'
    for k in OWN + FOREIGN:
        for i in range(576 if k in OWN else 160):
            key = f'new{k}item{i}'
            yield k, key, key, fresh_text(k, i)
        if k == 0:
            # The next label is foreign. All four blocks are global in KS.
            yield 2, 'new0item0', 'new-thread', 'new-user'
            yield 2, 'new-user', 'new0item1', 'another'
            yield 2, 'ok', 'ok', 'forest leaf river bird'
            yield 2, 'ok', 'ok', 'forest leaf river bird sun'
        yield k, 'old0item0', 'old0item0', '!!!'  # quota precedes source and empty


class Pools(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record, _, _ = ks.kk.allocate(HISTORY, candidates())

    def replay(self, record, entries=candidates):
        raw = ks.kk.jo.wire(record) + b'\n'
        digest = sha256(raw).hexdigest()
        with TemporaryDirectory() as work:
            folder = Path(work)
            inventory = folder/'kk.json'
            inventory.write_bytes(raw)
            with patch.object(ks, 'INVENTORY', inventory), patch.object(ks, 'KK', digest), \
                    patch.object(ks.kk, 'previous', return_value=iter(HISTORY)), \
                    patch.object(ks.kk, 'comments', return_value=entries()) as source:
                result = ks.build(folder)
                source.assert_called_once_with(folder)
                return result

    def test_complete_replay_and_every_exported_vector(self):
        manifest, own, foreign = self.replay(self.record)
        self.assertEqual(manifest, dict(
            kk=sha256(ks.kk.jo.wire(self.record)+b'\n').hexdigest(),
            own=sha256(own.tobytes()).hexdigest(), foreign=sha256(foreign.tobytes()).hexdigest(),
            authors=11776, threads=11776,
            excluded=dict(full=16, source=5892, exact=3, similar=3, empty=1)))
        seen = set()
        for result, labels, size in [(own, OWN, 36), (foreign, FOREIGN, 10)]:
            self.assertEqual(result.shape, (16, 8, size, 2048))
            self.assertEqual(result.dtype, np.dtype('<i2'))
            self.assertTrue(result.flags.c_contiguous)
            for s, school in enumerate(result):
                for label, block in zip(labels, school, strict=True):
                    for j, vector in enumerate(block):
                        text = fresh_text(label, s*size+j)
                        expected = ks.kk.jo.encode(text.split())
                        self.assertTrue(np.array_equal(vector, expected))
                        seen.add(sha256(vector.tobytes()).digest())
        self.assertEqual(len(seen), 5888)

    def test_real_inventory_is_pinned_before_inputs(self):
        self.assertEqual(sha256(ks.INVENTORY.read_bytes()).hexdigest(), ks.KK)
        with patch.object(ks, 'KK', '0'*64), patch.object(ks.kk, 'previous') as read, \
                self.assertRaisesRegex(ValueError, 'inventory'):
            ks.build('unused')
        read.assert_not_called()

    def test_replay_checks_both_panels_and_prior_counters(self):
        for bad in (dict(train='a'*64), dict(exam='b'*64), dict(excluded={'full': 0})):
            with self.subTest(field=next(iter(bad))), self.assertRaisesRegex(ValueError, 'tensors'):
                self.replay({**self.record, **bad})

    def test_coverage_cannot_borrow_from_another_label(self):
        def short():
            for k, author, thread, text in candidates():
                # Keep the KK totals and exclusions unchanged, but invalidate
                # one new foreign item after its KK label was already full.
                yield k, author, thread, '!!!' if author == 'new26item159' else text
        with self.assertRaisesRegex(ValueError, '26: 1'):
            self.replay(self.record, short)
        with self.assertRaisesRegex(ValueError, '0: 368'):
            self.replay(self.record, lambda: iter(()))
