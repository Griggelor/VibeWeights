"""Fit the row assessor exclusively on previous training pools, without home data."""
from random import Random
import sys
import numpy as np

from vibeweights import outcome11kd as lab
if __package__:
    from . import partial11ju as previous
else:
    import partial11ju as previous

jy = lab.jy


def lessons(folder):
    for name, (pool, _, _) in previous.panels(folder).items():
        eligible = [i for i, block in enumerate(pool) if len(block) >= 36]
        for seed in range(81000, 81012):
            draw = Random(f'kd-lesson-{name}-{seed}')
            chosen = draw.sample(eligible, 40)
            x = np.stack([pool[i][draw.sample(range(len(pool[i])), 36)] for i in chosen])
            order = Random(f'kd-offer-{name}-{seed}').sample(range(20), 20)
            native, other = (jy.ju.unit(jy.ju.ridge(part[:, :10]))[order]
                             for part in np.split(x, 2))
            exam = x[:20, 28:].reshape(160, -1)
            truth = np.arange(160)//8
            for n in (12, 18):
                local = jy.Local.fit(x[:20, 10:10+n])
                for available in (20, 10, 2, 1, 0):
                    bank = np.vstack((native[:available], other[available:]))
                    ids, _, features = lab.describe(local, bank)
                    count = jy.effects(local.own, bank, ids, exam, truth)
                    yield features, count[ids >= 0, 1:].reshape(-1, 8)


def fit(folder):
    x, y = zip(*lessons(folder), strict=True)
    return lab.train(np.vstack(x), np.vstack(y))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: teach11kd.py INPUT_DIRECTORY')
    print(previous.jo.wire(fit(sys.argv[1])).decode())
