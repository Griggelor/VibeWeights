"""Save or restart ED2 repairs after at most two additional answers."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import choice11ed as ed
from vibeweights.replay11ed2 import POLICIES
from vibeweights.resume11ed3 import Restartable
from vibeweights.triad11du import ORDERS, target


PIN = '66fa705f6657aee26105d28341d04b1f34faf794159ddf4d80057974873d8e3a'
LIMIT = 1 << 20
PAUSE = 2


def teacher(data, repair):
    def answer(i):
        if repair.pending != i:
            raise ArithmeticError('unrequested access')
        return ORDERS.index(tuple(np.argsort(target(*data[i]))))
    return answer


def save(path):
    data = ed.du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    school = ed.ActionSchool(offers, ed.du.MARGIN)
    records = []
    for policy in POLICIES:
        for seed in ed.dv.SEEDS:
            log, actual = ed.teach_run(data, school, offers, seed, policy, True)
            i = tuple(log)[6]
            repair = Restartable(offers, policy, log, i, actual[i], margin=ed.du.MARGIN)
            repair.advance(PAUSE, teacher(data, repair))
            records.append([policy, seed, list(log.items()), actual[i], repair.snapshot().decode()])
    raw = json.dumps(records, separators=(',', ':')).encode()
    digest = sha256(raw).hexdigest()
    print('VWINFO repairs', digest, len(raw))
    if digest != PIN or len(raw) > LIMIT:
        raise ArithmeticError('archive drift')
    with path.open('xb') as f:
        f.write(raw)


def study(path):
    with path.open('rb') as f:
        raw = f.read(LIMIT+1)
    if len(raw) > LIMIT or sha256(raw).hexdigest() != PIN:
        raise ValueError('unverified repair archive')
    records = json.loads(raw)
    plans = [(p, s) for p in POLICIES for s in ed.dv.SEEDS]
    data = ed.du.material()
    offers = tuple(f.tokens for f, _, _ in data)
    school = ed.ActionSchool(offers, ed.du.MARGIN)
    arms = {p: dict(before=[], after=[], paused=0) for p in POLICIES}
    for (p, s), (policy, seed, items, corrected, snapshot) in zip(plans, records, strict=True):
        log = dict(items)
        if (p, s) != (policy, seed) or len(log) != len(items) or len(log) != 18:
            raise ValueError('unexpected archived plan')
        # The complete archive was authenticated above using the external PIN.
        payload = snapshot.encode()
        repair = Restartable.restore(payload, sha256(payload).hexdigest(), offers, p, log,
                                     tuple(log)[6], corrected, margin=ed.du.MARGIN)
        before = repair.used
        paused = repair.pending is not None
        calls = []
        answer = teacher(data, repair)

        def ask(i):
            if i in log or i in calls or i in repair.path:
                raise ArithmeticError('duplicate teacher request')
            calls.append(i)
            return answer(i)

        head = repair.advance(11-before, ask)
        # No clean reference is available to the repair during selection.
        clean, _ = ed.teach_run(data, school, offers, s, p, False)
        missing = [i for i in clean if i not in log]
        if (head is None or repair.path != tuple(clean) or head.pack() != ed.fit(data, clean).pack()
                or repair.used != len(missing) or before != min(PAUSE, len(missing))
                or calls != missing[before:] or paused != bool(calls)):
            raise ArithmeticError('restart changed costs, trajectory or model')
        arms[p]['before'].append(before)
        arms[p]['after'].append(len(calls))
        arms[p]['paused'] += int(paused)
    return dict(schema='vw-ed3-1', archive=PIN, pause=PAUSE, seeds=list(ed.dv.SEEDS),
                verified=len(plans), arms=arms, paused=sum(a['paused'] for a in arms.values()),
                before=sum(sum(a['before']) for a in arms.values()),
                after=sum(sum(a['after']) for a in arms.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('save', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out/'repairs.ed3'
    if args.stage == 'save':
        save(path)
    else:
        ed.du.lab.emit(args.out/'restart.json', study(path), args.stage == 'replay')
