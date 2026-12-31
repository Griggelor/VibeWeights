"""Early, cumulative and late value of transferred rows, with sealed future questions."""
import json
from pathlib import Path
from random import Random
import sys

import numpy as np
from vibeweights.portable11jo import predict

if __package__:
    from . import assess11kd as kd
else:
    import assess11kd as kd

jy, jo = kd.jy, kd.jo
KK = 'a7ef708b1babc078d0c78ac18e001a000adff5b3ebf86bf758a04edc107db433'
MODES = ('all', 'half', 'none')
RULES = ('quarter', 'half', 'kd')


def pools(folder, expected=KK):
    folder = Path(folder)
    raw = (folder/'kk.json').read_bytes()
    if jo.digest(raw) != expected:
        raise ValueError('different KK inventory')
    doc = json.loads(raw)
    if doc['schema'] != 'vw-pools-1' or type(doc['published']) is not int or doc['published'] != 0:
        raise ValueError('invalid KK layout')
    blocks, seen = [], set()
    with np.load(folder/'pools.npz', allow_pickle=False) as data:
        if sorted(data.files) != ['exam', 'train']:
            raise ValueError('unexpected pool members')
        for field, size in (('train',36),('exam',10)):
            x = data[field]
            if (x.dtype != np.dtype('<i2') or x.shape != (8,16,size,2048)
                    or x.min() < 0 or x.max() > 1024 or not x.any(axis=-1).all()
                    or jo.digest(x.tobytes()) != doc[field]):
                raise ValueError('different KK features')
            for row in x.reshape(-1,2048):
                key = jo.digest(row.tobytes())
                if key in seen:
                    raise ValueError('repeated feature')
                seen.add(key)
            blocks.append(x.astype(np.int64))
    return blocks


def teach(examples):
    return jy.ju.unit(jy.ju.ridge(examples))


def candidates(model, local, bank):
    """Fixed and learned decisions use the same content-based assignment."""
    slots, _, features = kd.lab.describe(local, bank)
    amounts = model.choose(slots, features)
    on = (slots >= 0).astype(np.int64)
    heads = {name:jy.compile_head(local.own, [(bank,slots,scale)])
             for name, scale in zip(RULES, (on,2*on,amounts), strict=True)}
    return slots, amounts, heads


def trials(model, own, native, banks):
    """No exam or future examples enter this function."""
    local = jy.Local.fit(own)
    choices = {k:candidates(model, local, bank) for k,bank in banks.items()}
    if not np.array_equal(teach(own), jy.compile_head(local.own, [])):
        raise ArithmeticError('incomplete withdrawal')
    return local, teach(np.concatenate((own,native),axis=1)), choices


def questions(exam, stream, t):
    parts = [exam]
    if t < 12:
        parts.append(stream[:,2*t:2*t+2])
    if t == 0:
        parts.append(stream[:,2:4])
    if t < 10:
        parts.append(stream[:,2*t+4:2*t+6])
    return np.concatenate([p.reshape(-1,exam.shape[-1]) for p in parts])


def evaluate(model, local, native, banks, exam):
    stages = []
    exports = []
    for t in range(13):
        learned, joint, choices = trials(model,local[:,:2+2*t],native,banks)
        batch = questions(exam,local[:,2:],t)
        def score(w):
            exports.append(w)
            return [jo.stamp(w), predict(batch,w)[0].tolist()]
        cases = {}
        for name,(ids, levels, heads) in choices.items():
            cases[name] = dict(revision=jo.stamp(banks[name]), ids=ids.tolist(), levels=levels.tolist(),
                               scores={k:score(w) for k,w in heads.items()})
        stages.append(dict(cutoff=learned.cutoff, own=score(learned.own), joint=score(joint), cases=cases))
    jo.isolated(exports,exam.reshape(-1,exam.shape[-1]))
    return stages


def prepare(train, seed):
    examples = np.stack([block[Random(f'kl-{seed}-{i}').sample(range(len(block)),36)]
                         for i,block in enumerate(train)])
    teachers = [teach(examples[s::2,:10]) for s in (0,1)]
    for side in (0,1):
        n = len(teachers[side])
        order = Random(f'kl-offer-{seed}-{side}').sample(range(n), n)
        a,b = teachers[side][order], teachers[1-side][order]
        banks = dict(all=a, half=np.vstack((a[:n//2],b[n//2:])), none=b)
        yield side, examples[side::2,10:], examples[side::2,:10], banks


def run(folder, expected=KK):
    model = kd.load(kd.ARCHIVE/'kd_fit.json')
    train, exam = pools(folder, expected)
    schools = []
    for school, examples in enumerate(train):
        seed = 28100+school
        for side, local, native, banks in prepare(examples, seed):
            stages = evaluate(model, local, native, banks, exam[school,side::2])
            schools.append(dict(seed=seed,side=side,stages=stages))
    return dict(schema='vw-window-1',published=0,data=expected,fit=kd.FIT,schools=schools)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: window11kl.py POOLS_DIRECTORY')
    print(jo.wire(run(sys.argv[1])).decode())
