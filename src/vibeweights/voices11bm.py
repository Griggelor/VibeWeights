"""One-shot update selection from unlabeled reserve audio and confident image votes."""
import numpy as np

from . import crossmodal11bm as cm
from .sensor11bm import Sensor


def fraction(ear, trained, quarters):
    if type(quarters) is not int or quarters not in range(5):
        raise ValueError("invalid step")
    if quarters == 0:
        return ear
    if quarters == 4:
        return trained
    if quarters == 2:
        return cm.damped(ear, trained)
    w, d = (a + (quarters/4)*(b-a) for a,b in zip(ear.weights[2:], trained.weights[2:]))
    w.flags.writeable = d.flags.writeable = False
    return Sensor((*ear.weights[:2], w, d))


def choose(ear, trained, reserve, audio, votes):
    """Neither true classes nor test observations enter this decision."""
    if len(reserve) != 250 or len(audio) != 100 or votes.shape != (100, 10):
        raise ValueError("unexpected selection split")
    if (not np.isfinite(votes).all() or votes.min() < 0 or
            not np.allclose(votes.sum(axis=1), 1.)):
        raise ValueError("invalid image probabilities")
    if not all(np.array_equal(a,b) for a,b in zip(ear.weights[:2], trained.weights[:2])):
        raise ValueError("different feature space")
    selected = votes.max(axis=1) >= .95
    target = votes.argmax(axis=1)[selected]
    old = ear.scores(reserve).argmax(axis=1)
    results = []
    best = ear
    step = 0
    for q in range(5):
        candidate = fraction(ear, trained, q)
        changes = int(np.sum(candidate.scores(reserve).argmax(1) != old))
        agree = int(np.sum(candidate.scores(audio).argmax(1)[selected] == target))
        results.append(dict(changes=changes, agree=agree))
        if (len(target) >= 50 and 5*results[0]["agree"] >= 3*len(target)
                and changes <= 1 and agree >= results[0]["agree"] + 2
                and agree > results[step]["agree"]):
            step = q
            best = candidate
    return best, dict(quarters=step, eligible=len(target), candidates=results)


def select(pocket, audio, images, reserve, check_audio, check_images):
    if len(audio) != 200:
        raise ValueError("expected 200 pairs")
    trained, info = cm.adapt(pocket, audio, images)
    votes = pocket._sensors["digits"].scores(check_images)
    candidate, decision = choose(pocket._sensors["speech"], trained, reserve, check_audio, votes)
    return candidate, dict(train=info, **decision)
