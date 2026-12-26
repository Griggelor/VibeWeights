"""BJ1. Same observation and update counts, different uses of four slots."""
from dataclasses import asdict
import json
from time import monotonic

import numpy as np

import study11bf as bf
from vibeweights.replay11bj import Setting, margins, schedule, update
from vibeweights.retention11bf import empty, teach

SETTINGS = dict(base=Setting(), rank4=Setting(rank=4), slower=Setting(rate=.125),
                faster=Setting(rate=.5), store32=Setting(storage="float32"),
                compute32=Setting(arithmetic="float32"))
STRATEGIES = ("none", "fixed", "error")


def _run_arm(samples, exam, initial, weak, config, strategy):
    history, anchors, repeats = [], [], []
    factors = empty()
    wrong = scored = 0
    for stage in range(3):
        current = samples[:32*(stage+1)]
        gaps = margins(factors, current)
        scored += len(gaps)
        for i in schedule(stage, history, gaps, strategy):
            if i < 32*stage:
                if i not in history:
                    raise ValueError("untrained replay")
                repeats.append(i // 32)
                wrong += int(gaps[i] < 0)
            factors = update(factors, *current[i], config)
            history.append(i)
        a, b = (f.astype(float) for f in factors)
        details, hits = exam.score([a @ b])
        if any(s["direct"] != 32 for s in details):
            raise ValueError("direct regression")
        anchors.append(hits[stage])
    if len(history) != 96 or scored != 192 or len(set(history)) + len(repeats) != 96:
        raise ValueError("practice budget")
    if strategy == "none" and config == SETTINGS["base"]:
        reference = teach(empty(), samples, 12)
        if not np.allclose(reference[0] @ reference[1], a @ b, rtol=0, atol=1e-10):
            raise ValueError("divergence from BF1")
    achieved = set.union(*hits)
    prior = anchors[0] | anchors[1]
    result = dict(correct=len(achieved), last=len(hits[2]), gained=len(achieved - initial),
                  lost_bb=len(initial - achieved), lost=len(prior - achieved),
                  lost_learned=len((prior - initial) - achieved), weak=len(hits[weak]),
                  weak_lost=len(anchors[weak] - achieved), replay_wrong=wrong)
    budget = dict(repeats=[repeats.count(i) for i in range(3)], unique=len(set(history)),
                  updates=len(history), scored=scored, params=a.size+b.size,
                  state_bytes=sum(w.nbytes for w in factors))
    return result, budget, [(a, b)]


def _positive(arms):
    candidate = arms["error"]
    return all(candidate["lost"] < other["lost"]
               and candidate["weak_lost"] <= other["weak_lost"]
               and all(candidate[k] >= other[k] for k in ("weak", "last", "correct"))
               for other in (arms["none"], arms["fixed"]))


def run():
    start = monotonic()
    base = bf.load(bf.BA, bf.BB)
    primary, totals, budgets = [], {}, {}
    for seed in range(12101, 12105):
        samples = sum(bf._training(base, seed), [])
        exam = bf.Exam(base, seed)
        _, original = exam.score([np.zeros((50, 50))])
        weak = int(np.argmin([sum(int(np.argmax(x)) == y for x, y in samples[i:i+32])
                              for i in (0, 32)]))
        models = []
        for name, setting in SETTINGS.items():
            arms = {}
            for strategy in STRATEGIES:
                result, budget, model = _run_arm(samples, exam, set.union(*original),
                                                 weak, setting, strategy)
                models.append(model)
                arms[strategy] = result
                total = totals.setdefault(name, {}).setdefault(strategy, dict.fromkeys(result, 0))
                for k, v in result.items():
                    total[k] += v
                entry = budgets.setdefault(name, {}).setdefault(strategy, budget)
                if entry != budget:
                    raise ValueError("unstable budget")
            if name == "base":
                primary.append(dict(seed=seed, weak=weak, arms=arms))
        bf._restart(exam, models)
    if monotonic() - start > 120:
        raise TimeoutError("BJ1 CPU budget")
    return dict(release=False, isolated=True, settings={k: asdict(s) for k, s in SETTINGS.items()},
                primary=primary, totals=totals, budget_per_seed=budgets,
                continue_replay=all(_positive(r["arms"]) for r in primary))


if __name__ == "__main__":
    print(json.dumps(run(), allow_nan=False, separators=(",", ":")))
