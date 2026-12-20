"""Dialogue safety and replay. The recorded first measurements remain failures."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from vibeweights.dialogue06 import Tutor
from vibeweights.link_chat import Classroom, UNKNOWN
from vibeweights.link_weights import Links

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs/evidence/pt06"


class TestTutor(unittest.TestCase):
    def test_clarify_all_roles_without_assuming_the_last_world(self):
        chat = Tutor()
        for text, question, target in (
            ("Das Paket Ada trägt das Zeichen Krone.", "Welches Zeichen hat Paket Ada?", "Krone"),
            ("Das Paket Ada ist rot.", "Welche Farbe hat Paket Ada?", "Rot"),
            ("Rot führt im Standardversand nach Kiel.", "Wohin führt Rot im Standardversand?", "Kiel"),
            ("Im Expressversand führt Rot nach Duisburg.", "Wohin führt Rot im Expressversand?", "Duisburg"),
            ("Das Tier Ada frisst Heu.", "Was frisst das Tier Ada?", "Heu"),
            ("Tier Ada spielt mit Seil.", "Womit spielt Tier Ada?", "Seil"),
            ("Am Morgen führt Seil zu Eva.", "Zu wem führt Seil am Morgen?", "Eva"),
            ("Seil führt am Abend zu Ida.", "Wohin führt Seil am Abend?", "Ida"),
        ):
            with self.subTest(text=text):
                before = chat.model.dumps()
                self.assertIn("Welt", chat.reply(text))
                self.assertIsNone(chat.pending)
                proposal = chat.reply("In Süd.")
                for word in ("Süd", target, "Ja/Nein"):
                    self.assertIn(word, proposal)
                self.assertEqual(before, chat.model.dumps())
                self.assertEqual(chat.reply("Ja"), "Gelernt.")
                for world, answer in (("Nord", UNKNOWN), ("Süd", target)):
                    self.assertIn("Welt", chat.reply(question))
                    self.assertEqual(chat.reply(world), answer)
        self.assertIn("Welt", chat.reply("Vergiss die Farbe von Paket Ada."))
        self.assertIn("Rot", chat.reply("Süd"))
        self.assertEqual(chat.reply("Ja"), "Widerrufen.")
        self.assertEqual(chat.reply("Welche Farbe hat Paket Ada in Süd?"), UNKNOWN)

    def test_each_new_world_is_a_new_choice(self):
        chat = Tutor()
        for w, v in (("Nord", "Mond"), ("Süd", "Stern")):
            for name in ("Mira", "Mia"):
                self.assertIn("Ja/Nein", chat.reply(f"In {w} trägt Paket {name} das Zeichen {v}."))
                self.assertEqual(chat.reply("Ja"), "Gelernt.")
        chat.reply("Korrektur: Das Paket Mia trägt das Zeichen Krone.")
        self.assertIn("von Mond auf Krone", chat.reply("Nord"))
        self.assertEqual(chat.reply("Ja"), "Gelernt.")
        fresh = Tutor(Links.loads(chat.model.dumps()))
        for w, a, b in (("Nord", "Mond", "Krone"), ("Süd", "Stern", "Stern")):
            self.assertEqual(fresh.reply(f"Welches Zeichen hat Paket Mira in {w}?"), a)
            self.assertEqual(fresh.reply(f"Welches Zeichen hat Paket Mia in {w}?"), b)

    def test_unsafe_inputs_and_stale_confirmation(self):
        for phrase in ("In Nord trägt Paket Mira kein Zeichen.", "In Nord trägt sie das Zeichen Ring.",
                       "Paket Mira trägt in Nord und Süd das Zeichen Mond.",
                       "In Nord trägt Paket Mira das Zeichen Mond oder Stern.",
                       "In Nord hat Tier Fina das Spielzeug nicht.",
                       "Sag mir, in Nord hat Tier Fina das Spielzeug Ball.",
                       "In Nord hat Paket Mira die Farbe Rot?", "In Nord ist Paket Mira schwer.",
                       "In Nord hat Paket Mira die Farbe sie.", "In Süd trägt Paket Dieses das Zeichen Mond.",
                       "In Süd trägt Paket Mira das Zeichen Sonne. Ja", "Ja\nJa", "Nord oder Süd", "Nein", "Ja."):
            for prefix in ([], ["Paket Ria hat die Farbe Rot."],
                           ["In Süd hat Paket Ria die Farbe Rot."]):
                with self.subTest(phrase=phrase, prefix=prefix):
                    chat = Tutor()
                    for text in prefix:
                        chat.reply(text)
                    before = chat.model.dumps()
                    chat.reply(phrase)
                    chat.reply("Ja")
                    self.assertIsNone(chat.pending)
                    self.assertIsNone(chat.clarification)
                    self.assertEqual(chat.model.dumps(), before)

    def test_prompt_refuses_implicit_carry_over(self):
        chat = Tutor()
        chat.reply("Paket Mira hat die Farbe Blau.")
        fresh = Tutor(Links.loads(chat.model.dumps()))
        fresh.reply("Nord")
        fresh.reply("Ja")
        self.assertEqual(fresh.reply("Welche Farbe hat Paket Mira in Nord?"), UNKNOWN)
        chat.reply("Nord")
        chat.reply("In Süd hat Paket Mira die Farbe Gelb.")
        chat.reply("Ja")
        self.assertEqual(chat.model, Classroom().model)

    def test_first_results_and_current_replays(self):
        for command, first, replay, counts in (
            ("trial_dialogue06", "first", "replay", (2, 3, 3)),
            ("holdout06", "holdout", "holdout_replay", (8, 5, 5)),
        ):
            with self.subTest(command=command):
                initial = json.loads((DOCS / (first + ".json")).read_bytes())
                self.assertFalse(initial["bestanden"])
                observed = tuple(initial["kategorien"][c]["bestanden"]
                                 for c in ("Aussage", "Beispiel", "Frage"))
                self.assertEqual(observed, counts)
                actual = subprocess.check_output(
                    [sys.executable, "-X", "utf8", str(ROOT / "scripts" / (command + ".py"))],
                    timeout=90)
                data = json.loads(actual)
                self.assertTrue(data["bestanden"])
                self.assertEqual(data, json.loads((DOCS / (replay + ".json")).read_bytes()))
