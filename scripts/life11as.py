"""One uninterrupted trajectory per learner. Grade sealed branches only after play."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import numpy as np
from guest11as import world, visible, prompt
from vibeweights.experience11as import Head, Agency, softmax
from vibeweights.autonomy11an import digest, require, encode

DEST = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/experience11as'
AR = DEST.parent/'guest11ar'
SEEDS = (16521, 16522, 17521, 17522)
WORLD_COUNT = 48
STEPS = 24
LABELS = ('free', 'own', 'random', 'direct', 'nothing', 'guest')


def bank(rows):
    result = {}
    for r in rows:
        i, edge = r['world'], r['row']
        require(r['prompt'] == prompt(i, edge) and r['visible'] == visible(i, edge), 'prompt drift')
        require(r['seconds'] > 0 and len(r['logits']) == len(set(r['ids'])) == 4 and
                np.isfinite(r['logits']).all(), 'bad score')
        result[i, edge] = int(np.argmax(r['logits']))
    require(len(rows) == 64 and set(result) == set(product(range(8), repeat=2)), 'guest coverage')
    return result


def target(i, late):
    w = world(i).reshape(-1).copy()
    if late and i % 3 == 2:
        a = i % 8
        b = a//4*4+(a+1) % 4
        w[a], w[b] = w[b], w[a]
    return w


def teach(ledger, remove=None):
    net = Head()
    for j, (row, answer) in enumerate(ledger):
        if j != remove:
            net.observe(row, answer)
    return net


def intervene(head, accessible, rng, choice, i, guests):
    entropy, impact = head.utility()
    unknown = np.where(entropy > .5)[0]
    available = [r for r in range(8) if r % 4 in accessible]
    best = lambda rows: int(max(rows, key=lambda a: (entropy[a]*(1+impact[a]), -a)))
    selected = best(unknown)
    queries = {'free': (choice['mode'], choice['row']), 'own': ('experiment', best(available)),
               'random': ('direct', int(rng.choice(unknown))), 'direct': ('direct', selected),
               'nothing': ('abstain', -1)}
    if i < 8:
        queries['guest'] = 'guest', selected
    # Freeze all requests before the first answer. Copies cannot teach the live trajectory.
    before, variants = head.save(), {}
    for key, (action, row) in queries.items():
        clone = Head(before)
        y, accepted = None, False
        if row >= 0:
            y = guests[i, row] if action == 'guest' else int(target(i, False)[row])
            accepted = y == target(i, False)[row]
            if accepted:
                clone.observe(row, y)
        variants[key] = (clone.save(), [action, row, y, bool(accepted)])
    require(before == head.save(), 'intervention leak')
    return variants


def play(seed, guests, resume=True, start=0, policy=None):
    rng = np.random.default_rng([seed, 511+start])
    agency = Agency(seed) if policy is None else Agency.load(policy)
    library, ledger, trace, forks, sealed = {}, {}, [], {}, {}
    for i in range(start, start+WORLD_COUNT):
        if resume and i % 8 == 0:
            agency = Agency.load(json.loads(encode(agency.save())))
            library = {int(k): v for k, v in json.loads(encode(library)).items()}
        initial = rng.choice(8, 4, replace=False).tolist()
        samples = [(r, int(target(i, False)[r])) for r in initial]
        net, attempted, ages = teach(samples), set(), np.zeros(8, int)
        ledger[i] = samples
        for t in range(STEPS):
            if t == 12:
                sealed[i] = net.save()
            accessible = sorted(rng.choice(4, 2, replace=False).tolist())
            info = [visible(i, r) for r in range(8)] if i < 8 and t < 12 else None
            decision, features = agency.choose(net, accessible, ages, info, attempted)
            record = dict(i=i, t=t, access=accessible, **decision)
            trace.append(record)
            if t == 0:
                forks[i] = intervene(net, accessible, rng, decision, i, guests)
            # Outcomes are downstream of the decision. Unavailable labels remain absent.
            row, mode = decision['row'], decision['mode']
            ages += 1
            reply, accepted, corrected, reward = None, False, False, 0.
            if row >= 0:
                real = int(target(i, t >= 12)[row])
                if mode == 'guest':
                    attempted.add(row)
                    reply = guests[i, row]
                else:
                    require(row % 4 in accessible, 'inaccessible intervention')
                    reply = real
                accepted = reply == real
                if accepted:
                    corrected = decision['predicted'] is not None and decision['predicted'] != reply
                    reward = float(corrected or decision['predicted'] is None)*(1.+decision['gain'])
                    net.observe(row, reply)
                    samples.append((row, reply))
                    ages[row] = 0
            agency.update(features, reward)
            record.update(answer=reply, accepted=accepted, corrected=corrected)
            if t == 0:
                require(forks[i]['free'][0] == net.save(), 'counterfactual mismatch')
        library[i] = net.save()
    return dict(library=library, trace=trace, forks=forks, ledger=ledger, first=sealed,
                policy=agency.save())


def probabilities(weights):
    # Vectorized, weights-only application to every chain of lengths 3 to 5.
    matrices = softmax(np.array(weights)).reshape(-1, 2, 4, 4)
    states = np.broadcast_to(np.eye(4), (len(matrices), 1, 4, 4))
    result = []
    for length in range(1, 6):
        states = np.einsum('bcxy,boyz->bcoxz', states, matrices).reshape(len(matrices), -1, 4, 4)
        if length >= 3:
            result.append(states.reshape(len(matrices), -1, 4))
    return np.concatenate(result, axis=1)


def labels(indices, late):
    w = np.stack([target(i, late) for i in indices]).reshape(-1, 2, 4)
    answers = []
    for n in range(3, 6):
        for path in product(range(2), repeat=n):
            x = np.broadcast_to(np.arange(4), (len(w), 4))
            for op in path:
                x = np.take_along_axis(w[:, op], x, axis=1)
            answers.append(x)
    return np.concatenate(answers, axis=1)


def grade(weights, indices, late):
    p = probabilities(weights)
    known = p.max(axis=-1) >= .9
    ok = p.argmax(axis=-1) == labels(indices, late)
    return np.stack([(known & ok).sum(1), (known & ~ok).sum(1), (~known).sum(1)], axis=1)


def assess(run):
    records, scores = [], {}
    for name in LABELS:
        ids = [i for i in run['forks'] if name in run['forks'][i]]
        models = [run['forks'][i][name][0] for i in ids]
        counts = grade(models, ids, False)
        scores[name] = counts.sum(0).tolist()
        for i, row in zip(ids, counts):
            records.append([i, name, *run['forks'][i][name][1], *row.tolist()])
    # Only parameters go through this restart. No guest, examples or answers.
    ids = list(run['library'])
    payload = json.loads(encode(list(run['library'].values())))
    later = grade(payload, ids, True)
    early = grade(list(run['first'].values()), ids, False)
    unchanged = [i for i in ids if i % 3 != 2]
    changed = [i for i in ids if i % 3 == 2]
    # Withdrawal of an entire transition, including repeated confirmations.
    ledger = run['ledger'][0]
    edge = ledger[0][0]
    kept = [v for v in ledger if v[0] != edge]
    withdrawn = teach(kept)
    require(np.allclose(withdrawn.probabilities()[edge], .25), 'residual withdrawn fact')
    require(teach(ledger).save() == payload[0] and
            np.array_equal(np.delete(withdrawn.w, edge, 0), np.delete(payload[0], edge, 0)),
            'rollback drift')
    counts = Counter(v['mode'] for v in run['trace'])
    return dict(forks=records, scores=scores, actions=dict(counts),
                prior=early.sum(0).tolist(), final=later.sum(0).tolist(),
                stable=later[unchanged].sum(0).tolist(), changed=later[changed].sum(0).tolist(),
                corrections=sum(int(r['corrected']) for r in run['trace']),
                confirms=sum(int(r['accepted']) for r in run['trace']),
                rejected=sum(r['mode']=='guest' and not r['accepted'] for r in run['trace']),
                withdrawn=[edge, len(ledger)-len(kept), digest(withdrawn.save())],
                initial=[[v[0], v[1]] for log in run['ledger'].values() for v in log[:4]],
                policy=digest(run['policy']), versions=digest(list(run['first'].values())),
                library=digest(payload), trace=digest(run['trace']))
