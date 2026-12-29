"""Cross-policy budget and HB→HS boundary, independent of the SQL replay."""
from itertools import product
import json
from pathlib import Path
from unittest import TestCase

from scripts import classroom11hb as hb
from vibeweights.continuity11hc import Account
from vibeweights.classroom11hs import bind


class ContinuityGuard(TestCase):
    def test_rollover_never_spends_an_unowned_coin(self):
        for first in range(13):
            account = Account().advance('hk',first,1)
            for second,third in product(('hc','hk','share'),repeat=2):
                spent = account.limit(second)
                rest = account.advance(second,spent,1)
                self.assertGreaterEqual(rest.left,0)
                final = rest.limit(third)
                self.assertLessEqual(first+spent+final,12)
                self.assertEqual(rest.advance(third,final,1).left,12)
        with self.assertRaises(ValueError):
            Account().advance('hk',11,0).advance('hc',4,0)

    def test_incomplete_windows_and_modified_inputs(self):
        raw = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/transfer11gz/classroom11hb.json').read_bytes()
        report = json.loads(raw)
        receipts = tuple(hb.receipts(report))
        self.assertEqual(len(bind(report,receipts)),1152)
        for n in (1,5,6,12,276,287):
            bad = dict(report,rows=report['rows'][:n])
            with self.subTest(n=n),self.assertRaises(ValueError):
                bind(bad,receipts[:4*n])
        with self.assertRaises(ValueError):
            bind(dict(report,development=True),receipts)
        report['rows'][0],report['rows'][1] = report['rows'][1],report['rows'][0]
        with self.assertRaises(ValueError):
            bind(report,receipts)
