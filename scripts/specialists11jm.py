"""PT11JM. Run the fixed schools on UCI or one external image directory."""
import argparse
import json
from pathlib import Path

import numpy as np

import experts11jg as baseline
from vibeweights import experts11jg as jg, portable11jg as wire
from vibeweights.specialists11jm import orders, Trial

STARTS = {'uci': 27700, 'fashion': 27708, 'kmnist': 27716}
digest = baseline.digest


def school(seed, x, y, exam, truth):
    donors, start, experiences, late = baseline.split(seed, x, y, 0, exam)
    decisions, confusion = jg.observe(start, experiences)
    own = tuple(np.concatenate(pair) for pair in zip(start, experiences, strict=True))
    earlier = jg.local(*own)
    result = dict(seed=seed, first=digest(decisions.tobytes()), confusion=confusion.tolist(), arms={})
    pending = []
    packets = {}

    def queue(packet):
        record = dict(bytes=len(packet), head=digest(packet))
        packets.setdefault(packet, []).append(record)
        return record

    result['before'] = queue(wire.encode(b'JG1D', x.shape[1], (), earlier))
    for arm, tasks in orders(confusion).items():
        query = wire.encode(b'JG1Q', x.shape[1], tasks) if tasks else b''
        offers = tuple(jg.teach(query, group) for group in donors) if tasks else ()
        entry = result['arms'][arm] = dict(tasks=tasks, request=len(query),
                                           offer=len(offers[0]) if offers else 0,
                                           sent=[digest(row) for row in offers], conditions={})
        for state, group in [('clean', offers[:2]), ('near', offers)]:
            receiver = jg.Receiver(query, group) if group else None
            trial = Trial.predict(receiver, earlier, late[0])
            rec = entry['conditions'][state] = dict(
                transfer=len(group)*len(query)+sum(map(len, group)),
                late=digest(trial.trace), before=queue(trial.packet))
            pending.append((arm, state, rec, receiver, trial))

    # The complete set of 60 predictions for each condition is now fixed.
    revised = jg.local(*(np.concatenate(pair) for pair in zip(own, late, strict=True)))
    fallback = wire.encode(b'JG1D', x.shape[1], (), revised)
    result['after'] = queue(fallback)
    for arm, state, rec, receiver, trial in pending:
        rec['late_hit'] = int(np.sum(np.frombuffer(trial.trace, np.uint8)[4::5] == late[1]))
        policies = ['all']
        if arm in ('learn2', 'ranked', 'sparse'):
            policies.append('guard')
        if arm == 'sparse':
            policies.append('global')
        if receiver:
            kept = receiver.without(0)
            reverse = jg.Receiver(receiver.request, receiver.offers[::-1])
            reverse_kept = jg.Receiver(receiver.request, receiver.offers[:0:-1])
            empty = kept
            while empty.offers:
                empty = empty.without(0)
            if state == 'clean':
                copied = jg.Receiver(receiver.request, receiver.offers + receiver.offers[:1])
                rec['copy_transfer'] = rec['transfer']*3//2
        else:
            reverse = reverse_kept = kept = empty = None
            if state == 'clean':
                rec['copy_transfer'] = 0

        def replay(source):
            return Trial.predict(source, earlier, late[0])

        minus = replay(kept)
        if trial != replay(reverse) or minus != replay(reverse_kept):
            raise ArithmeticError('order dependence or withdrawal mismatch')
        if state == 'clean' and receiver and (
                replay(copied) != trial or replay(copied.without(0)) != trial
                or replay(copied.without(0, copies=True)) != minus):
            raise ArithmeticError('copy bias')
        withdrawn = replay(empty)
        for policy in policies:
            full = trial.revise(revised, late[1], policy)
            single = minus.revise(revised, late[1], policy)
            if withdrawn.revise(revised, late[1], policy) != fallback:
                raise ArithmeticError('residual specialist')
            rec[policy] = dict(after=queue(full), single=queue(single))
        rec['none'] = digest(fallback)

    routes = baseline.isolated(list(packets), exam)
    result['distinct'] = len(packets)
    for records, route in zip(packets.values(), routes, strict=True):
        metrics = baseline.metrics(truth, route, confusion)
        for record in records:
            record.update(metrics)
    return result


def run(path=None):
    if path is None:
        name, data = 'uci', baseline.load(None)
    else:
        import panels11ji
        name, *data = panels11ji.load(path, 'jm')
    start = STARTS[name]
    return dict(version=1, name=name, size=len(data[2]),
                schools=[school(seed, *data) for seed in range(start, start+8)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path)
    print(json.dumps(run(parser.parse_args().directory), sort_keys=True, separators=(',', ':')))
