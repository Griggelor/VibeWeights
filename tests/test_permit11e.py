"""PT11E5 paired release tests with deterministic fixtures."""
from copy import deepcopy
import unittest

from vibeweights.permit11e import authorize, release


class PermitTest(unittest.TestCase):
    def setUp(self):
        self.context = "local-rehearsal"
        self.offers, self.checked = {}, {}
        # The inspection order differs from teaching order for both recipients.
        for key, sign in (("a", 1), ("b", -1)):
            rows = [(((i+1)/64., sign*.25, 0., 1.), i%2) for i in range(64)]
            order = list(range(0, 64, 2)) + list(range(63, 48, -2))
            self.offers[key] = rows
            self.checked[key] = [(i, rows[i][1]) for i in order]
        self.receipt = authorize(self.context, self.offers, self.checked)

    def test_exact_fresh_remainders_in_original_order(self):
        before = deepcopy((self.offers, self.checked))
        received = release(self.context, self.offers, self.checked, self.receipt)
        for key in ("a","b"):
            self.assertEqual(len(received[key]), 24)
            self.assertEqual(received[key], self.offers[key][1:49:2])
        received["a"].clear()
        self.assertEqual((self.offers, self.checked), before)
        self.assertEqual(len(release(self.context, *before, self.receipt)["a"]), 24)

    def test_disagreement_or_revocation_denies_both_and_invalidates_previous_grant(self):
        for key in ("a", "b"):
            for label in (1, None):
                checks = deepcopy(self.checked)
                checks[key][0] = (0, label)
                stamp = authorize(self.context, self.offers, checks)
                self.assertIsInstance(stamp, str)
                self.assertIsNone(release(self.context, self.offers, checks, stamp))
                with self.assertRaises(ValueError):
                    release(self.context, self.offers, checks, self.receipt)
                with self.assertRaises(ValueError):
                    release(self.context, self.offers, self.checked, stamp)

    def test_withdrawn_offers_even_when_unchecked_or_both_labels_missing(self):
        for index in (0, 1):
            offers, checks = deepcopy((self.offers, self.checked))
            offers["a"][index] = (offers["a"][index][0], None)
            if index == 0:
                checks["a"][0] = (0, None)
            stamp = authorize(self.context, offers, checks)
            self.assertIsNone(release(self.context, offers, checks, stamp))

    def test_receipt_binds_context_both_roles_and_order_of_checks(self):
        tables = [
            ("fresh-context", self.offers, self.checked, self.receipt),
            (self.context, self.offers, self.checked, self.receipt+"0"),
            (self.context, self.offers, self.checked, None),
            (self.context, dict(a=self.offers["b"], b=self.offers["a"]),
             self.checked, self.receipt),
            (self.context, self.offers, dict(self.checked, a=self.checked["a"][::-1]),
             self.receipt),
        ]
        for args in tables:
            with self.assertRaises(ValueError):
                release(*args)

    def test_unchecked_error_is_not_detectable_without_new_evidence(self):
        offers = deepcopy(self.offers)
        x, y = offers["b"][1]
        offers["b"][1] = (x, 1-y)
        with self.assertRaises(ValueError):
            release(self.context, offers, self.checked, self.receipt)
        fresh = authorize(self.context, offers, self.checked)
        self.assertEqual(release(self.context, offers, self.checked, fresh)["b"][0], (x, 1-y))

    def test_duplicate_signal_within_or_across_roles(self):
        for role in ("a", "b"):
            offers = deepcopy(self.offers)
            offers["b"][1] = (offers[role][0][0], 1)
            with self.assertRaises(ValueError):
                authorize(self.context, offers, self.checked)

    def test_duplicate_invalid_index_and_wrong_label_type(self):
        for record in ((2, 0), (False, 0), (0., 0), (-1, 0), (64, 0), (0, False),
                       (0, 0.), (0, 2), (0,), None):
            checks = deepcopy(self.checked)
            checks["b"][0] = record
            with self.assertRaises(ValueError):
                authorize(self.context, self.offers, checks)

    def test_invalid_signal_and_invalid_unchecked_label(self):
        for index, value in ((0, True), (1, float("nan")), (2, float("inf")), (3, 0.)):
            offers = deepcopy(self.offers)
            x, y = offers["a"][1]
            offers["a"][1] = (x[:index]+(value,)+x[index+1:], y)
            with self.assertRaises(ValueError):
                authorize(self.context, offers, self.checked)
        offers["a"][1] = (x, True)
        with self.assertRaises(ValueError):
            authorize(self.context, offers, self.checked)

    def test_incomplete_or_extra_material_fails_even_after_veto(self):
        veto = deepcopy(self.checked)
        veto["a"][0] = (0, 1)
        for context, offers, checks in (
                ("", self.offers, veto),
                (self.context, dict(self.offers, c=[]), veto),
                (self.context, {"a":self.offers["a"]}, veto),
                (self.context, dict(self.offers, b=self.offers["b"][:-1]), veto),
                (self.context, self.offers, dict(veto, b=veto["b"][:-1])),
                (self.context, self.offers, dict(veto, b=veto["b"]+[(1,1)]))):
            with self.assertRaises(ValueError):
                authorize(context, offers, checks)
            with self.assertRaises(ValueError):
                release(context, offers, checks, self.receipt)
