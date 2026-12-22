"""Exploratory: new graph structures with an immediate choice and changed layout."""
import json
from random import Random
from graphs11ag import render
from vibeweights.graph11ag import read_graph, follow


def cases(seed, n):
    rng = Random(seed)
    for j in range(n):
        positions = [(40, 100), (145, 44), (145, 156), (248, 44), (248, 156), (350, 100), (460, 100)]
        # Vary lengths of the two branches independently, merge or stop separately.
        upper = [1, 3] if j & 1 else [1]
        lower = [2, 4] if j & 2 else [2]
        if j & 4:
            upper += [5]
            lower += [5]
            if j & 8:
                upper += [6]
                lower += [6]
        else:
            (lower if j & 8 else upper).append(6)
        paths = [[0]+upper, [0]+lower]
        if rng.randrange(2):
            paths.reverse()
        links = sorted(set((a, b, str(side) if a == 0 else None)
                           for side, path in enumerate(paths) for a, b in zip(path, path[1:])))
        if rng.randrange(2):
            positions = [(500-x, y) for x, y in positions]
        if rng.randrange(2):
            positions = [(x, 200-y) for x, y in positions]
        labels = ''.join(rng.sample('ABCDEFGHIJKLMNOPQRSTUVWXYZ', len(positions)))
        image, _ = render(positions, links, labels)
        yield image, labels, links, paths


def run():
    totals = dict(images=32, questions=64, nodes=0, edges=0, next=0, path=0, abstain=0, wrong=0)
    for image, labels, links, paths in cases(110208, 32):
        graph = read_graph(image)
        expected = {(labels[a], labels[b], c) for a, b, c in links}
        actual = {(e['source'], e['target'], e['condition']) for e in graph.get('edges', [])}
        totals['nodes'] += set(graph.get('nodes', [])) == {labels[k] for p in paths for k in p}
        totals['edges'] += actual == expected
        for i, path in enumerate(paths):
            answer = follow(image, labels[0], {labels[0]:str(i)})
            target = [labels[k] for k in path]
            totals['next'] += answer.get('next') == target[1]
            totals['path'] += answer.get('path') == target
            totals['abstain'] += answer['status'] == 'abstain'
            totals['wrong'] += answer['status'] == 'ok' and answer['path'] != target
    return totals


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True))
