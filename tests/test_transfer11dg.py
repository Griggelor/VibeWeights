"""Role readings, surface constraints and novelty against the previous forms."""
from collections import Counter
from itertools import chain
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import paraphrases11df as df
import relations11cz as cz
import transfer11dg as speech
import utterances11dg as earlier


class Transfer(unittest.TestCase):
    def test_inventory_and_position_coverage(self):
        verbs = [v for group in df.TOPICS for v in group[1:]]
        verbs.extend(v for group in cz.TRAIN + cz.TEST for v in group[2:4])
        verbs.extend(v for group in df.AMBIGUOUS for v in group)
        for verb in sorted(set(verbs)):
            args = ("Ann", verb, "Anna")
            seen = set(chain(earlier.teach(*args), earlier.holdout(*args)))
            for group in (speech.lessons, speech.fresh):
                lines = group(*args)
                self.assertIsInstance(lines, tuple)
                self.assertEqual(len(lines), 8)
                slots = Counter()
                for text in lines:
                    self.assertRegex(text, r"^[A-Za-z]+( [A-Za-z]+)*$")
                    words = text.split()
                    self.assertLessEqual(len(words), 18)
                    self.assertTrue({"no", "not", "never"}.isdisjoint(words))
                    for token in args:
                        self.assertEqual(words.count(token), 1)
                    slots[sum(words.index(name) < words.index(verb) for name in ("Ann", "Anna"))] += 1
                    self.assertNotIn(text, seen)
                    seen.add(text)
                for position in range(3):
                    self.assertGreaterEqual(slots[position], 2)
            self.assertEqual(len(seen), 28)

    def test_role_exchange(self):
        swap = {"Pia": "Leo", "Leo": "Pia"}
        for group in (speech.lessons, speech.fresh):
            forward = group("Pia", "guides", "Leo")
            backward = group("Leo", "guides", "Pia")
            self.assertTrue(set(forward).isdisjoint(backward))
            self.assertEqual(backward, tuple(" ".join(swap.get(w, w) for w in s.split()) for s in forward))

    def test_actor_is_ian_even_when_ada_comes_first(self):
        self.assertEqual(set(speech.lessons("Ian", "helps", "Ada")), {
            "I can see that Ian helps Ada",
            "The one who helps Ada is Ian",
            "I recognize Ada as the person Ian helps",
            "Right in front of me Ian helps Ada",
            "I watch as Ian helps Ada",
            "I can confirm that Ada is the one whom Ian helps",
            "I can tell who helps Ada and it is Ian",
            "It is clear to me that Ian is the person who helps Ada",
        })
        self.assertEqual(set(speech.fresh("Ian", "helps", "Ada")), {
            "From what I can see it is Ada that Ian helps",
            "I can identify Ian as the one who helps Ada",
            "The person who helps Ada is someone I know as Ian",
            "As I look on Ian helps Ada",
            "My view is clear enough to see that Ian helps Ada",
            "Standing here I can tell that the person who helps Ada is Ian",
            "I see for myself that Ada is the person Ian helps",
            "I am right there when Ian helps Ada",
        })
