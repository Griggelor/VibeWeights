import unittest

from vibeweights.inquiry06n import Inquiry
from vibeweights.link_de import parse
from vibeweights.link_weights import Links
from vibeweights.variants06v import VariantApprentice

A = "Beobachtung: In Nord markiert Stern die Sendung Mira."
B = "Beobachtung: Jona bekommt im Gebiet Süd die Kennung Mond."
A2 = "Beobachtung: In Tal markiert Herz die Sendung Bora."
B2 = "Beobachtung: Lina bekommt im Gebiet West die Kennung Sonne."
FACTS = ("In Nord trägt Paket Mira das Zeichen Stern.",
         "In Süd trägt Paket Jona das Zeichen Mond.",
         "In Tal trägt Paket Bora das Zeichen Herz.",
         "In West trägt Paket Lina das Zeichen Sonne.")


class InquiryTest(unittest.TestCase):
    def setUp(self):
        facts = Links()
        for sentence in FACTS:
            facts = facts.revise(parse(sentence))
        self.chat = Inquiry(facts)

    def test_four_then_atomic_confirmation(self):
        before = self.chat.dumps()
        self.chat.reply(A)
        self.assertIn("erste Form", self.chat.reply(B))
        self.assertIn("zweite Form", self.chat.reply(A2))
        self.assertIn("Ja/Nein", self.chat.reply(B2))
        self.assertEqual(self.chat.dumps(), before)
        self.assertEqual(self.chat.reply("Ja"), "Gelernt.")
        self.assertEqual(len(self.chat.grammar.forms), 2)
        self.assertEqual(self.chat.model.dumps(), Inquiry.loads(before).model.dumps())
        self.assertEqual(self.chat.grammar.predict("Lina bekommt im Gebiet West die Kennung Sonne."), parse(FACTS[3]))

    def test_cancel_repetition_role_swap_restart(self):
        before = self.chat.dumps()
        for turns in ((A, B, "Nein", "Ja"), (A, B, A, "Ja"),
                      (A, B, A2.replace("Herz", "Bora").replace("Sendung Bora", "Sendung Herz"), "Ja"),
                      (A, B, A2, A2, "Ja"), (A, B, A2, B2, "Hilfe", "Ja")):
            chat = Inquiry.loads(before)
            for turn in turns:
                chat.reply(turn)
            self.assertEqual(chat.dumps(), before, turns)
        for turns in ((A,), (A, B), (A, B, A2), (A, B, A2, B2)):
            chat = Inquiry.loads(before)
            for turn in turns:
                chat.reply(turn)
            restored = Inquiry.loads(chat.dumps())
            restored.reply("Ja")
            self.assertEqual(restored.dumps(), before)

    def test_standard_pair_and_versions(self):
        a = "Beobachtung: In Nord wird das Paket Mira mit dem Zeichen Stern versehen."
        b = "Beobachtung: In Süd wird Paket Jona mit dem Zeichen Mond versehen."
        self.chat.reply(a)
        self.assertIn("Ja/Nein", self.chat.reply(b))
        self.assertEqual(self.chat.reply("Ja"), "Gelernt.")
        with self.assertRaises(ValueError):
            VariantApprentice.loads(self.chat.dumps())
        with self.assertRaises(ValueError):
            Inquiry.loads(VariantApprentice(self.chat.model).dumps())

    def test_model_change_and_frozen(self):
        for turns in ((A, B), (A, B, A2, B2)):
            chat = Inquiry(self.chat.model)
            for turn in turns:
                chat.reply(turn)
            chat.frozen = True
            chat.reply(A2 if len(turns) == 2 else "Ja")
            self.assertEqual(len(chat.grammar.forms), 0)
        chat = Inquiry(self.chat.model)
        chat.reply(A); chat.reply(B)
        chat.model = Links()
        chat.reply(A2)
        self.assertEqual(len(chat.grammar.forms), 0)

    def test_conflicting_relation_and_negation(self):
        before = self.chat.dumps()
        for b in (B.replace("bekommt", "bekommt nicht"),
                  "Beobachtung: In Süd hat Paket Jona die Farbe Mond."):
            chat = Inquiry.loads(before)
            chat.reply(A)
            self.assertNotIn("erste Form", chat.reply(b))
            chat.reply("Ja")
            self.assertEqual(chat.dumps(), before)


if __name__ == "__main__":
    unittest.main()
