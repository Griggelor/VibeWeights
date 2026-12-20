"""Independent observations, factual isolation and reproducible held measurements."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from vibeweights.apprentice06l import Apprentice
from vibeweights.context06l import Observation, candidates
from vibeweights.link_de import parse
from vibeweights.link_weights import Links

ROOT = Path(__file__).resolve().parents[1]
A = "Beobachtung: Im Gebiet Nord kennzeichnet Stern die Sendung Mira."
B = "Beobachtung: Im Gebiet Süd kennzeichnet Mond die Sendung Jona."
C = "Im Gebiet Ost kennzeichnet Blatt die Sendung Jule."
N = parse("In Nord trägt Paket Mira das Zeichen Stern.")
S = parse("In Süd trägt Paket Jona das Zeichen Mond.")
X = parse("In Nord hat Paket Mira die Farbe Stern.")
Y = parse("In Süd hat Paket Jona die Farbe Mond.")


def init(*facts):
    model = Links()
    for item in facts:
        model = model.revise(item)
    return Apprentice(model)


class Grounded(unittest.TestCase):
    def test_decisive_observation_alone_changes_kind(self):
        for last, kind in ((S, "sign"), (Y, "color")):
            chat = init(N, X, last)
            facts = chat.model.dumps()
            self.assertNotIn("Ja/Nein", chat.reply(A))
            self.assertIn("Ja/Nein", chat.reply(B))
            self.assertEqual(len(chat.grammar.forms), 0)
            self.assertEqual(chat.reply("Ja"), "Gelernt.")
            self.assertEqual(chat.model.dumps(), facts)
            loaded = Apprentice.loads(chat.dumps())
            self.assertEqual(loaded.grammar.predict(C).kind, kind)
            self.assertIn("Ja/Nein", loaded.reply(C))
            loaded.reply("Nein")
            self.assertEqual(loaded.model.dumps(), facts)

    def test_clashing_situations_no_approval(self):
        for facts in ((N, X, S, Y), (N, Y), (), (N,)):
            chat = init(*facts)
            before = chat.dumps()
            chat.reply(A)
            self.assertNotIn("Ja/Nein", chat.reply(B))
            chat.reply("Ja")
            self.assertEqual(before, chat.dumps())

    def test_question_requires_known_answers(self):
        chat = init(N, S)
        one = "Beobachtung mit Antwort Stern: Welche Marke hat die Sendung Mira im Gebiet Nord?"
        two = "Beobachtung mit Antwort Mond: Welche Marke hat die Sendung Jona im Gebiet Süd?"
        chat.reply(one)
        self.assertNotIn("Ja/Nein", chat.reply(two.replace("Mond", "Segel")))
        chat.reply(one)
        self.assertIn("Ja/Nein", chat.reply(two))
        chat.reply("Ja")
        self.assertEqual(chat.reply("Welche Marke hat die Sendung Jona im Gebiet Süd?"), "Mond")
        self.assertEqual(chat.reply("Welche Marke hat die Sendung Jona im Gebiet Nord?"), "Unbekannt.")

    def test_no_state_survives_without_yes(self):
        for tail in (["Nein", B, "Ja"], [B, "Nein", "Ja"], ["Ja", "Ja"],
                     [B, "Stand", "Ja"], [B.replace("Mond", "vielleicht Mond"), "Ja"],
                     [B.replace("Süd", "Nord"), "Ja"], [B.replace("Mond", "sie"), "Ja"]):
            chat = init(N, S)
            before = chat.dumps()
            for item in [A, *tail]:
                chat.reply(item)
            self.assertEqual(before, chat.dumps())
        for turns in ((A,), (A, B)):
            chat = init(N, S)
            for item in turns:
                chat.reply(item)
            fresh = Apprentice.loads(chat.dumps())
            fresh.reply("Ja")
            self.assertEqual(len(fresh.grammar.forms), 0)
            frozen = Apprentice.loads(chat.dumps(), frozen=True)
            for item in (A, B, "Ja"):
                self.assertNotIn("Ja/Nein", frozen.reply(item))
            self.assertEqual(frozen.dumps(), chat.dumps())

    def test_contrasts_and_unknown_pairs(self):
        obs_a, obs_b = map(Observation.from_turn, (A, B))
        self.assertEqual(len(candidates(init(N, S, X, Y).model, obs_a, obs_b)), 2)
        self.assertFalse(candidates(init(N, S).model, obs_a, obs_a))
        self.assertFalse(candidates(init(N, S).model, obs_a,
                                    Observation.from_turn(B.replace("Mond", "Jona"))))
        with self.assertRaises(ValueError):
            Observation.from_turn(A.replace("kennzeichnet", "kennzeichnet nicht"))

    def test_archived_evaluations(self):
        checks = [("trial_language06l", [], "replay", 0), ("effects06l", [], "replay_effects", 0),
                  ("trial_language06l", ["final"], "final_scores", 1),
                  ("effects06l", ["final"], "final_effects", 0),
                  ("context_trial06l", [], "context_scores", 0),
                  ("profile06l", [], "profile", 0)]
        for script, args, expected, code in checks:
            with self.subTest(script=script, expected=expected):
                proc = subprocess.run(
                    [sys.executable, "-I", "-S", "-X", "utf8", str(ROOT / "scripts" / (script + ".py")), *args],
                    capture_output=True, timeout=120)
                self.assertEqual(proc.returncode, code, proc.stderr[-1000:])
                archive = ROOT / "docs/evidence/pt06l" / (expected + ".json")
                self.assertEqual(json.loads(proc.stdout), json.loads(archive.read_bytes()))
