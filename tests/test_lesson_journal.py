from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from vibeweights.abi import ContractError
from vibeweights.lesson_chat import Classroom
from vibeweights.lesson_journal import open_journal
from vibeweights.lesson_weights import Expert
from vibeweights.lesson_de import parse


class JournalClass(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "lessons.sqlite"

    def test_revision_and_standalone(self):
        ask = "Wohin geht Paket Mira in Süd?"
        with open_journal(self.path, "alice") as journal:
            c = Classroom(journal=journal)
            for lesson in ("In Süd trägt Paket Mira das Zeichen Stern.",
                           "In Süd gehen Pakete mit Stern nach Berlin.",
                           "In Nord gehen Pakete mit Stern nach Mainz."):
                self.assertIn("Ja/Nein", c.reply(lesson))
                self.assertEqual(c.reply("Ja"), "Gelernt.")
            saved = c.model.dumps()
            self.assertEqual(c.reply(ask), "Berlin")
            c.reply("In Süd gehen Pakete mit Stern nach Kiel.")
            c.reply("Nein")
            self.assertEqual(c.model.dumps(), saved)
        with open_journal(self.path, "alice") as journal:
            c = Classroom(journal=journal)
            self.assertEqual(c.reply(ask), "Berlin")
            c.reply("In Süd gehen Pakete mit Stern nach Bonn.")
            c.reply("Ja")
            self.assertEqual(c.reply(ask), "Bonn")
            c.reply("Vergiss das Ziel für Stern in Süd.")
            c.reply("Ja")
            self.assertEqual(c.reply(ask), "Unbekannt.")
            self.assertEqual(c.reply("Wohin gehen Pakete mit Stern in Nord?"), "Mainz")
        with open_journal(self.path, "alice") as journal:
            c = Classroom(journal=journal)
            self.assertEqual(c.reply(ask), "Unbekannt.")
            c.reply("In Süd gehen Pakete mit Stern nach Köln.")
            c.reply("Ja")
            self.assertEqual(c.reply(ask), "Köln")
        # Previous independent exports do not receive subsequent revocations.
        self.assertEqual(Expert.loads(saved).answer(parse(ask)), "Berlin")
        with self.assertRaises(ContractError):
            with open_journal(self.path, "bob"):
                self.fail("different journal owner")

    def test_racing_confirmation(self):
        with open_journal(self.path, "alice") as left, open_journal(self.path, "alice") as right:
            a, b = Classroom(journal=left), Classroom(journal=right)
            a.reply("In Nord trägt Paket Mira das Zeichen Stern.")
            b.reply("In Nord trägt Paket Mira das Zeichen Kreis.")
            b.reply("Ja")
            with self.assertRaises(ContractError):
                a.reply("Ja")
            self.assertEqual(a.reply("Welches Zeichen trägt Paket Mira in Nord?"), "Kreis")
            self.assertEqual(a.model.dumps(), b.model.dumps())
