import unittest
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None
else:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from challenges11ae import _truth, draw, text
    from course11ad import sample
    from teaching11ad import FAMILIES, targets
    from vibeweights.lesson11ab import Reader


@unittest.skipIf(np is None, 'optional NumPy')
class Challenges(unittest.TestCase):
    def test_new_truths_use_all_four_base_families(self):
        rng = np.random.default_rng(42)
        raw = np.asarray(sample('test-challenges11ae', 'train', 1024))
        x = np.column_stack((raw, rng.normal(size=(1024, 3))))
        for k in range(60, 68):
            y = _truth(x, k)
            assert y.shape == (len(x),)
            assert set(np.unique(y)) <= {0, 1}
            assert np.any(y != targets(x, FAMILIES[k % 4]))

    def test_draw_delegates_old_task_and_overrides_new_truth(self):
        class Stub:
            seed = 12
            names = {52: 'old task'}

            def __init__(self):
                self.calls = []

            def draw(self, task, n, key, study=False):
                self.calls.append((task, n, key, study))
                raw = np.asarray(sample('test-stub', 'train', n))
                x = np.column_stack((raw, np.zeros((n, 3))))
                return x, np.ones(n), np.zeros(n)

        t = Stub()
        assert draw(t, 52, 4, 'x')[2].tolist() == [0] * 4
        assert t.calls[-1] == (52, 4, 'x', False)
        x, old, y = draw(t, 60, 4, 'x')
        assert t.calls[-1] == (59, 4, 'x', False)
        assert old.tolist() == [1] * 4 and len(y) == len(x) == 4

    def test_text_old_phrase_and_answer_neutral_new_prompt(self):
        class Stub:
            seed = 12
            names = {52: 'Hof gehen'}

        assert isinstance(text(Stub(), 52), str)
        hints = [text(Stub(), k) for k in range(60, 68)]
        assert len(set(hints)) == 8
        reader = Reader()
        for hint in hints:
            assert reader.risk(hint, 3).shape == (3,)
