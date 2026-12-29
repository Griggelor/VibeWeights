"""Reproduce the original FA, FE and FK decisions before adding separate estimates."""
from pathlib import Path
import json

from vibeweights.assess11fa import Head as Prior, encode, pin
from vibeweights.demand11fr import Factors
from vibeweights.initiative11fe import Initiative
from vibeweights.outcome11fk import Head
if __package__:
    from . import credit11fq as fq
else:
    import credit11fq as fq

fk = fq.fk
fa, fe = fk.fa, fk.fe
FILE = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/demand11fr/models.json'


def fit():
    old, extra, training, expected = fq.load()
    head, _ = fq.restore(old, extra, training)
    if pin(head.pack()) != expected:
        raise ArithmeticError('different FK')
    reviews, own = [], []
    replay, audit = fa.fit(capture=lambda _, row: reviews.append(row))
    if replay != old:
        raise ArithmeticError('different FA')
    for seed in fa.CALIBRATION:
        for i, group in enumerate(fa.TEACHING):
            p = fa.PROFILES[(seed+i) % len(fa.PROFILES)]
            parent, state, _ = fa.history(group, seed)
            excluded = frozenset(c.key for c in fa.notices(seed,p,parent,state))
            selected = fe.choose('random', None, fe.pool(state,excluded), excluded, fa.LIMIT, seed)
            _, replies = fe.check(seed,group,p,parent,selected,excluded,fa.LIMIT)
            for o, r in zip(selected, replies, strict=True):
                gain = 0 if r is True else -1 if fe.right(parent,o.case,seed,p) else 4
                own.append((o,gain))
    if Initiative.fit(own) != extra:
        raise ArithmeticError('different FE')
    factors = Factors.fit(reviews, own)
    return dict(schema='vw-fr-fit-1', fk=head.pack().decode(), fa=old.pack().decode(),
                fe=extra.weights, factors=factors.pack().decode(), observations=[len(reviews),len(own)],
                previous_cost=[audit['spent'],len(own),sum(e[4] for r in training for e in r['entries'])])


def load():
    raw = FILE.read_bytes()
    if pin(raw) != DIGEST:
        raise ValueError('different training')
    obj = json.loads(raw)
    def read(cls, key):
        data = obj[key].encode()
        return cls.unpack(data, pin(data))
    return read(Prior, 'fa'), Initiative(tuple(obj['fe'])), read(Head, 'fk'), read(Factors, 'factors')


DIGEST = '2bd47061e621fb55082cf1ea6c072a55ad23fd73776c5f52c25282dd08c4c685'
if __name__ == '__main__':
    print(encode(fit()).decode())
