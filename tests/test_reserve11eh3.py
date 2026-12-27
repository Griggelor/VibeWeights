"""Integrity checks for the blinded PT11EH3 input."""
import json
from pathlib import Path
from unittest import TestCase

from scripts import contextmore11eh2 as more
from scripts import reserve11eh3 as blind
from scripts import worlds11eh as base
from vibeweights.reader11dm import _HAZARDS


class BlindScenesTest(TestCase):
    def test_inventory_and_export(self):
        self.assertIsInstance(blind.BLIND, tuple)
        self.assertEqual(len(blind.BLIND), 2)
        for group in (*blind.BLIND, blind.OPEN):
            self.assertIsInstance(group, tuple)
            self.assertEqual(len(group), 16 if group is blind.OPEN else 12)
        scenes = sum(blind.BLIND, ()) + blind.OPEN
        self.assertEqual(len(set(scenes)), 40)
        path = Path(blind.__file__).with_name('probes11eh3.json')
        self.assertEqual(json.loads(path.read_text(encoding='utf8')), sorted(scenes))
        forbidden = set(base.CUES + base.TERMS) | _HAZARDS
        for scene in scenes:
            self.assertRegex(scene, r'\A[a-z]+(?: [a-z]+)+\Z')
            self.assertFalse(forbidden.intersection(scene.split()))

    def test_freshness(self):
        previous = sum(base.TRAIN + base.RESERVE + more.EXTRA + more.NEW, ())
        previous += base.OPEN + more.NEUTRAL
        self.assertFalse(set(previous).intersection(blind.OPEN))
        common = set('the a an with at in for beneath'.split())
        old = set(' '.join(previous).split()) - common
        names = set('theatre theater football soccer club'.split())
        for scene in sum(blind.BLIND, ()):
            self.assertEqual((old | names).intersection(scene.split()), set())
        for index, scene in enumerate(blind.OPEN):
            self.assertEqual(bool(old.intersection(scene.split())), index in (0, 1, 4, 5))
