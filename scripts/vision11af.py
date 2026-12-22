"""Deterministic synthetic demonstrations, no external images or video."""
import json
import numpy as np
from vibeweights.vision11af import Projector, pooled_rgb


def scenes(kind, count, seed, control=False, held_out=False):
    rng = np.random.default_rng(seed)
    clips, labels = [], []
    for _ in range(count):
        background = rng.uniform(.0, .12, (24, 24, 3))
        y = int(rng.integers(8, 15))
        # Paired counterfactuals share all nuisance variables and frame content.
        pair = []
        if kind == 'appearance':
            for k in (0, 1):
                a = background.copy()
                color = np.array([.85, .2, .2]) if k == 0 else np.array([.2, .2, .85])
                if control:
                    color = np.full(3, color.mean())
                a[y-3:y+3, 8:16] = color
                pair.append(a[None])
        elif kind == 'arrow':
            for k in (0, 1):
                a = background.copy()
                a[y, 5:19] = .9
                if not control:
                    tip = 18 if k == 1 else 5
                    for d in (1, 2, 3):
                        x = tip - d if k == 1 else tip + d
                        a[y-d:y+d+1, x] = .9
                pair.append(a[None])
        elif kind == 'video':
            frames = []
            shift = int(rng.integers(2, 4) if held_out else rng.integers(0, 2))
            for x in (4 + shift, 7 + shift, 10 + shift, 13 + shift, 16 + shift):
                a = background.copy()
                a[y-2:y+2, x:x+4] = [.8, .65, .25]
                frames.append(a)
            forward = np.stack(frames)
            pair = [forward, forward[::-1].copy()]
        else:
            raise ValueError('unknown scene')
        clips.extend(pair)
        labels.extend((0, 1))
    return clips, np.array(labels)


def evaluate(kind, temporal=True, control=False):
    train, y = scenes(kind, 80, 110)
    test, truth = scenes(kind, 40, 220, control=control, held_out=True)
    model = Projector(temporal=temporal, ridge=.1).fit(train, np.eye(2)[y])
    predicted = model.transform(test).argmax(axis=1)
    return {'correct': int((predicted == truth).sum()), 'total': len(truth),
            'paired_opposite': int((predicted[::2] != predicted[1::2]).sum())}


def temporal_scenes(count, seed, held_out=False):
    rng = np.random.default_rng(seed)
    clips, labels = [], []
    for _ in range(count):
        background = rng.uniform(0, .12, (24, 24, 3))
        y = int(rng.integers(8, 15))
        shift = int(rng.integers(2, 4) if held_out else rng.integers(0, 2))
        frames = []
        for x in (4, 8, 12, 16, 4):
            a = background.copy()
            a[y-2:y+2, x+shift:x+shift+4] = [.8, .65, .25]
            frames.append(a)
        a = np.stack(frames)
        clips.extend([a, a[::-1].copy()])
        labels.extend((0, 1))
    return clips, np.array(labels)


def evaluate_temporal(phases):
    train, y = temporal_scenes(80, 310)
    test, truth = temporal_scenes(40, 320, held_out=True)
    model = Projector(ridge=.1, phases=phases).fit(train, np.eye(2)[y])
    predicted = model.transform(test).argmax(axis=1)
    return {'correct': int((predicted == truth).sum()), 'total': len(truth),
            'paired_opposite': int((predicted[::2] != predicted[1::2]).sum())}


def chain_scenes(count, seed, removed=False):
    rng = np.random.default_rng(seed)
    clips, labels = [], []
    for _ in range(count):
        background = rng.uniform(0, .12, (24, 24, 3))
        y = int(rng.integers(8, 15))
        for label in range(4):
            a = background.copy()
            # Three identical nodes and two edges with independent arrowheads.
            for x in (3, 11, 19):
                a[y-2:y+3, x-1:x+2] = .45
            for edge, (left, right) in enumerate(((5, 9), (13, 17))):
                a[y, left:right+1] = .9
                if not removed:
                    rightward = (label >> edge) & 1
                    tip = right if rightward else left
                    x = tip-1 if rightward else tip+1
                    a[y-1:y+2, x] = .9
            clips.append(a[None])
            labels.append(label)
    return clips, np.array(labels)


def evaluate_chain(removed=False, grid=12):
    train, y = chain_scenes(80, 410)
    test, truth = chain_scenes(40, 420, removed=removed)
    model = Projector(encoder=lambda frames: pooled_rgb(frames, grid=grid), ridge=.1).fit(train, np.eye(4)[y])
    predicted = model.transform(test).argmax(axis=1)
    continuous = (truth == 0) | (truth == 3)
    return {'correct': int((predicted == truth).sum()), 'total': len(truth),
            'edge_correct': [int((((predicted >> bit) & 1) == ((truth >> bit) & 1)).sum())
                             for bit in (0, 1)],
            'continuous_correct': int(((predicted == truth) & continuous).sum()),
            'continuous_total': int(continuous.sum())}


def run():
    return {'appearance': evaluate('appearance'),
            'appearance_color_removed': evaluate('appearance', control=True),
            'arrow': evaluate('arrow'),
            'arrow_heads_removed': evaluate('arrow', control=True),
            'video': evaluate('video'),
            'video_mean_only': evaluate('video', temporal=False),
            'interior_phases': evaluate_temporal(True),
            'interior_endpoints_only': evaluate_temporal(False),
            'chain': evaluate_chain(),
            'chain_default_grid': evaluate_chain(grid=8),
            'chain_heads_removed': evaluate_chain(True)}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
