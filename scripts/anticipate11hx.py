"""Use HT development trajectories, never HT exams, to forecast the next use."""
from pathlib import Path
import json
import sys

from vibeweights.anticipate11hx import Router, fit
from vibeweights.specialists11gh import pin, wire

if __package__:
    from . import choice11ht as ht
else:
    import choice11ht as ht

SEEDS = range(25152,25216)
REFERENCE = '3236972b39dd608c0a00021a2f30516c5197f60d668b842876a71b624ddb91b2'


def train():
    data = (Path(__file__).resolve().parents[1]/'docs/evidence/pt11/choice11ht/ht.json').read_bytes()
    if pin(data)!=REFERENCE:
        raise ValueError('different HT classroom')
    return Router(fit(log[0] for row in json.loads(data)['rows'] for log in row[5]))


def run(seeds=SEEDS):
    ht.gp.gh.validate(seeds,SEEDS)
    router = train()
    results = ht.evaluate(seeds,router)
    results.update(training=REFERENCE,coefficients=router.beta)
    return results


if __name__=='__main__':
    if sys.argv[1:]:
        raise SystemExit('no arguments expected')
    print(wire(run()).decode())
