"""Enumerate the completions allowed by the synthetic simulator's restricted family."""
from itertools import combinations
from bilinear_trial import SIZE, TRAIN, HELD, CELLS, task


def completions(observed, sizes):
    if set(observed) != set(TRAIN) or set(observed.values()) - {-1, 1}:
        raise ValueError("fixed training mask and signs required")
    groups = [g for size in sizes for g in combinations(range(SIZE), size)]
    blocks = [((), ())] + [(r, c) for r in groups for c in groups]
    possible = set()
    for rows, cols in blocks:
        def invert(i, j):
            return -1 if i in rows and j in cols else 1

        # Fix the global sign ambiguity and propagate along observed edges only.
        left, right = {0: 1}, {}
        for _ in range(2 * SIZE):
            for (i, j), y in observed.items():
                product = y * invert(i, j)
                if i in left:
                    right.setdefault(j, product * left[i])
                if j in right:
                    left.setdefault(i, product * right[j])
        if len(left) != SIZE or len(right) != SIZE:
            raise ValueError("disconnected training graph")
        full = {(i, j): left[i] * right[j] * invert(i, j) for i, j in CELLS}
        if all(full[key] == y for key, y in observed.items()):
            possible.add(tuple(full[key] for key in HELD))
    return sorted(possible)


def results():
    summary = {}
    for family in ("one", "two", "exception"):
        truth = task(family)
        summary[family] = {}
        for label, sizes in (("triples", (3,)), ("variable", (1, 2, 3))):
            possible = completions({p: truth[p] for p in TRAIN}, sizes)
            if tuple(truth[p] for p in HELD) not in possible:
                raise ValueError("simulator missing from admissible completions")
            fixed = [list(pair) for pair, options in zip(HELD, zip(*possible), strict=True)
                     if len(set(options)) == 1]
            summary[family][label] = dict(possible=[list(p) for p in possible], fixed=fixed)
    return summary


if __name__ == "__main__":
    import json
    print(json.dumps(results(), indent=2, sort_keys=True))
