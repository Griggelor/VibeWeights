"""Independent contract tests for the PT06L language and fact dialogue."""
import unittest

from vibeweights.apprentice06l import Apprentice


class TestApprentice(unittest.TestCase):
    @staticmethod
    def teach(chat, sentence):
        proposal = chat.reply(sentence)
        if "Ja/Nein" not in proposal:
            raise AssertionError(proposal)
        chat.reply("Ja")

    @staticmethod
    def phrase(chat, wording, meaning):
        chat.reply(f"Formulierung: {wording}")
        proposal = chat.reply(f"Bedeutung: {meaning}")
        if "Ja/Nein" not in proposal:
            raise AssertionError(proposal)
        return proposal

    def test_phrase_training_is_separate_from_facts_and_questions_work_in_both_domains(self):
        chat = Apprentice()
        # Two complete PT05 paths, using fresh names and a fresh world.
        for sentence in (
            "In Süd hat Paket Orla die Farbe Türkis.",
            "In Süd führt Türkis im Expressversand nach Weimar.",
            "In Süd hat Tier Nemi das Futter Alge.",
            "In Süd führt Alge am Abend zu Runa.",
        ):
            self.teach(chat, sentence)

        before = chat.model.dumps()
        self.phrase(
            chat,
            "In Süd lotst Farbton Türkis per Eilweg nach Weimar.",
            "In Süd führt Türkis im Expressversand nach Weimar.",
        )
        chat.reply("Ja")
        self.assertEqual(chat.model.dumps(), before)

        # A question mapping returns the exact target without a fact proposal.
        self.phrase(
            chat,
            "Welches Ziel erreicht Alge bei Abenddienst in Süd?",
            "Wohin führt Alge am Abend in Süd?",
        )
        chat.reply("Ja")
        answer = chat.reply("Welches Ziel erreicht Alge bei Abenddienst in Süd?")
        self.assertEqual(answer, "Runa")
        fresh = Apprentice.loads(chat.dumps())
        self.assertEqual(
            fresh.reply("Welches Ziel erreicht Alge bei Abenddienst in Süd?"), "Runa"
        )

    def test_new_assertion_is_proposed_then_yes_teaches_only_the_fact(self):
        chat = Apprentice()
        wording = "In Süd lotst Farbton Bernsteingelb per Eilweg nach Naumburg."
        mapped = "In Süd führt Bernsteingelb im Expressversand nach Naumburg."
        self.phrase(chat, wording, mapped)
        self.assertEqual(chat.reply("Ja"), "Gelernt.")
        before_fact = chat.model.dumps()

        proposal = chat.reply(wording)
        self.assertIn("Ja/Nein", proposal)
        self.assertEqual(chat.model.dumps(), before_fact)
        self.assertEqual(chat.reply("Ja"), "Gelernt.")
        self.assertNotEqual(chat.model.dumps(), before_fact)
        self.assertEqual(
            chat.reply("Wohin führt Bernsteingelb im Expressversand in Süd?"),
            "Naumburg",
        )

    def test_existing_pt06_sentence_forms_still_work(self):
        chat = Apprentice()
        proposal = chat.reply("In Süd hat Paket Tilda die Farbe Zimt.")
        self.assertIn("Ja/Nein", proposal)
        self.assertEqual(chat.reply("Ja"), "Gelernt.")
        self.assertEqual(chat.reply("Welche Farbe hat Paket Tilda in Süd?"), "Zimt")

    def test_no_rejects_both_fact_and_language_proposals(self):
        chat = Apprentice()
        original = chat.model.dumps()
        self.phrase(
            chat,
            "In Süd befördert Farbton Opal per Eilweg nach Xanten.",
            "In Süd führt Opal im Expressversand nach Xanten.",
        )
        chat.reply("Nein")
        self.assertEqual(chat.model.dumps(), original)

        self.assertIn("Ja/Nein", chat.reply("In Süd führt Opal im Expressversand nach Xanten."))
        chat.reply("Nein")
        self.assertEqual(chat.model.dumps(), original)

    def test_interactive_correction_does_not_change_facts_until_confirmed(self):
        chat = Apprentice()
        self.teach(chat, "In Süd hat Paket Vela die Farbe Kupfer.")
        self.teach(chat, "In Süd hat Paket Vela die Farbe Koralle.")
        # Re-teaching the address must be presented as a change and is reversible.
        before = chat.model.dumps()
        proposal = chat.reply("In Süd hat Paket Vela die Farbe Indigo.")
        self.assertIn("Ja/Nein", proposal)
        self.assertEqual(chat.model.dumps(), before)
        chat.reply("Nein")
        self.assertEqual(chat.model.dumps(), before)
        self.assertEqual(chat.reply("Welche Farbe hat Paket Vela in Süd?"), "Koralle")

    def test_unknown_world_names_and_unsafe_roles_are_not_guessed_or_leaked(self):
        chat = Apprentice()
        self.teach(chat, "In Süd hat Paket Liora die Farbe Salbei.")
        self.teach(chat, "In Süd führt Salbei im Standardversand nach Zeitz.")
        unknown = chat.reply("Wohin führt Salbei im Standardversand in Nord?")
        self.assertNotIn("Zeitz", unknown)
        self.assertNotIn("Süd", unknown)

        for sentence in (
            "In Süd führt Salbei nicht im Standardversand nach Zeitz.",
            "In Süd führt Salbei im Standardversand oder Expressversand nach Zeitz.",
            "In Süd führt Salbei im Standardversand nach Zeitz und Zittau.",
            "In Süd führt Salbei im Standardversand zu Salbei.",
        ):
            with self.subTest(sentence=sentence):
                before = chat.model.dumps()
                reply = chat.reply(sentence)
                self.assertNotIn("Ja/Nein", reply)
                self.assertEqual(chat.model.dumps(), before)

        before = chat.model.dumps()
        chat.reply("Formulierung: In Süd lotst Zinnober den Zinnober per Eilweg nach Xanten.")
        ambiguous = chat.reply("Bedeutung: In Süd führt Bernstein im Expressversand nach Xanten.")
        self.assertNotIn("Ja/Nein", ambiguous)
        self.assertEqual(chat.model.dumps(), before)

    def test_near_names_remain_distinct_and_fresh_instance_restores_teaching(self):
        chat = Apprentice()
        self.teach(chat, "In Süd hat Paket Mira die Farbe Safran.")
        self.teach(chat, "In Süd hat Paket Miro die Farbe Flieder.")
        self.teach(chat, "In Süd führt Safran im Expressversand nach Zossen.")
        self.teach(chat, "In Süd führt Flieder im Expressversand nach Usedom.")
        fresh = Apprentice.loads(chat.dumps())
        self.assertEqual(
            fresh.reply("Wohin führt Safran im Expressversand in Süd?"), "Zossen"
        )
        self.assertEqual(
            fresh.reply("Wohin führt Flieder im Expressversand in Süd?"), "Usedom"
        )
        self.assertNotEqual(fresh.reply("Wohin führt Mirra im Expressversand in Süd?"), "Zossen")
        self.assertNotEqual(fresh.reply("Wohin führt Mirra im Expressversand in Süd?"), "Usedom")

    def test_confirmed_wording_withdrawal_keeps_the_canonical_fact_and_round_trips(self):
        chat = Apprentice()
        canonical = "In Süd führt Bernstein im Expressversand nach Xanten."
        wording = "In Süd lotst Farbton Bernstein per Eilweg nach Xanten."
        self.teach(chat, canonical)
        self.phrase(chat, wording, canonical)
        chat.reply("Ja")
        before_withdrawal = chat.model.dumps()
        self.assertIn("Ja/Nein", chat.reply(wording.replace("Bernstein", "Zinnober")))
        chat.reply("Nein")

        proposal = chat.reply("Vergiss Formulierung: " + wording)
        self.assertIn("Ja/Nein", proposal)
        self.assertEqual(chat.model.dumps(), before_withdrawal)
        chat.reply("Ja")
        self.assertEqual(
            chat.reply("Wohin führt Bernstein im Expressversand in Süd?"), "Xanten"
        )
        after_withdrawal = chat.model.dumps()
        no_longer_mapped = chat.reply(wording.replace("Bernstein", "Zinnober"))
        self.assertNotIn("Ja/Nein", no_longer_mapped)
        self.assertEqual(chat.model.dumps(), after_withdrawal)
        fresh = Apprentice.loads(chat.dumps())
        self.assertEqual(
            fresh.reply("Wohin führt Bernstein im Expressversand in Süd?"), "Xanten"
        )

    def test_corrupt_state_is_rejected(self):
        with self.assertRaises(ValueError):
            Apprentice.loads(b"not a saved Apprentice model")


if __name__ == "__main__":
    unittest.main()
