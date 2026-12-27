"""Independent counterexamples for the small role-order learner."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from vibeweights.roles11dg import RoleReader


TRAIN = (("Amy assists Fred", "Amy", "assists", "Fred"),
         ("Fred is someone Amy helps", "Amy", "helps", "Fred"))


class Roles(unittest.TestCase):
    def test_masking_and_unknown_position(self):
        model = RoleReader.fit(iter(TRAIN))
        for names in (("Ann", "Anna"), ("Anna", "Ann")):
            for text in ("Ann gently pushes Anna", "Anna is the visitor Ann pushes"):
                self.assertEqual(model.read(text, names, "pushes"), ("Ann", "pushes", "Anna"))
                self.assertEqual(model.discover(text, names), ("Ann", "pushes", "Anna"))
            self.assertIsNone(model.read("The guest who pushes Anna is Ann", names, "pushes"))
        learned = RoleReader.fit(TRAIN + (("The one who hugs Kim is Jo", "Jo", "hugs", "Kim"),))
        self.assertEqual(learned.read("The guest who pushes Anna is Ann", names, "pushes"),
                         ("Ann", "pushes", "Anna"))

    def test_counterfactual_supervision_and_conflicts(self):
        # Deliberately reverse the teacher while keeping all words identical.
        reverse = ("Amy assists Fred", "Fred", "assists", "Amy")
        args = ("May trusts Max", ("Max", "May"), "trusts")
        self.assertEqual(RoleReader.fit([reverse]).read(*args), ("Max", "trusts", "May"))
        conflict = RoleReader.fit(TRAIN * 4 + (reverse,))
        self.assertIsNone(conflict.read(*args))
        self.assertIsNone(conflict.discover(*args[:2]))
        self.assertEqual(conflict.discover("Max is someone May trusts", args[1]),
                         ("May", "trusts", "Max"))

    def test_whole_words_only(self):
        model = RoleReader.fit(TRAIN)
        names = ("Ann", "Bo")
        for text in ("Anna helps Bo", "Ann helps Bob", "Ann helps Bo Bo", "Ann Ann helps Bo",
                     "Ann helps helps Bo", "Ann helps Bo!", "Ann  helps Bo", "Ann Bo"):
            self.assertIsNone(model.read(text, names, "helps"))
            self.assertIsNone(model.discover(text, names))
        for invalid in (("Ann", "Ann"), ("Ann",), ("Ann", "Bo", "Ed"), None):
            self.assertIsNone(model.read("Ann helps Bo", invalid, "helps"))
        self.assertIsNone(model.read("Ann helps Bo", names, "help"))
        for bad in ((), [("Ann helps Bo", "Anna", "helps", "Bo")],
                    [("Ann helps Bo", "Ann", "help", "Bo")]):
            with self.assertRaises(ValueError):
                RoleReader.fit(bad)

    def test_discovery_uses_training_only(self):
        names = ("Ann", "Bo")
        model = RoleReader.fit(TRAIN)
        self.assertIsNone(model.discover("Ann likes and follows Bo", names))
        self.assertIsNone(model.discover("Ann can follow Bo", names))
        # A previous context word ending in s is removed only after instruction.
        self.assertIsNone(model.discover("Ann always follows Bo", names))
        model = RoleReader.fit(TRAIN + (("Jo always calls Sue", "Jo", "calls", "Sue"),))
        self.assertEqual(model.discover("Ann always follows Bo", names), ("Ann", "follows", "Bo"))

    def test_detached_replay_and_integrity(self):
        blob = RoleReader.fit(TRAIN).pack()
        self.assertEqual(blob, RoleReader.fit(reversed(TRAIN)).pack())
        for token in (b"Amy", b"Fred", b"assists", b"helps"):
            self.assertNotIn(token, blob)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"roles"
            path.write_bytes(blob)
            digest = sha256(blob).hexdigest()
            with patch.object(RoleReader, "fit", side_effect=AssertionError):
                model = RoleReader.load(path, digest)
                self.assertEqual(model.pack(), blob)
                self.assertEqual(model.discover("Tom is someone Jim trusts", ("Jim", "Tom")),
                                 ("Jim", "trusts", "Tom"))
            with self.assertRaises(ValueError):
                RoleReader.load(path, "0"*64)
            for bad in (dict(masks=[0, True, 2]), dict(masks=[0, 1, 4]), dict(schema="later"),
                        dict(endings=[]), dict(background=["is", "is"])):
                altered = json.dumps(dict(json.loads(blob), **bad)).encode()
                path.write_bytes(altered)
                with self.assertRaises(ValueError):
                    RoleReader.load(path, sha256(altered).hexdigest())


if __name__ == "__main__":
    unittest.main()
