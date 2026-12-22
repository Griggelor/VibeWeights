"""Separate diagram-only experiment after the observed two-pixel failure."""
import json
import numpy as np
from vision11af import chain_scenes
from vibeweights.vision11af import Projector, pooled_rgb


def center(frames):
    """Align the high-contrast foreground. No object labels or arrow coordinates."""
    gray = frames[0].mean(axis=-1)
    residual = np.abs(gray - np.median(gray))
    points = np.argwhere(residual > 4*np.median(residual))
    if not len(points):
        return pooled_rgb(frames, grid=12)
    shift = np.array(gray.shape)//2-(points.min(axis=0)+points.max(axis=0))//2
    return pooled_rgb(np.roll(frames, shift, axis=(1, 2)), grid=12)


def run():
    train, labels = chain_scenes(80, 410)
    examples, truth = chain_scenes(32, 575)
    control, _ = chain_scenes(32, 575, removed=True)
    stats = {}
    for key, encoder in [('aligned', center), ('raw', lambda x: pooled_rgb(x, grid=12))]:
        model = Projector(encoder=encoder, ridge=.1).fit(train, np.eye(4)[labels])
        results = {}
        for dx in (-2, -1, 0, 1, 2):
            # All foreground pixels stay inside the frame.
            test = np.roll(np.array(examples), dx, axis=3)
            results[str(dx)] = int((model.transform(test).argmax(axis=1) == truth).sum())
        results['no_heads'] = int((model.transform(control).argmax(axis=1) == truth).sum())
        stats[key] = results
    return stats


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))
