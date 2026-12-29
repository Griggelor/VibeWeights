"""Fit FX on closed FR demand histories. Save no words, profiles, grades or teacher responses."""
from collections import Counter
import sys
from random import Random

from vibeweights.assess11fa import encode, pin
from vibeweights.reserve11fx import Forecast
if __package__:
    from . import demand11fr as fr
else:
    import demand11fr as fr

STARTS = range(528,560)
FILE = fr.fit.FILE.with_name('forecast.json')
DIGEST = '97e12ba5cb7ddeb13340ce3c0a55726294e75f6d0b4de1e0b51550a695790c6b'


def closed():
    # Reconstruct the EV usage counts without reading the FA outcomes.
    for seed in fr.STARTS:
        old = Counter()
        for t in range(fr.ep.TURNS):
            old.update(fr.topic(k) for k in fr.fa.ev.visits(seed,t,'stable',5))
        order = list(fr.KINDS)*4
        Random('FR-order-'+str(seed)).shuffle(order)
        for j,kind in enumerate(order):
            _, blocks = fr.stream(seed,j,kind)
            def histogram(events):
                counts = Counter(map(fr.topic,events))
                return tuple(counts[i] for i in range(len(fr.TOPICS)))
            yield tuple(old[i] for i in range(len(fr.TOPICS))),tuple(map(histogram,blocks))


def learn():
    return Forecast.learn(closed(),fr.DEADLINE,4)


def run(seeds=STARTS):
    forecast = Forecast.unpack(FILE.read_bytes(),DIGEST)
    return fr.run(seeds,forecast=forecast)


if __name__=='__main__':
    if sys.argv[1:]==['fit']:
        sys.stdout.buffer.write(learn().pack())
    elif not sys.argv[1:]:
        print(encode(run()).decode())
    else:
        raise SystemExit('use fit or no arguments')
