"""Visible proof, intervention, scoped learning and regression of the held result."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from vibeweights.apprentice06l import Apprentice, understand
from vibeweights.induction06l import align
from vibeweights.link_de import parse
from vibeweights.link_weights import Links
from vibeweights.variants06v import VariantApprentice, VariantGrammar, compatible

ROOT = Path(__file__).resolve().parents[1]
A = "Beobachtung: In Nord wird das Paket Mira mit dem Zeichen Stern versehen."
B = "Beobachtung: In Süd wird Paket Jona mit dem Zeichen Mond versehen."
C = "In Tal wird Paket Bora mit dem Zeichen Herz versehen."
X = parse("In Nord trägt Paket Mira das Zeichen Stern.")
Y = parse("In Süd trägt Paket Jona das Zeichen Mond.")
Z = parse("In Tal trägt Paket Bora das Zeichen Herz.")


class VariantTest(unittest.TestCase):
    def setUp(self):
        self.facts = Links().revise(X).revise(Y)
        self.chat = VariantApprentice(self.facts)

    def test_atomic_pair_and_intervention(self):
        before = self.chat.dumps()
        self.chat.reply(A)
        draft = self.chat.reply(B)
        self.assertIn("Ja/Nein", draft)
        self.assertEqual(draft.count("[Name]"), 2)
        self.assertEqual(before, self.chat.dumps())
        self.chat.reply("Ja")
        self.assertEqual(len(self.chat.grammar.forms), 2)
        self.assertEqual(self.chat.model, self.facts)
        loaded = VariantApprentice.loads(self.chat.dumps())
        self.assertEqual(loaded.grammar.predict(C), Z)
        self.assertIn("Ja/Nein", loaded.reply(C))
        self.assertEqual(loaded.model, self.facts)
        loaded.reply("Ja")
        self.assertEqual(loaded.model, self.facts.revise(Z))
        loaded.reply("Vergiss Formulierung: " + C)
        self.assertEqual(loaded.reply("Ja"), "Widerrufen.")
        self.assertIsNone(loaded.grammar.predict(C))
        self.assertEqual(loaded.grammar.predict(A.split(": ", 1)[1]), X)
        self.assertEqual(loaded.model.current(Z), "Herz")
        self.assertEqual(understand(loaded.grammar, "In Nord trägt Paket Mira das Zeichen Stern.").result, X)

    def test_no_proposal_for_changed_roles_negation_or_bad_relation(self):
        for other in (B.replace("Paket Jona", "Paket Mond").replace("Zeichen Mond", "Zeichen Jona"),
                      B.replace("Zeichen", "Spielzeug"), B.replace("wird", "wird nicht"),
                      B.replace("Mond", "Stern"), B.replace("Süd", "Nord"),
                      B.replace("Jona", "Jona Jona"), B.replace("Paket", "Paket oder Tier")):
            chat = VariantApprentice(self.facts)
            before = chat.dumps()
            chat.reply(A)
            self.assertNotIn("Ja/Nein", chat.reply(other), other)
            chat.reply("Ja")
            self.assertEqual(chat.dumps(), before)

    def test_wrong_version_decline_cancel_and_read_only(self):
        before = self.chat.dumps()
        with self.assertRaises(ValueError):
            Apprentice.loads(before)
        with self.assertRaises(ValueError):
            VariantApprentice.loads(Apprentice(self.facts).dumps())
        for turns in ((A, B, "Nein"), (A, B, "Hilfe", "Ja"), (A, "Nein", B, "Ja")):
            chat = VariantApprentice.loads(before)
            for turn in turns:
                chat.reply(turn)
            self.assertEqual(before, chat.dumps())
        for state in ((), (A,), (A, B)):
            chat = VariantApprentice.loads(before)
            for turn in state:
                chat.reply(turn)
            restored = VariantApprentice.loads(chat.dumps(), frozen=True)
            for turn in ("Ja", A, B, "Ja"):
                self.assertNotIn("Ja/Nein", restored.reply(turn))
            self.assertEqual(before, restored.dumps())

    def test_no_global_stripping_or_role_swap(self):
        first = align(A.split(": ", 1)[1], X)
        second = align(B.split(": ", 1)[1], Y)
        self.assertTrue(compatible(first, second))
        swapped = align("In Süd wird Paket Mond mit dem Zeichen Jona versehen.", Y)
        self.assertFalse(compatible(first, swapped))
        self.assertIsNone(VariantGrammar([first]).predict(C))
        self.assertIsNone(VariantGrammar([second]).predict(C.replace("Paket", "Paket,")))

    def test_new_composition_requires_each_support_and_exact_separator(self):
        q = parse("Welches Zeichen trägt Paket Mira in Nord?")
        lines = ("Im Bezirk Nord: Welche Marke trägt die Sendung Mira?",
                 "Im Gebiet Nord: Welche Marke trägt die Sendung Mira?",
                 "Welche Marke trägt die Sendung Mira im Bezirk Nord?")
        g = VariantGrammar.fit([(s, q) for s in lines])
        novel = "Welche Marke trägt die Sendung Bora im Gebiet Tal?"
        result = g.read(novel)
        self.assertEqual(result.source, "composed")
        self.assertEqual(result.result, parse("Welches Zeichen trägt Paket Bora in Tal?"))
        self.assertIsNone(g.predict(novel.replace("im", ", im")))
        for line in lines:
            self.assertIsNone(g.forget(line).predict(novel))
        self.assertIsNone(VariantGrammar.loads(g.forget(novel).dumps()).predict(novel))

    def test_held_measurements_in_isolated_process(self):
        test = subprocess.run([sys.executable, "-I", "-S", "-X", "utf8",
                               str(ROOT / "scripts/trial_variants06v.py")],
                              capture_output=True, timeout=120)
        self.assertEqual(test.returncode, 1, test.stderr[-500:])
        data = json.loads(test.stdout)
        self.assertEqual(data, json.loads((ROOT / "docs/evidence/pt06v/third.json").read_bytes()))
        self.assertTrue(data["questions"]["passed"])
        self.assertFalse(data["variants"]["passed"])
