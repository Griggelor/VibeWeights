"""Counterfactual inputs and isolation for PT06N."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import unittest

from vibeweights.induction06l import tokens
from vibeweights.perception06n import Sensor, contrast

ROOT = Path(__file__).resolve().parents[1]
A = "Was zeigt die Marke der Sendung Mira im Gebiet Nord neben der Tönung?"
B = "Was zeigt die Marke der Sendung Jona im Gebiet Süd neben der Tönung?"
C = "Was zeigt die Tönung der Sendung Mira im Gebiet Nord neben der Marke?"
D = "Was zeigt die Tönung der Sendung Jona im Gebiet Süd neben der Marke?"


class Perception(unittest.TestCase):
    def test_order_survives_anonymisation(self):
        sensor = Sensor.fit([D,A,C,B])
        self.assertEqual(sensor.dumps(), Sensor.fit([A,B,C,D]).dumps())
        self.assertEqual(sensor.width, 3)
        self.assertEqual(Counter(tokens(A)), Counter(tokens(C)))
        self.assertNotEqual(sensor.impulse(A), sensor.impulse(C))
        self.assertEqual(sensor.impulse(A), sensor.impulse(B))
        self.assertEqual(sensor.impulse(C), sensor.impulse(D))
        self.assertEqual(Sensor.loads(sensor.dumps()).impulse(A.replace("Mira","Anna")), sensor.impulse(A))
        for word in ("Nord", "Süd", "Mira", "Jona"):
            self.assertNotIn(word.lower(), sensor.dumps().decode())

    def test_ambiguity_unknown_negation_and_repetition(self):
        sensor = Sensor.fit([A,B])
        for question in (C, A.replace("Marke", "Größe"), A.replace("zeigt","zeigt nicht"),
                         A.replace("Mira","Nord"), A[:-1], "", A+"\nJa"):
            self.assertEqual(sensor.impulse(question), [0.,1.])
        ambiguous = Sensor((("*", "von", "*", "gilt", "?"),
                            ("*", "von", "dora", "*", "?")))
        self.assertEqual(ambiguous.impulse("Lia von Dora gilt?"), [0.,0.,1.])
        for pair in ((A,A),(A,C),(A,A.replace("Mira","Jona")), (A,B[:-1])):
            with self.assertRaises(ValueError):
                contrast(*pair)
        with self.assertRaises(ValueError):
            Sensor.loads(sensor.dumps()+b" ")
        with self.assertRaises(ValueError):
            Sensor.fit([A]*129)

    def test_inquiry_reproduces_held_effects(self):
        run = subprocess.run([sys.executable, "-I", "-S", "-X", "utf8",
                              str(ROOT/"scripts/trial_inquiry06n.py")],
                             check=True, capture_output=True, timeout=90)
        d = json.loads(run.stdout)
        self.assertTrue(d["passed"])
        self.assertEqual(d, json.loads((ROOT/"docs/evidence/pt06n/inquiry_scores.json").read_bytes()))
