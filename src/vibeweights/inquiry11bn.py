"""Experimental, bounded requests for the spoken digit of disputed observations."""
import numpy as np

from . import crossmodal11bm as cm
from .pairguard11bm import conflicts
from .voices11bm import choose


def inquire(eyes, ears, ask, *, budget=12, random=None):
    """Preserve the BM veto. No response influences which other rows are queried."""
    if type(budget) is not int or not 0 <= budget <= 300:
        raise ValueError("invalid question budget")
    if random is not None and not isinstance(random, np.random.Generator):
        raise ValueError("expected a random generator")
    if conflicts(eyes, ears):
        return None, ()
    seen, heard = eyes.argmax(1), ears.argmax(1)
    ids = np.flatnonzero(seen != heard)
    if random is None:
        count = np.zeros((10, 10), dtype=int)
        np.add.at(count, (seen, heard), 1)
        support = np.minimum(count, count.T)[seen, heard]
        score = (1 + support) * eyes.max(1) * ears.max(1)
        order = ids[np.argsort(-score[ids], kind="stable")]
    else:
        order = random.permutation(ids)
    selected = tuple(map(int, order[:budget]))
    votes = eyes.copy()
    for i in selected:
        digit = ask(i)
        if type(digit) is not int or not 0 <= digit < 10:
            raise ValueError("expected a spoken digit")
        votes[i] = 0
        votes[i, digit] = 1
    return votes, selected


def learn(pocket, audio, images, reserve, ask, *, budget=12, random=None):
    if (audio.shape != (300, 480) or images.shape != (300, 196)
            or reserve.shape != (250, 480) or not np.isfinite(reserve).all()):
        raise ValueError("invalid observations")
    ear = pocket._sensors["speech"]
    eyes = pocket._sensors["digits"].scores(images)
    votes, selected = inquire(eyes, ear.scores(audio), ask, budget=budget, random=random)
    if votes is None:
        return ear, 0, selected
    train = votes[:200]
    trained, _ = cm._fit(ear, audio[:200], train.argmax(1), train.max(1) >= .95, True)
    model, decision = choose(ear, trained, reserve, audio[200:], votes[200:])
    return model, decision["quarters"], selected
