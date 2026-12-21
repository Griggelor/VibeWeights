"""Recompute the F5 paths from pre-round feedback using independent linear solves.

PYTHONPATH=src python tests/replay_feedback11f.py --journal-dir DIR
"""
import argparse
import math
from pathlib import Path

from replay11f import ROLES, audit, check, encode

MODES = ("solo","random","uncertain","diverse","union","learned","shuffled","self")


def features(point):
    # A different basis order. Every coefficient, including the bias, is penalized.
    linear = point[:3]
    quadratic = [x*y for i,x in enumerate(linear) for y in linear[:i+1]]
    return [1.,*linear,*quadratic]


def fit(rows):
    # Assemble the normal equations by summing rank-one terms, then solve the
    # augmented system by pivoted Gauss-Jordan elimination rather than Cholesky.
    n = 10
    system = [[float(i==j) for j in range(n+1)] for i in range(n)]
    for point,bit in rows:
        phi = features(point)
        for i,v in enumerate(phi):
            for j,u in enumerate(phi):
                system[i][j] += v*u
            system[i][-1] += v*bit
    for i in range(n):
        best = max(range(i,n),key=lambda j:abs(system[j][i]))
        system[i],system[best] = system[best],system[i]
        pivot = system[i][i]
        check(math.isfinite(pivot) and pivot!=0, "invalid pivot")
        system[i] = [v/pivot for v in system[i]]
        for j in range(n):
            if i!=j:
                multiplier = system[j][i]
                system[j] = [a-multiplier*b for a,b in zip(system[j],system[i],strict=True)]
    return [row[-1] for row in system]


def suggest(pool, history):
    if not history:
        return list(range(8))
    coefficients = fit(history[-64:])
    def score(i):
        return round(sum(c*x for c,x in zip(coefficients,features(pool[i]),strict=True)),12)
    exploitation = sorted(range(32),key=score,reverse=True)[:6]
    exploration = sorted(set(range(32))-set(exploitation))[:2]
    return sorted(exploitation+exploration)


class Memory:
    def __init__(self, mode):
        self.mode = mode
        self.rows = {o:[] for o in ROLES}

    def offer(self, group):
        return {o:suggest(group[o],self.rows[o]) for o in ROLES}

    def observe(self, group, costs, sent, chosen):
        for o,peer in zip(ROLES,ROLES[::-1]):
            if self.mode=="self":
                own = sorted(range(32),key=costs[o].__getitem__)[:8]
                bits = [i in own for i in sent[o]]
            elif self.mode=="shuffled":
                bits = [32+(k+3)%8 in chosen[peer] for k in range(8)]
            else:
                bits = [32+k in chosen[peer] for k in range(8)]
            self.rows[o].extend((group[o][j],bit) for j,bit in zip(sent[o],bits,strict=True))


def feedback(mode):
    return Memory(mode) if mode in ("learned","shuffled","self") else None


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--journal-dir", type=Path, required=True)
    stats = audit(parser.parse_args().journal_dir,version="pt11f5-v1",
                  seeds=range(921,937),modes=MODES,feedback_factory=feedback)
    print(encode(stats))
