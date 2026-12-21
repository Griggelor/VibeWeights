"""Hand counts of PT11I variants, windows, training passes and archive size."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from cost11i import costs
finally:
    sys.path.pop(0)


def event(order, pick, queued=0, axis=None):
    return dict(order=order, pick=pick, queued=queued, axis=axis,
                labels=[0]*5, probe=[0]*2, later=[0]*2)


def head(width=0):
    return ("id", ([0]*5, [0]*4), [(0,)*6]*width)


class CostTests(unittest.TestCase):
    def test_selected_growth_uses_one_radius_and_both_are_tested(self):
        order = ["learn", "grow", "spawn", "peer", "wait"]
        events = [dict(a=event(order, "grow", axis=0), b=event(["learn"], "learn"))]
        states = [dict(a=head(), b=head()), dict(a=head(1), b=head())]
        before = deepcopy((events, states))
        self.assertEqual(costs(events, states), dict(
            raw_candidates=7, choice_predictions=14, check_predictions=12,
            discarded_candidates=5, archive_parameters=42, selected_training_examples=12,
            tested_training_examples=42, teacher_answers=18, peer_requests=1))
        self.assertEqual((events, states), before)

    def test_recall_keeps_expanding_after_the_window_is_full(self):
        events = [dict(a=event(["wait"], "wait"))]
        for queued in (4, 8, 12):
            events.append(dict(a=event(["recall", "wait"], "wait", queued)))
        events.append(dict(a=event(["recall", "extra", "wait"], "recall", 16)))
        # Repeated identical states still take space in the logical archive.
        self.assertEqual(costs(events, [dict(a=head())]*6), dict(
            raw_candidates=16, choice_predictions=108, check_predictions=20,
            discarded_candidates=11, archive_parameters=54, selected_training_examples=0,
            tested_training_examples=42, teacher_answers=45, peer_requests=0))

    def test_separate_radii_and_composed_passes(self):
        order = ["grow", "wide", "combo:LL", "combo:GWLG", "wait"]
        events = [dict(a=event(["wait"], "wait")),
                  dict(a=event(order, "combo:GWLG", 4))]
        states = [dict(a=head()), dict(a=head()), dict(a=head(3))]
        self.assertEqual(costs(events, states), dict(
            raw_candidates=6, choice_predictions=22, check_predictions=12,
            discarded_candidates=4, archive_parameters=45, selected_training_examples=40,
            tested_training_examples=88, teacher_answers=18, peer_requests=0))

    def test_extra_confirmation_in_both_passes(self):
        for route in ("peer", "extra"):
            axis = 2 if route == "peer" else None
            result = costs([dict(a=event([route], route, axis=axis))], [dict(a=head())]*2)
            self.assertEqual(result["selected_training_examples"], 10)
            self.assertEqual(result["tested_training_examples"], 10)
            self.assertEqual(result["peer_requests"], int(route == "peer"))


if __name__ == "__main__":
    unittest.main()
