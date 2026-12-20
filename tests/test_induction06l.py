"""Causal interventions on the learned construction itself, not just its answer."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from vibeweights.apprentice06l import Apprentice, understand
from vibeweights.induction06l import Grammar, align, _combine, _transport, tokens
from vibeweights.lesson_de import Lesson
from vibeweights.lesson_weights import canonical
from vibeweights.link_de import parse

ROOT = Path(__file__).resolve().parents[1]
A = "Im Gebiet Ost kennzeichnet Rubin die Sendung Klara."
B = "Im Gebiet Ost markiert Rubin die Sendung Klara."
C = "Die Sendung Klara kennzeichnet Rubin im Gebiet Ost."
NEW = "Die Sendung Jans markiert Grün im Gebiet West."
TARGET = "In Ost trägt Paket Klara das Zeichen Rubin."
ALTERNATIVE = "In Ost hat Paket Klara die Farbe Rubin."


def teach(chat, phrase, meaning=TARGET, prefix="Formulierung"):
    chat.reply(f"{prefix}: " + phrase)
    proposal = chat.reply("Bedeutung: " + meaning)
    if "Ja/Nein" not in proposal or chat.reply("Ja") != "Gelernt.":
        raise AssertionError(proposal)


class Induction(unittest.TestCase):
    def test_role_permutation_and_missing_support(self):
        for meaning, kind in ((TARGET, "sign"), (ALTERNATIVE, "color")):
            pairs = [(line, parse(meaning)) for line in (A, B, C)]
            state = Grammar.fit(pairs)
            out = Lesson("teach", "West", kind, "Jans", "Grün")
            self.assertEqual(state.read(NEW).source, "composed")
            self.assertEqual(state.predict(NEW), out)
            self.assertEqual(len(state.read(NEW).evidence), 3)
            self.assertEqual(Grammar.fit(reversed(pairs)).dumps(), state.dumps())
            self.assertEqual(Grammar.loads(state.dumps()).predict(NEW), out)
            self.assertIsNone(state.predict(NEW, combine=False))
            for line in (A, B, C):
                self.assertIsNone(state.forget(line).predict(NEW))
            self.assertIsNone(Grammar.loads(state.forget(NEW).dumps()).predict(NEW))
            self.assertEqual(state.forget(NEW).teach(NEW, out).predict(NEW), out)
            for raw in (b"rubin", b"klara", b"ost", b"jans"):
                self.assertNotIn(raw, state.dumps().lower())

    def test_role_order_is_learned(self):
        q = parse(TARGET)
        alt = Lesson("teach", "Ost", "sign", "Rubin", "Klara")
        ordinary = Grammar.fit([(A, q)])
        switched = Grammar.fit([(A, alt)])
        new = "Im Gebiet Nord kennzeichnet Blau die Sendung Lia."
        self.assertEqual(ordinary.predict(new), Lesson("teach", "Nord", "sign", "Lia", "Blau"))
        self.assertEqual(switched.predict(new), Lesson("teach", "Nord", "sign", "Blau", "Lia"))
        with self.assertRaises(ValueError):
            ordinary.teach(A, alt)
        self.assertEqual(ordinary.teach(A, alt, replace=True).dumps(), switched.dumps())

    def test_fixed_form_not_redefined_and_conflicts_do_not_vote(self):
        first = Grammar.fit([(A, parse(TARGET))])
        # Two different templates can bind the same surface differently.
        second = "Im Gebiet Ost kennzeichnet Rubin die Quelle Klara."
        extra = Lesson("teach", "Ost", "color", "Quelle", "Rubin")
        other = first.teach(second, extra)
        both = "Im Gebiet Ost kennzeichnet Rubin die Sendung Klara."
        self.assertEqual(other.read(both).source, "ambiguous")
        chat = Apprentice(grammar=other)
        self.assertNotIn("Ja/Nein", chat.reply(both))
        chat.reply("Ja")
        self.assertEqual(chat.model, Apprentice().model)
        chat.reply("Formulierung: " + TARGET)
        self.assertNotIn("Ja/Nein", chat.reply("Bedeutung: " + ALTERNATIVE))
        self.assertEqual(understand(chat.grammar, TARGET).result, parse(TARGET))

    def test_reject_ambiguous_values_and_dangerous_tokens(self):
        for bad in (A.replace("Rubin", "Klara"), A.replace("Klara", "sie"),
                    A + " Nein.", A + "\nJa", A.replace("Rubin", "nicht Rubin"),
                    A.replace("Rubin", "Rubin oder Saphir"), A.replace("Klara", "Klara Klara"),
                    A.replace("Ost", "West"), A.replace("Ost", "Ost\u200b"),
                    "Wort " * 80 + A):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                align(bad, parse(TARGET))
        self.assertEqual(tokens("Ähre in SU\u0308D?"), ("ähre", "in", "süd", "?"))
        self.assertNotEqual(tokens("Maße"), tokens("Masse"))

    def test_ambiguous_movement_and_edit_boundaries(self):
        base = tuple("abc")
        self.assertIsNone(_transport(tuple("abca"), tuple("aacb"), ((0, 1, ("d",)),)))
        self.assertIsNone(_combine(base, tuple("axbc"), ((1, 1, ("x",)),),
                                  tuple("ayc"), ((1, 2, ("y",)),)))

    def test_explicit_correction_refusal_new_language_never_teaches_facts(self):
        chat = Apprentice()
        teach(chat, A)
        original = chat.dumps()
        chat.reply("Formulierung: " + A)
        self.assertNotIn("Ja/Nein", chat.reply("Bedeutung: " + ALTERNATIVE))
        chat.reply("Ja")
        self.assertEqual(chat.dumps(), original)
        teach(chat, A, ALTERNATIVE, "Ändere Formulierung")
        self.assertEqual(chat.grammar.predict(A), parse(ALTERNATIVE))
        self.assertEqual(chat.model, Apprentice().model)
        self.assertIn("Ja/Nein", chat.reply(A))
        chat.reply("Nein")
        self.assertEqual(chat.model, Apprentice().model)

    def test_unknown_then_ground_and_just_confirmed_restatement(self):
        chat = Apprentice()
        self.assertIn("Bedeutung", chat.reply(A))
        self.assertIn("Ja/Nein", chat.reply("Bedeutung: " + TARGET))
        self.assertEqual(chat.reply("Ja"), "Gelernt.")
        self.assertEqual(chat.model, Apprentice().model)
        chat.reply(TARGET)
        chat.reply("Ja")
        before = chat.model
        fresh = Apprentice.loads(chat.dumps())
        self.assertNotIn("Ja/Nein", fresh.reply("Anders gesagt: " + B))
        self.assertIn("Ja/Nein", chat.reply("Anders gesagt: " + B))
        chat.reply("Ja")
        self.assertEqual(chat.grammar.predict(B), parse(TARGET))
        self.assertEqual(chat.model, before)
        self.assertNotIn("Ja/Nein", chat.reply("Anders gesagt: " + C))

    def test_transient_dialogue_not_persisted(self):
        chat = Apprentice()
        original = chat.dumps()
        chat.reply("Formulierung: " + A)
        self.assertEqual(chat.dumps(), original)
        chat.reply("Bedeutung: " + TARGET)
        self.assertEqual(chat.dumps(), original)
        chat.reply("eine andere Anweisung")
        chat.reply("Ja")
        self.assertEqual(chat.dumps(), original)
        teach(chat, A)
        readonly = Apprentice.loads(chat.dumps(), frozen=True)
        for text in (A, "Vergiss Formulierung: " + A, "Formulierung: " + B, "Bedeutung: " + TARGET):
            self.assertNotIn("Ja/Nein", readonly.reply(text))
            readonly.reply("Ja")
            self.assertEqual(readonly.dumps(), chat.dumps())

    def test_semantically_invalid_archive_even_with_updated_checksum(self):
        raw = Grammar.fit([(A, parse(TARGET))]).dumps()
        value = json.loads(raw)
        form = value["grammar"]["forms"][0][2]
        form[form.index("@world")] = "@key"
        value["sha256"] = sha256(canonical(value["grammar"])).hexdigest()
        with self.assertRaises(ValueError):
            Grammar.loads(canonical(value) + b"\n")

    def test_cold_cli_learning_and_isolated_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            def call(args, lines):
                result = subprocess.run(
                    [sys.executable, "-I", "-S", "-X", "utf8", "-c",
                     "import sys; sys.path.insert(0,sys.argv.pop(1)); "
                     "from vibeweights.apprentice06l import main; main()",
                     str(ROOT / "src"), *args], input="\n".join(lines + ["Ende", ""]),
                    encoding="utf-8", cwd=tmp, capture_output=True, check=True, timeout=30)
                self.assertFalse(result.stderr)
                return result.stdout.splitlines()

            call(["--save", "a.json"], [turn for s in (A, B, C)
                                         for turn in ("Formulierung: " + s, "Bedeutung: " + TARGET, "Ja")])
            q = "Welches Zeichen trägt Paket Jans in West?"
            out = call(["--resume", "a.json", "--save", "b.json"], [NEW, "Ja", q])
            self.assertEqual(out[-2:], ["Gelernt.", "Grün"])
            self.assertEqual(call(["--model", "a.json"], [q]), ["Unbekannt."])
            self.assertEqual(call(["--model", "b.json"], [q]), ["Grün"])
            self.assertNotIn("Ja/Nein", call(["--model", "a.json"], [NEW])[0])
