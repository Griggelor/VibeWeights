"""Frozen 12x12 candidate, new diagram scenes and layout shifts without refitting."""
import json
import numpy as np
from vision11af import chain_scenes
from vibeweights.vision11af import Projector, pooled_rgb


def main():
    train, labels = chain_scenes(80, 410)
    clips, truth = chain_scenes(64, 551)
    model = Projector(encoder=lambda x: pooled_rgb(x, grid=12), ridge=.1)
    model.fit(train, np.eye(4)[labels])
    result = {}
    for shift in (0, 1, 2):
        test = np.roll(np.array(clips), shift, axis=3)
        scores = model.transform(test).argmax(axis=1)
        result[shift] = dict(correct=int((scores == truth).sum()), n=len(scores))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
